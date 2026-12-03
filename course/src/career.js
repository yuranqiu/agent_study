// 新增内容都是课程或读物，不把源码阅读呈现为本机项目实绩。
const directions = [
  ['harness-runner', 'Agent Harness 专精', '推荐方向', '从一笔借阅登记读 Runner，再选持久恢复、coding agent 或同预算决策。'],
  ['track-app', '应用与 Agent', '检索应用', '从一个错误答复追到原文、候选和实际上下文。'],
  ['track-model', '模型算法与微调', '从形状开始', '追到下一词 logits，再分开解释学习目标和可训练权重。'],
  ['track-serving', '推理工程', '系统进阶', '沿 prefill、decode 和块表，解释吞吐与首 token 延迟。'],
];
const bookshelf = [
  ['harness-runner', 'OpenAI Agents SDK', '专精 · 执行器', '从东京天气的固定示例进入 Runner：哪一行回填，哪一支换角色？'],
  ['harness-resume', 'LangGraph', '专精 · 持久运行时', '从 interrupt 的重入索引走到一笔外部已生效、本地无回执的续借。'],
  ['harness-claude-code', 'Claude Code / Agent SDK', '专精 · 公开客户端', '只读课程 README：Python 在哪里接到结果？哪些 CLI 内部细节并未公开？'],
  ['harness-pi', 'Pi coding agent', '专精 · 开放核心循环', '同一句问题，从 read 的文件片段一直跟到下一轮、终端显示和会话树。'],
  ['harness-eval', 'τ-bench（原版）', '专精 · 任务级评测环境', '读同一张订单的两种换货备选；区分参考终局、必要过程与重复试验。'],
  ['harness-swe-bench', 'SWE-bench', '专精 · 补丁裁判', '沿一份自拟格式补丁读两组测试与结果报告，区分回归、未应用和评测环境故障。'],
  ['guide-rag', 'All-in-RAG', '中文应用入门', '跟随「文中举了哪些例子？」找到返回的三个候选，再看送给模型的到底是什么。'],
  ['guide-beir', 'BEIR', '检索与评测', '跟随 q1、doc1 与一条相关性标注，分清找没找到、排得好不好。'],
  ['guide-gpt', 'LLMs-from-scratch', '算法主读', '从 Hello, I am 的四个 ID，走到形状为 [1,4,50257] 的 logits。'],
  ['guide-peft', 'Hugging Face PEFT', '微调进阶', '给线性层一个输入，从冻结分支走到可合并的低秩更新。'],
  ['guide-vllm', 'vLLM', '推理选读', '同批提交四个 prompt，为什么每条请求仍需自己的逻辑块表？'],
];

const lessonEntry = (id, title, attrs) => jump(lessons.get(id), null, title ?? lessons.get(id).title, attrs);
const sourceEntry = id => link(`#source-${id}`, sourceById.get(id).title);

function relatedList(ids, title = '从这里接着读') {
  return !ids?.length ? null : node('nav', {class: 'related', 'aria-label': title},
    node('strong', {}, title), node('div', {class: 'related-links'}, ids.map(id => lessonEntry(id))));
}

function renderInterviewEntry() {
  const groups = [
    ['core-token', '共同必会', 'Token、预算与因果遮罩'],
    ['core-serving', '共同懂边界 · 模型/推理加深', 'KV 缓存、SFT/LoRA 与 RAG'],
    ['core-loop', '应用 / Agent 必会', '工具、循环、状态与权限'],
    ['core-eval', '应用 / Agent / 评测必会', '错答归因、成本与稳定性'],
  ];
  return node('section', {class: 'resource-group'},
    node('h2', {id: 'home--interview', tabindex: '-1'}, 'Agent / LLM 必会与面试自查'),
    node('p', {}, '每组选一题，先自己讲 30–60 秒，再展开速答与换条件追问；用课后题核对，错在哪就回读哪个小节。题目为自拟，不是企业真题或招聘频率统计。'),
    node('div', {class: 'track-grid'}, groups.map(([id, tag, topic]) => lessonEntry(id,
      [node('small', {}, tag), node('strong', {}, topic)], {class: 'track-entry'}))),
    node('div', {class: 'related-links'}, link('#home--foundations', '卡在编程、SQL 或统计？按薄弱项补通用基本功'),
      lessonEntry('harness-runner', '能独立讲清？进入 Agent Harness 专精')));
}

function renderFoundationsEntry() {
  return node('section', {class: 'resource-group'},
    node('h2', {id: 'home--foundations', tabindex: '-1'}, '按薄弱项选课 · 通用基本功'),
    node('p', {}, '选修，不设 Agent 先修。先用一条预约场景诊断，再选薄弱模块；能独立解释、手推并换条件诊断就可以回主线。这里展开答案不计进度，课内自测另记。'),
    phases.get('f1').lessons.map(id => {
      const lesson = lessons.get(id);
      const [q] = lesson.questions;
      const [answer, why] = q.options[q.answer];
      return node('div', {}, lessonEntry(id),
        node('details', {class: 'lab-docs'}, node('summary', {}, ...rich(q.prompt)),
          node('p', {}, node('strong', {}, '答案：'), ...rich(answer)), node('p', {}, ...rich(why)),
          node('div', {class: 'related-links'}, jump(lesson, q.section, '回读对应小节'), jump(lesson, 'quiz', '做交互自测'))));
    }),
    link('#home--interview', '← 回到 Agent / LLM 面试自查'));
}

function renderHome(unknown) {
  return node('article', {class: 'sheet landing'},
    pageHead(node('p', {class: 'eyebrow'}, '面向实习与应届 / 中文学习手册'), '大模型求职研读课', 'home',
      '先把 Agent 和 LLM 的机制讲清：预算里少了一行证据，答案错在检索还是生成？能手推并解释边界后，再去 Agent Harness 专精追真实源码、恢复与评测。',
      unknown ? caption('没有找到这个课节或小节，已回到课程首页。') : null, resumeCard(),
      node('div', {class: 'page-actions'}, link('#home--interview', 'Agent / LLM 必会 · 面试自查', {class: 'button'}),
        lessonEntry('harness-runner', 'Agent Harness 专精 · 开始第一课', {class: 'button secondary'}),
        lessonEntry('tensor-grad', '模型新手 · 一行梯度', {class: 'button secondary'}), link('#projects', '按项目选读', {class: 'button secondary'}))),
    renderInterviewEntry(),
    node('section', {class: 'resource-group'}, node('h2', {}, '专精怎么读？'),
      node('p', {}, '偏系统：Runner → LangGraph 中断与回执 → τ-bench。偏算法：四轮账 → ReAct / ReWOO 同预算手推 → τ-bench。没有工具循环基础，只需先读原 P1 的观察回填。'),
      node('div', {class: 'related-links'}, jump(lessons.get('tool-loop'), 'trace', '补读四行工具轨迹'), lessonEntry('harness-resume', '系统 · 从哪一步恢复'), lessonEntry('harness-planning', '算法 · 何时值得改计划'), lessonEntry('harness-eval', '评测 · 什么算办成')),
      node('p', {}, '关心终端 coding agent？用同一条「只读 README，第一课在哪」对照公开证据，再分清补丁交付与独立判分。'),
      node('div', {class: 'related-links'}, lessonEntry('harness-claude-code', '精读 Claude Code / Agent SDK'), lessonEntry('harness-pi', '精读 Pi coding agent'), jump(lessons.get('harness-pi'), 'compare', '并排看两者的证据边界'), lessonEntry('harness-swe-bench', '收尾 · 补丁怎样算解决'))),
    node('section', {class: 'resource-group'}, node('h2', {}, '按岗位选路线'),
      node('div', {class: 'track-grid'}, directions.map(([id, name, tag, detail]) => lessonEntry(id,
        [node('small', {}, tag), node('strong', {}, name), node('span', {}, detail)], {class: 'track-entry'})))),
    node('section', {class: 'resource-group'}, node('h2', {}, '其他方向只读一份？'),
      node('p', {}, '检索应用先读中文 All-in-RAG，BEIR 只作相关性排序对照；想弄懂模型本身，先读 Raschka 第 2–4 章。模型、微调和推理服务仍有独立路线。'),
      node('div', {class: 'related-links'}, ['guide-rag', 'guide-beir', 'guide-gpt'].map(id => lessonEntry(id))),
      link('#resources', `查看 ${course.sources.length} 张原始资料与岗位来源卡 →`)),
    renderFoundationsEntry(),
    node('section', {class: 'resource-group'}, node('h2', {}, '已有学习记录或更想动手？'),
      node('p', {}, '旧课和六个借阅实验全部保留，原有已读/错题记录沿用。专精课只读上游、手推教学案例，不需要安装、训练或付费。'),
      node('div', {class: 'related-links'}, lessonEntry('tool-loop', '原 Agent 第一课'), jump(lessons.get('tool-loop'), 'lab', '已有浏览器实验'),
        lessonEntry('interview-proof', '准备 3–5 分钟自讲'), link('#review', '进度与错题'))));
}

function renderBookshelf() {
  return node('article', {class: 'sheet'}, pageHead(node('p', {class: 'eyebrow'}, '项目阅读'), '上游项目精读', 'projects',
    '学 Harness 可从 Runner 的工具回填或 LangGraph 的中断恢复读起。对读 Claude Code 与 Pi 后，比较 τ-bench 的任务终局和 SWE-bench 的补丁判分。检索、模型、微调和推理方向可从后面的五份导读选读。'),
    node('ul', {class: 'shelf'}, bookshelf.map(([id, name, label, detail]) => node('li', {},
      node('div', {}, node('p', {class: 'eyebrow'}, label), node('h2', {}, lessonEntry(id, name)), node('p', {}, detail)),
      jump(lessons.get(id), 'links', '原文与版本')))),
    relatedList(['track-app','track-model','track-serving','interview-proof'], '读完后：求职与讲解'));
}

function renderSource(source) {
  const related = course.lessons.filter(l => l.sources?.includes(source.id)).map(l => l.id);
  return node('article', {class: 'sheet'}, pageHead(node('p', {class: 'eyebrow'}, source.kind), source.title,
    `source-${source.id}`, `${source.by} · ${source.version}`),
    node('section', {class: 'lesson-section'}, node('h2', {}, '这次具体读了什么'), node('p', {}, source.scope),
      node('h2', {}, '关键方法'), node('p', {}, source.method), node('h2', {}, '成立条件与局限'), node('p', {}, source.limit),
      node('h2', {}, '带着问题回课程'), node('p', {}, source.use)),
    node('section', {class: 'resource-group'}, node('h2', {}, '一方原文：建议打开的章节或函数'),
      caption(course.standalone ? '独立版不联网；以下为可复制的原始地址。' : '点击才会在新标签打开外部站点；不需要运行项目。'),
      node('ul', {class: 'resource-list'}, source.links.map(([name, url]) => node('li', {},
        course.standalone ? [node('strong', {}, name), node('small', {class: 'hint'}, url)] : link(url, `${name} ↗`, {target:'_blank', rel:'noopener noreferrer'}))))),
    relatedList(related, '回到关联课程'), link('#resources', '← 全部原始资料'));
}
