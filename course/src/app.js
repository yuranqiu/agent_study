const course = JSON.parse($('#course-data').textContent);
const lessons = new Map(course.lessons.map(l => [l.id, l]));
const phases = new Map(course.phases.map(p => [p.id, p]));
const sourceById = new Map(course.sources.map(s => [s.id, s]));
const first = course.lessons[0];
const main = $('#main');
const navigatorPanel = $('.navigator');
const rail = $('#rail');
const search = $('#search');
const buildKey = `agent-study:v1:${course.standalone ? 'carry' : 'course'}${course.partial ? ':p1' : ''}`;
const routeFor = (lessonId, section) => `${lessonId}${section ? `--${section}` : ''}`;
const jump = (lesson, section, label, attrs) => link(`#${routeFor(lesson.id, section)}`, label, attrs);
const answerKey = (l, q) => `${l.id}:${q.id}`;
const allQuestions = course.lessons.flatMap(lesson => lesson.questions.map(q => ({lesson, q})));
const sectionTitles = {lab: '浏览器实验', quiz: '课后自测', links: '延伸阅读'};
const kindTitles = {concept: '概念原笔记', interview_qa: '面试自测资料', tools: '工具速查'};
let storageAvailable = true;
let active;

function lessonSection(lesson, part) {
  if (lesson.sections.some(s => s.id === part) || part === 'quiz' || part === 'links') return part;
  if (part === 'lab' && lesson.lab) return part;
  if (lesson.questions.some(q => `q-${q.id}` === part)) return part;
  return null;
}

function lessonRoute(fragment) {
  const [id, part, ...extra] = fragment.split('--');
  const lesson = lessons.get(id);
  if (!lesson || extra.length || (part !== undefined && !lessonSection(lesson, part))) return null;
  return {lesson, part: part ?? null};
}

function loadProgress() {
  const result = {read: new Set(), attempts: Object.create(null), last: null};
  try {
    const saved = JSON.parse(localStorage.getItem(buildKey) ?? 'null');
    if (!saved || typeof saved !== 'object') return result;
    if (Array.isArray(saved.read)) for (const id of saved.read) if (lessons.has(id)) result.read.add(id);
    for (const {lesson, q} of allQuestions) {
      const key = answerKey(lesson, q);
      const choice = saved.attempts?.[key];
      if (Number.isInteger(choice) && q.options[choice]) result.attempts[key] = choice;
    }
    if (typeof saved.last === 'string' && lessonRoute(saved.last)) result.last = saved.last;
  } catch (error) {
    if (!(error instanceof SyntaxError)) storageAvailable = false;
  }
  return result;
}

const progress = loadProgress();

function persist() {
  if (storageAvailable) {
    try {
      localStorage.setItem(buildKey, JSON.stringify({read: [...progress.read], attempts: progress.attempts, last: progress.last}));
    } catch {
      storageAvailable = false;
    }
  }
}

function savePosition(lesson, part) {
  const destination = routeFor(lesson.id, part);
  if (progress.last !== destination) progress.last = destination;
  persist();
}

const savedChoice = (l, q) => progress.attempts[answerKey(l, q)];
const verified = l => l.questions.every(q => savedChoice(l, q) === q.answer);
const incorrect = (l, q) => savedChoice(l, q) !== undefined && savedChoice(l, q) !== q.answer;
const mistakes = () => allQuestions.filter(({lesson, q}) => incorrect(lesson, q));
const briefStatus = l => `${progress.read.has(l.id) ? '已读' : '未标已读'} · ${verified(l) ? '已通过' : '未通过'}`;
const storageCopy = () => storageAvailable ? '仅记在当前浏览器。' : '存储不可用；本次仍可练习，刷新后不保留本次记录。';

function localRef(title, path) {
  return course.standalone ? node('span', {}, title) :
    link(`../${path.split('/').map(encodeURIComponent).join('/')}`, title);
}

function referenceList(items) {
  return node('ul', {class: 'resource-list'}, items.map(({title, path}) => node('li', {},
    localRef(title, path), node('small', {class: 'hint'}, path))));
}

function renderToc() {
  const priority = ['i1', 'h1'];
  const phasesInMenu = [...priority.map(id => phases.get(id)).filter(Boolean),
    ...course.phases.filter(p => !p.project && !priority.includes(p.id)), ...course.phases.filter(p => p.project)];
  $('#phase-list').replaceChildren(...phasesInMenu.map(phase => node('details', {class: 'phase', 'data-phase': phase.id},
    node('summary', {}, node('span', {class: 'phase-code'}, phase.id.toUpperCase()), phase.title,
      node('span', {class: 'phase-count', 'data-count-for': phase.id, title: '已通过课数 / 本阶段课数'})),
    node('ol', {}, phase.lessons.map(id => {
      const l = lessons.get(id);
      return node('li', {}, jump(l, null, [l.title, node('small', {'data-status-for': id})],
        {class: 'toc-lesson', 'data-toc-lesson': id}));
    })))));
}

function toggleToc(force) {
  const open = navigatorPanel.classList.toggle('open', force);
  $('#toc-toggle').setAttribute('aria-expanded', open);
}

const normalize = s => s.normalize('NFKC').toLocaleLowerCase('zh-CN').trim();
const searchIndex = course.lessons.map(lesson => {
  const phase = phases.get(lesson.phase);
  const title = normalize([lesson.title, phase.id, phase.title, ...lesson.units,
    ...(lesson.sources ?? []).map(id => sourceById.get(id).title),
    ...lesson.links.filter(ref => ref.kind === 'concept').map(ref => ref.title)].join(' '));
  const sections = lesson.sections.map(s => ({id: s.id, title: s.title,
    text: normalize([s.title, ...s.blocks.map(([, value]) => Array.isArray(value) ? value.join(' ') : value)].join(' '))}));
  return {lesson, title, sections, text: [title, normalize(lesson.lead), ...sections.map(s => s.text)].join(' ')};
});

function searchLessons() {
  const query = normalize(search.value);
  const results = $('#results');
  $('#phase-list').hidden = Boolean(query);
  results.hidden = !query;
  if (!query) {
    $('#search-count').textContent = '';
    $('#search-items').replaceChildren();
    return;
  }
  const words = query.split(/\s+/);
  const matches = searchIndex.filter(entry => words.every(word => entry.text.includes(word))).map(entry => {
    const rank = words.filter(word => entry.title.includes(word)).length;
    const section = rank === words.length ? null : entry.sections.find(s => words.every(word => s.text.includes(word))) ??
      entry.sections.find(s => words.some(word => !entry.title.includes(word) && s.text.includes(word)));
    return {...entry, rank, section};
  }).sort((a, b) => b.rank - a.rank);
  $('#search-count').textContent = matches.length ? `找到 ${matches.length} 节课${matches.length > 15 ? '，显示前 15 节' : ''}` :
    '没有找到课节。试试课名、U 编号或较短的关键字。';
  $('#search-items').replaceChildren(...matches.slice(0, 15).map(({lesson, section}) => node('li', {},
    jump(lesson, section?.id, [lesson.title, node('small', {}, `${lesson.phase.toUpperCase()} · ${section?.title ?? lesson.units.join(' / ')}`)],
      {class: 'toc-lesson', 'data-result': lesson.id}))));
}

function countRows() {
  return [
    ['已读课节', `${progress.read.size} / ${lessons.size}`],
    ['已通过自测', `${course.lessons.filter(verified).length} / ${lessons.size}`],
    ['待复习错题', String(mistakes().length)],
  ];
}

function stats(id) {
  return node('dl', {id, class: 'progress-data'});
}

function drawStats() {
  for (const el of document.querySelectorAll('.progress-data')) el.replaceChildren(...countRows().map(([name, value]) =>
    node('div', {}, node('dt', {}, name), node('dd', {}, value))));
}

function refreshProgress() {
  drawStats();
  document.querySelectorAll('[data-storage]').forEach(el => { el.textContent = storageCopy(); });
  const badge = $('#review-count');
  const count = mistakes().length;
  badge.textContent = String(count);
  badge.hidden = !count;
  document.querySelectorAll('[data-status-for]').forEach(el => { el.textContent = briefStatus(lessons.get(el.dataset.statusFor)); });
  document.querySelectorAll('[data-count-for]').forEach(el => {
    const phase = phases.get(el.dataset.countFor);
    el.textContent = `${phase.lessons.filter(id => verified(lessons.get(id))).length}/${phase.lessons.length}`;
  });
  const status = $('#lesson-status');
  if (status && active.lesson) status.textContent = briefStatus(active.lesson);
  const mark = $('#mark-read');
  if (mark && active.lesson) {
    mark.textContent = progress.read.has(active.lesson.id) ? '取消已读标记' : '标记为已读';
    mark.setAttribute('aria-pressed', progress.read.has(active.lesson.id));
  }
}

function resumeCard() {
  const saved = progress.last && lessonRoute(progress.last);
  if (!saved) return null;
  const un = saved.lesson.sections.find(s => s.id === saved.part)?.title ??
    sectionTitles[saved.part] ?? (saved.part?.startsWith('q-') ? '课后题' : '课首');
  return node('div', {class: 'resume'}, caption(`上次打开：${saved.lesson.title} · ${un}`),
    jump(saved.lesson, saved.part, '继续上次学习', {class: 'button secondary', id: 'resume-link'}));
}

function pageHead(kicker, title, id, description, ...children) {
  return node('header', {class: 'page-head'}, kicker, node('h1', {id, tabindex: '-1'}, title),
    node('p', {class: 'lead'}, description), children);
}

function renderBlock([kind, value]) {
  if (kind === 'code') return pre(value);
  if (kind === 'ol' || kind === 'ul') return node(kind, {}, value.map(item => node('li', {}, ...rich(item))));
  return node('p', {}, ...rich(value));
}

function renderQuiz(lesson) {
  const forms = lesson.questions.map(q => {
    const anchor = routeFor(lesson.id, `q-${q.id}`);
    const inputs = q.options.map(([label], i) => {
      const input = node('input', {type: 'radio', name: anchor, id: `${anchor}-${i}`, value: i});
      return [input, node('label', {class: 'choice', for: input.id}, input, node('span', {}, ...rich(label)))];
    });
    const response = feedbackBox(`${anchor}-feedback`);
    const info = node('span', {class: 'quiz-status'});
    const draw = () => {
      const choice = savedChoice(lesson, q);
      if (choice === undefined) {
        info.textContent = '未核对';
        return;
      }
      info.textContent = choice === q.answer ? '已通过' : '待复习';
      const reference = lesson.sections.find(section => section.id === q.section);
      feedback(response, choice === q.answer ? 'good' : 'warn', choice === q.answer ? '正确' : '还没有答对',
        node('span', {}, q.options[choice][1]), jump(lesson, q.section, `回看正文：${reference.title}`));
    };
    const group = node('fieldset', {'aria-describedby': response.id},
      node('legend', {}, node('span', {class: 'quiz-unit'}, q.unit.startsWith('C-') ? '综合检验' : q.unit), ...rich(q.prompt)),
      node('div', {class: 'choices'}, inputs.map(([, label]) => label)));
    const form = node('form', {class: 'quiz-card', id: anchor, tabindex: '-1', novalidate: true}, group,
      node('div', {class: 'button-row'}, button('核对这题', {type: 'submit'}), info), response);
    const answer = savedChoice(lesson, q);
    if (answer !== undefined) inputs[answer][0].checked = true;
    form.addEventListener('change', () => {
      response.replaceChildren();
      info.textContent = '新选择尚未核对';
    });
    onLocalCheck(form, () => {
      const answer = inputs.findIndex(([input]) => input.checked);
      if (answer < 0) {
        feedback(response, 'warn', '请先选一个答案');
        inputs[0][0].focus();
        return;
      }
      progress.attempts[answerKey(lesson, q)] = answer;
      savePosition(lesson, `q-${q.id}`);
      draw();
      refreshProgress();
    });
    draw();
    return form;
  });
  return node('section', {class: 'practice'}, node('div', {class: 'section-head'},
    node('h2', {id: routeFor(lesson.id, 'quiz'), tabindex: '-1'}, '课后自测'),
    caption('可反复核对。以每题最近一次核对为准；本课全对才算通过。读完和答对分别记录。')), forms);
}

function renderLab(lesson, phase) {
  const id = routeFor(lesson.id, 'lab');
  const project = phase.project;
  const cli = phase.id === 'p6' ? `p6_db="$(mktemp -d)/loop.sqlite3"\n${project.run}` : project.run;
  return node('section', {class: 'practice'}, node('div', {class: 'section-head'},
    node('p', {class: 'eyebrow'}, node('strong', {}, phase.id.toUpperCase()), '限定场景 / 离线'),
    node('h2', {id, tabindex: '-1'}, `浏览器实验 · ${project.title}`),
    caption('在页面内试流程，不运行任意代码、外部模型或真实写操作；实验尝试不等于课后自测通过。')),
    LAB_RENDERERS[phase.id](course.fixtures),
    node('details', {class: 'lab-docs'}, node('summary', {}, '到对应 Python 项目实操与自测'),
      node('div', {class: 'stack'}, caption(project.note), caption('在仓库根目录运行：'), pre(cli), pre(project.test),
        referenceList([{title: `${phase.id.toUpperCase()} 项目说明：输入、独立练习和验收`, path: project.path}]))));
}

function renderLinks(lesson, phase) {
  const items = [...lesson.links];
  if (phase.project) items.push({title: `${phase.id.toUpperCase()} · ${phase.project.title}（原有 Python 实操）`, path: phase.project.path});
  if (lesson.id === 'capstone') items.unshift({title: '综合任务工作单', path: 'course/lessons/capstone.md'});
  const groups = [['reading', '已有深读笔记 · 只读这些段落'], ['concept', '概念原笔记'], ['tools', '工具速查'], ['interview_qa', '面试自测'], [undefined, '项目与工作单']];
  return node('section', {class: 'resource-group'}, node('h2', {id: routeFor(lesson.id, 'links'), tabindex: '-1'}, '延伸阅读与实操'),
    lesson.sources?.length ? [node('h3', {}, '上游原文与核对范围'),
      node('ul', {class: 'resource-list'}, lesson.sources.map(id => {
        const source = sourceById.get(id);
        const [label, url] = source.links[0];
        return node('li', {}, sourceEntry(id), node('small', {class: 'hint'}, source.version),
          phase.id === 'h1' ? link(url, `直读一方原文：${label} ↗`, {target: '_blank', rel: 'noopener noreferrer'}) : null);
      }))] : null,
    relatedList(lesson.related),
    caption(lesson.sources?.length ? '来源卡收录版本、方法、局限和具体原文地址。本站练习均为自拟，不是企业真题。' : '正文与自测已在本站。仓库原笔记和工具示例可能对应历史版本，按标注选读，不是本课验收项。'),
    groups.map(([kind, title]) => {
      const refs = items.filter(item => item.kind === kind);
      return refs.length ? node('details', {class: 'lab-docs', open: kind === undefined || kind === 'reading'},
        node('summary', {}, `${title} · ${refs.length}`), referenceList(refs)) : null;
    }));
}

function renderLessonSection(lesson, section) {
  const q = lesson.questions.find(q => q.readback && q.section === section.id);
  const blocks = section.blocks.map(renderBlock);
  const body = q ? [blocks[0], node('details', {class: 'lab-docs'},
    node('summary', {}, '展开 30–60 秒速答、追问与误答'), node('div', {class: 'stack'}, blocks.slice(1))),
    node('div', {class: 'related-links'}, jump(lesson, `q-${q.id}`, '做本题的交互变式'),
      q.readback.map(([id, part, label]) => jump(lessons.get(id), part, `回读：${label}`)))] : blocks;
  return node('section', {class: 'lesson-section', 'data-kind': section.id},
    node('h2', {id: routeFor(lesson.id, section.id), tabindex: '-1'}, section.title), body);
}

function renderLesson(lesson) {
  const index = course.lessons.indexOf(lesson);
  const phase = phases.get(lesson.phase);
  const kicker = node('p', {class: 'eyebrow'}, node('strong', {}, `${lesson.phase.toUpperCase()} · ${phase.title}`),
    `第 ${String(index + 1).padStart(2, '0')} / ${lessons.size} 课`);
  const requirements = lesson.requires.length ? node('p', {class: 'pathline'}, '建议先修：', lesson.requires.map((id, i) =>
    [i ? ' · ' : '', jump(lessons.get(id), null, lessons.get(id).title)])) :
    caption('本课不设硬性先修。正文与自测均可离线阅读。');
  const actions = node('div', {class: 'page-actions'}, lesson.lab ? jump(lesson, 'lab', '打开浏览器实验', {class: 'button'}) :
    jump(lesson, 'objectives', '阅读本课', {class: 'button'}), jump(lesson, 'quiz', '做课后自测', {class: 'button secondary'}));
  const head = pageHead(kicker, lesson.title, lesson.id, lesson.lead,
    requirements, actions, lesson.sources?.length ? jump(lesson, 'links', '上游原文与核对范围') : null,
    lesson.phase === 'm4' ? relatedList(lesson.related, '按这条路线选课') : null);
  const reads = button('标记为已读', {id: 'mark-read', class: 'button quiet', 'aria-pressed': 'false'});
  reads.addEventListener('click', () => {
    if (progress.read.has(lesson.id)) progress.read.delete(lesson.id); else progress.read.add(lesson.id);
    savePosition(lesson, active.part ?? lesson.sections.at(-1).id);
    refreshProgress();
  });
  const navigation = node('nav', {class: 'page-footer', 'aria-label': '相邻课程'},
    index ? jump(course.lessons[index - 1], null, [node('small', {}, '← 上一课'), course.lessons[index - 1].title]) :
      node('span', {class: 'empty-slot', 'aria-hidden': 'true'}),
    course.lessons[index + 1] ? jump(course.lessons[index + 1], null, [node('small', {}, '下一课 →'), course.lessons[index + 1].title]) :
      link('#review', [node('small', {}, '复盘 →'), '查看进度与错题']));
  return node('article', {class: 'sheet'}, head, node('p', {id: 'route-notice', class: 'caption', hidden: true}),
    lesson.sections.map(s => renderLessonSection(lesson, s)),
    node('div', {class: 'page-actions lesson-section'}, reads, node('span', {class: 'caption', id: 'lesson-status', role: 'status'})),
    lesson.lab ? renderLab(lesson, phase) : null, renderQuiz(lesson), renderLinks(lesson, phase), navigation);
}

function renderReview() {
  const wrong = mistakes();
  const head = pageHead(node('p', {class: 'eyebrow'}, '学习记录 / 本机'), '进度与错题', 'review',
    '已读由你标记，通过来自课后自测。重新答对错题后，它会从待复习队列移除。', resumeCard());
  const items = wrong.map(({lesson, q}) => node('article', {class: 'review-item'},
    node('h3', {}, `${q.unit.startsWith('C-') ? '综合' : q.unit} · ${lesson.title}`),
    node('p', {}, ...rich(q.prompt)), caption(`上次选择：${q.options[savedChoice(lesson, q)][0]}`),
    caption(q.options[savedChoice(lesson, q)][1]),
    node('div', {class: 'button-row'}, jump(lesson, q.section, '回到相关正文', {class: 'button secondary'}),
      jump(lesson, `q-${q.id}`, '重做这题', {class: 'button'}))));
  return node('div', {class: 'sheet'}, head,
    node('section', {class: 'lesson-section'}, node('h2', {}, '学习进度'), stats('review-progress'), node('p', {class: 'caption', 'data-storage': ''})),
    node('section', {class: 'lesson-section'}, node('h2', {}, `待复习错题（${wrong.length}）`),
      items.length ? items : [caption('没有待复习错题。可以继续新课，也可以回目录重做已通过的课。'), jump(first, null, '打开第一课')]),
    node('section', {class: 'resource-group'}, node('h2', {}, '各阶段课节'), course.phases.map(phase =>
      node('details', {class: 'lab-docs'}, node('summary', {}, `${phase.id.toUpperCase()} · ${phase.title}`),
        node('ul', {class: 'resource-list'}, phase.lessons.map(id => {
          const lesson = lessons.get(id);
          return node('li', {}, jump(lesson, null, lesson.title), caption(briefStatus(lesson)));
        }))))));
}

function renderResources() {
  const head = pageHead(node('p', {class: 'eyebrow'}, '课程之外 / 按需查阅'), '参考资料', 'resources',
    course.standalone ? '带走版只显示本地资料的仓库路径；站内课文、自测和实验可完全离线使用。' :
      '网页正文、验收和实验可离线学习。下面是仓库原始材料与框架/论文的延伸入口，某些例子需要额外环境。');
  function references(kind, title, refs) {
    if (!refs.length) return null;
    return node('section', {id: kind, class: 'resource-group'}, node('h2', {}, `${title}（${refs.length}）`),
      caption('按所学单元选读。历史 API 或模型例子请按当前版本核对，安全主题以防御和恢复为准。'),
      node('ul', {class: 'resource-list'}, refs.map(({title, path, units}) => node('li', {}, localRef(title, path),
        node('small', {class: 'hint'}, `${units.join(' / ')} · ${path}`)))));
  }
  return node('div', {class: 'sheet'}, head,
    node('section', {class: 'resource-group'}, node('h2', {}, '原始资料与核对范围'),
      caption('只认实际读到的部分：教材小节、论文方法、固定版源码、职位正文分别标注。限定实验不能代替本地或业务测量。'),
      node('ul', {class: 'resource-list'}, course.sources.map(s => node('li', {}, sourceEntry(s.id),
        node('small', {class: 'hint'}, `${s.kind} · ${s.by} · ${s.version}`))))),
    course.resources.map(group => node('section', {class: 'resource-group'}, node('h2', {}, group.title), caption(group.note),
      referenceList(group.links.map(([title, path]) => ({title, path}))))),
    references('interviews', '面试自测资料', course.interviews), references('guides', '工具与协议速查', course.guides),
    node('section', {class: 'resource-group'}, node('h2', {}, '概念笔记和课文怎么对应'),
      node('p', {}, '在每节课的「延伸阅读与实操」可找到对应 U 单元。想按主题查原笔记，可以打开概念索引。'),
      referenceList([{title: '12 个知识集群的概念索引', path: 'notes/concept-notes/README.md'}])));
}

function renderRail(route) {
  const boxes = [];
  if (route.lesson) {
    const l = route.lesson;
    const sections = [...l.sections.map(s => [s.id, s.title]), ...(l.lab ? [['lab', sectionTitles.lab]] : []),
      ['quiz', sectionTitles.quiz], ['links', sectionTitles.links]];
    boxes.push(node('nav', {class: 'rail-block outline', 'aria-label': '本课小节'}, node('h2', {}, '本课小节'),
      node('ol', {}, sections.map(([id, title]) => node('li', {}, jump(l, id, title, {'data-outline': id}))))));
  }
  boxes.push(node('section', {class: 'rail-block'}, node('h2', {}, '学习进度'), stats('rail-progress'),
    node('p', {class: 'caption', 'data-storage': ''}), link('#review', '查看进度与错题 →')));
  rail.replaceChildren(...boxes);
}

function readRoute() {
  const hash = location.hash.slice(1);
  if (['home--interview', 'home--foundations'].includes(hash)) return {page: 'home', part: hash.slice('home--'.length), unknown: false};
  if (['review', 'resources', 'projects'].includes(hash)) return {page: hash};
  if (hash.startsWith('source-') && sourceById.has(hash.slice(7))) return {page: 'source', source: sourceById.get(hash.slice(7))};
  const parsed = lessonRoute(hash);
  if (parsed) return {page: 'lesson', ...parsed};
  return {page: 'home', unknown: Boolean(hash && hash !== 'home')};
}

function navigate(moved) {
  const next = readRoute();
  const samePage = active && active.page === next.page && active.lesson?.id === next.lesson?.id && active.source === next.source && active.unknown === next.unknown;
  active = next;
  if (next.lesson) savePosition(next.lesson, next.part);
  if (!samePage) {
    const render = {home: () => renderHome(next.unknown), review: renderReview, resources: renderResources, projects: renderBookshelf,
      lesson: () => renderLesson(next.lesson), source: () => renderSource(next.source)};
    main.replaceChildren(render[next.page]());
    renderRail(next);
  }
  if (next.lesson) {
    const accordion = $(`[data-phase="${next.lesson.phase}"]`);
    if (accordion) accordion.open = true;
  }
  for (const el of document.querySelectorAll('[data-toc-lesson], [data-outline], .top-nav a')) {
    const isToc = el.hasAttribute('data-toc-lesson');
    const isOutline = el.hasAttribute('data-outline');
    const selected = isToc ? el.dataset.tocLesson === next.lesson?.id :
      isOutline ? el.dataset.outline === next.part || (el.dataset.outline === 'quiz' && next.part?.startsWith('q-')) :
      el.getAttribute('href') === (next.source ? '#resources' : next.lesson ? (next.lesson.phase === 'm3' ? '#projects' : '#home') : `#${next.page}`);
    if (selected) el.setAttribute('aria-current', isOutline ? 'location' : 'page');
    else el.removeAttribute('aria-current');
  }
  const screenTitle = next.lesson?.title ?? next.source?.title ?? {review:'进度与错题',resources:'原始资料',projects:'上游项目精读'}[next.page];
  document.title = screenTitle ? `${screenTitle} · 大模型求职研读课` : '大模型求职研读课';
  refreshProgress();
  const scrollToRoute = () => {
    const target = document.getElementById(next.source ? `source-${next.source.id}` : routeFor(next.lesson?.id ?? next.page, next.part));
    if (moved) target?.focus({preventScroll: true});
    if (next.part) target?.scrollIntoView({block: 'start'}); else window.scrollTo(0, 0);
  };
  if (moved) scrollToRoute();
  else if (location.hash) requestAnimationFrame(() => { if (active === next) scrollToRoute(); });
}

if (course.standalone) {
  const note = $('#preview-note');
  note.hidden = false;
  note.textContent = '完整单文件 · 课文、逐题解析、来源卡与六个旧实验均可离线使用；不会自动联网。专精课可选择打开一方原文。';
}
renderToc();
$('#toc-toggle').addEventListener('click', () => {
  if (search.value) {
    search.value = '';
    searchLessons();
    toggleToc(true);
  } else toggleToc(!navigatorPanel.classList.contains('open'));
});
search.addEventListener('input', searchLessons);
search.addEventListener('keydown', event => {
  if (event.key === 'Enter' && $('#search-items a')) {
    event.preventDefault();
    $('#search-items a').click();
  } else if (event.key === 'Escape') {
    search.value = '';
    searchLessons();
  }
});
$('#skip-link').addEventListener('click', event => {
  event.preventDefault();
  main.focus();
});
document.addEventListener('click', event => {
  const anchor = event.target.closest?.('a[href^="#"]');
  if (!anchor || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  if (anchor.hasAttribute('data-result')) {
    search.value = '';
    searchLessons();
  }
  if (navigatorPanel.contains(anchor)) toggleToc(false);
  event.preventDefault();
  const href = anchor.getAttribute('href');
  if (href !== location.hash) {
    try {
      history.pushState(null, '', href);
    } catch {
      location.hash = href;
      return;
    }
  }
  navigate(true);
});
window.addEventListener('hashchange', () => navigate(true));
navigate(false);
