const LAB_RENDERERS = {
  p1: renderBorrow, p2: renderRetrieval, p3: renderCollaboration,
  p4: renderGui, p5: renderReasoning, p6: renderLoop,
};

function renderBorrow({rules}) {
  const scenarios = [
    ['general-books', rules['general-books'].title], ['course-books', rules['course-books'].title],
    ['journals', rules.journals.title], ['ebook', '电子书'], ['ambiguous', '普通图书或课程教材'],
  ];
  const scenario = select('borrow-scenario', scenarios);
  const source = select('borrow-source', [['', '请选择依据'], ...Object.entries(rules).map(([id, r]) => [id, r.title]),
    ['insufficient', '没有适用规则'], ['clarify', '有多个候选，请先澄清']]);
  const days = node('input', {id: 'borrow-days', type: 'number', min: 0, step: 1, inputmode: 'numeric'});
  const daysField = field('合计天数', days);
  const prompt = node('p', {id: 'borrow-prompt'});
  const result = feedbackBox('borrow-result');
  const trace = traceList('本次选证与工具轨迹');
  const tracePanel = node('div', {class: 'stack', hidden: true}, node('h3', {}, '本次选证与工具轨迹'), trace);
  const form = node('form', {class: 'stack', novalidate: true},
    field('资料类别', scenario), prompt, field('回答依据', source), daysField,
    node('div', {class: 'button-row'}, button('核对证据与天数', {type: 'submit'})), result);
  const evidence = node('div', {class: 'lab-panel'}, node('h3', {}, '可用规则'),
    caption('先核对条款的适用对象，然后才取借期。'), node('dl', {class: 'rules'}, Object.entries(rules).map(([id, r]) =>
      node('div', {}, node('dt', {}, r.title, ' ', code(id)),
        node('dd', {}, `初始 ${r.loan_days} 天；续借一次加 ${r.renewal_days} 天。`)))));
  const clear = () => {
    result.replaceChildren();
    tracePanel.hidden = true;
    for (const control of [source, days]) control.removeAttribute('aria-invalid');
  };
  const updateFields = () => {
    days.disabled = ['clarify', 'insufficient'].includes(source.value);
    daysField.hidden = days.disabled;
    clear();
  };
  const reset = () => {
    prompt.textContent = scenario.value === 'ambiguous' ? '「普通图书或课程教材续借一次，一共多少天？」' :
      `${scenario.selectedOptions[0].textContent}借满后续借一次，合计多少天？`;
    source.value = '';
    days.value = '';
    updateFields();
  };
  scenario.addEventListener('change', reset);
  source.addEventListener('change', updateFields);
  days.addEventListener('input', clear);
  onLocalCheck(form, () => {
    const id = scenario.value;
    const hits = id === 'ambiguous' ? ['course-books', 'general-books'] : rules[id] ? [id] : [];
    const verdict = borrowVerdict(rules, hits, source.value, days.value);
    const {state, total, rule} = verdict;
    const events = [traceRow('search_rules', hits.length ? `候选 ${hits.map(s => `\`${s}\``).join('、')}` : '候选为空。')];
    const show = (tone, title, detail) => feedback(result, tone, title, node('span', {}, ...rich(detail)));
    if (state === 'choose_source') {
      source.setAttribute('aria-invalid', 'true');
      show('warn', '先选回答依据', '有适用资料时选择对应条目；缺资料与多候选有各自的停止方式。');
      source.focus();
      return;
    }
    if (state === 'stop') {
      show('good', '正确：资料不足，停止', '没有电子书规则，不调用读取或计算工具；说明缺什么。');
      events.push(traceRow('停止', '缺电子书规则，不能给出天数。'));
    } else if (state === 'clarify') {
      show('good', '正确：请先澄清', '有两个候选，不应该任意选一个。请读者说明是哪一种资料。');
      events.push(traceRow('请求澄清', '尚未执行读规则或计算工具。'));
    } else if (state === 'no_evidence' || state === 'ambiguous' || state === 'wrong_source') {
      if (state === 'no_evidence') show('warn', '没有支持这类资料的规则', '即使能算出数字，也不是电子书的出处。请选择「没有适用规则」。');
      if (state === 'ambiguous') show('warn', '先消除多候选', '两条规则的借期不同；题目没有指定资料，请先澄清。');
      if (state === 'wrong_source') show('warn', '来源选错了', `先选 \`${verdict.expected}\`（${rules[verdict.expected].title}）；不能挪用另一条规则。`);
      source.setAttribute('aria-invalid', 'true');
      events.push(traceRow('停止', '选证未通过，未执行读取与计算。'));
    } else {
      events.push(traceRow('read_rule', `\`${source.value}\`：初始 ${rule.loan_days} 天，续借加 ${rule.renewal_days} 天。`));
      if (state === 'ok') {
        show('good', `正确，合计 ${total} 天`, `依据 \`${source.value}\`，${rule.loan_days} + ${rule.renewal_days} = ${total}。`);
        events.push(traceRow('add_days', `${rule.loan_days} + ${rule.renewal_days} = ${total}`),
          traceRow('返回答案', `合计 ${total} 天。来源 [${source.value}]。`));
      } else {
        days.setAttribute('aria-invalid', 'true');
        if (state === 'only_first') show('warn', '你算的是首次借期', `依据正确，还要加同一条规则规定的 ${rule.renewal_days} 天。`);
        else if (state === 'invalid_days') show('warn', '合计需要非负整数', '依据正确，填初始借期和一次续借的总和。');
        else show('warn', '依据正确，重新相加', `请核对 ${rule.loan_days} 和 ${rule.renewal_days} 两个数。`);
        events.push(traceRow('检查计算', '合计未验证，尚不能给出答案。'));
      }
    }
    trace.replaceChildren(...events);
    tracePanel.hidden = false;
  });
  source.setAttribute('aria-describedby', result.id);
  days.setAttribute('aria-describedby', result.id);
  reset();
  return node('div', {class: 'lab-frame'}, node('div', {class: 'lab-grid'}, evidence, form), tracePanel);
}

function renderRetrieval({retrieval: data}) {
  const questions = select('rag-case', data.cases.map(({question}, i) => [i, question]));
  const modes = {bm25: 'BM25 · 字面词项', vector: '词频向量 · 含别名', hybrid: '混合 · RRF'};
  const mode = select('rag-method', data.methods.map(key => [key, modes[key]]));
  const limit = select('rag-k', [[1, 'Top-1'], [2, 'Top-2'], [3, 'Top-3']]);
  const result = feedbackBox('rag-result');
  const candidates = node('div', {class: 'stack', id: 'rag-candidates'});
  const explanation = node('p', {class: 'caption'});
  const update = () => {
    const scenario = data.cases[Number(questions.value)];
    const way = mode.value;
    const ranked = scenario.rankings[way];
    const hits = ranked.slice(0, Number(limit.value));
    const alias = Object.entries(data.aliases).find(([before]) => scenario.question.includes(before));
    explanation.textContent = way === 'bm25' ? '只按词项匹配，本分支不替换别名。' :
      `${way === 'hybrid' ? '用 RRF 融合两路排名。' : '用稀疏词频向量的余弦相似度。'}` +
      (alias ? ` 向量分支改写「${alias[0]}」为「${alias[1]}」。` : ' 这个查询没有触发别名替换。');
    candidates.replaceChildren(...hits.map((id, i) => {
      const chunk = data.chunks[id];
      return node('article', {class: 'lab-panel'},
        node('h3', {}, `#${i + 1} `, code(id)), caption(`原文件：${chunk.file}`),
        node('p', {}, chunk.text));
    }));
    if (hits.length) {
      feedback(result, 'good', `返回 ${hits.length}/${ranked.length} 个候选`,
        node('span', {}, '本地摘录首位原文并引用 ', code(`[${hits[0]}]`), '；其余候选供检查。'));
    } else {
      feedback(result, 'warn', '0 个候选 · 拒答', node('span', {}, '库中没有匹配的资料，暂时无法回答。调大 K 不会制造证据。'));
    }
  };
  for (const el of [questions, mode, limit]) el.addEventListener('change', update);
  const metrics = node('details', {class: 'lab-docs'}, node('summary', {}, '查看基线评估（2 条有答案，1 条无答案）'),
    table('只计算项目 cases.json 的三条问题', ['检索方式', '首位命中', '证据匹配', '无资料拒答'],
      data.metrics.map(row => [modes[row.method], row.hit_at_1, row.evidence_matches, row.declined])));
  update();
  return node('div', {class: 'lab-frame'}, field('检索问题', questions),
    node('div', {class: 'form-row'}, field('检索方式', mode), field('查看候选数', limit)), explanation, result, candidates, metrics);
}

function renderCollaboration({rules, briefs}) {
  const choices = {notice: 'notice · 教材正常公告', revise: 'revise · 普通图书首稿有误', missing: 'missing · 无电子书资料'};
  const scenario = select('review-scenario', Object.keys(briefs).map(id => [id, choices[id]]));
  scenario.value = 'revise';
  const budget = select('review-budget', [[2, '最多两稿'], [1, '最多一稿']]);
  const step = button('执行下一角色', {id: 'review-step'});
  const resetButton = button('重开场景', {id: 'review-reset', class: 'button secondary'});
  const result = feedbackBox('review-lab-result');
  const trace = traceList('角色交接轨迹');
  const values = node('p', {class: 'caption', id: 'review-shared'});
  const role = {researcher: '研究员', writer: '写作者', reviewer: '审校员'};
  let session;
  function draw() {
    values.textContent = `共享字段 · evidence: ${session.source ?? '空'} · draft: ${session.draft === null ? '空' : `${session.draft} 天`} · 已写 ${session.drafts} 稿`;
    if (session.next) {
      step.textContent = `执行${role[session.next]}`;
      feedback(result, session.status === 'revision' ? 'warn' : '', `下一步：${role[session.next]}`,
        node('span', {}, session.status === 'revision' ? '审校已退回；写作者将接收修订值。' : '按顺序检查每个角色交出的字段。'));
    } else {
      step.textContent = '本轮已停止，重开场景';
      feedback(result, session.notice ? 'good' : 'warn', session.status,
        node('span', {}, session.notice ?? '没有合格公告。查看轨迹定位停止原因。'));
    }
  }
  const reset = () => {
    session = startCollaboration();
    trace.replaceChildren();
    draw();
  };
  step.addEventListener('click', () => {
    if (!session.next) return reset();
    session = collaborationStep(session, briefs[scenario.value], rules, Number(budget.value));
    trace.append(traceRow(...session.event));
    draw();
  });
  for (const el of [scenario, budget]) el.addEventListener('change', reset);
  resetButton.addEventListener('click', reset);
  reset();
  return node('div', {class: 'lab-frame'}, node('div', {class: 'form-row'}, field('公告简报', scenario), field('返工预算', budget)),
    caption('变更简报或预算会清空本轮。研究员 → 写作者 → 审校员，每次只推进一个角色。'),
    node('div', {class: 'button-row'}, step, resetButton), values, result, trace);
}

function renderGui({replays, rules}) {
  const modes = {lookup: 'lookup · 查询', drift: 'drift · 旧坐标', register: 'register · 查询并登记'};
  const preset = select('gui-replay', Object.keys(replays).sort().map(key => [key, modes[key]]));
  preset.value = 'lookup';
  const shift = node('input', {id: 'gui-shift', type: 'checkbox'});
  const approved = node('input', {id: 'gui-approve', type: 'checkbox'});
  const gate = node('label', {class: 'toggle-field', for: approved.id, hidden: true}, approved, '确认本次演练登记（仅此动作）');
  const x = node('input', {id: 'gui-x', type: 'number', inputmode: 'numeric', min: 0, max: VIEW.width - 1, step: 1});
  const y = node('input', {id: 'gui-y', type: 'number', inputmode: 'numeric', min: 0, max: VIEW.height - 1, step: 1});
  const observe = button('观察当前画面', {id: 'gui-observe', class: 'button secondary'});
  const execute = button('执行坐标', {id: 'gui-act'});
  const resetButton = button('重放起点', {class: 'button quiet', id: 'gui-reset'});
  const result = feedbackBox('gui-result');
  const trace = traceList('观察与动作轨迹');
  const panel = node('div', {class: 'kiosk', 'aria-hidden': 'true'});
  const observation = node('p', {class: 'caption', id: 'gui-observation'});
  const command = node('p', {class: 'caption', id: 'gui-command'});
  let current = 'home', ix = 0, snapshot = null, dot = null;
  const action = () => replays[preset.value][ix];
  const describe = () => current === 'rule' ? `课程教材 · 初始借期 ${rules['course-books'].loan_days} 天` :
    current === 'registered' ? '本次演练已登记。' : '校图书馆自助台';
  const draw = () => {
    const rect = snapshot;
    const currentAction = action();
    const image = rect ? node('span', {class: 'kiosk-target', style: `top:${rect.y / VIEW.height * 100}%;height:${rect.h / VIEW.height * 100}%`}, rect.label) : null;
    const marker = dot ? node('span', {class: 'kiosk-dot', style: `left:${dot.x / VIEW.width * 100}%;top:${dot.y / VIEW.height * 100}%`}) : null;
    panel.replaceChildren(node('span', {class: 'kiosk-label'}, describe()));
    if (image) panel.append(image);
    if (marker) panel.append(marker);
    gate.hidden = currentAction?.target !== 'register-button';
    command.textContent = currentAction ? `脚本目标：${currentAction.target} · 原坐标 (${currentAction.x}, ${currentAction.y})` : '脚本已完成。';
    observation.textContent = !rect ? `${current} · ${currentAction ? '请获取此步的新观察' : describe()}` :
      `${current} · ${rect.label} · 目标范围 x=${rect.x}–${rect.x + rect.w - 1}，y=${rect.y}–${rect.y + rect.h - 1}`;
  };
  const prep = () => {
    x.value = action()?.x ?? '';
    y.value = action()?.y ?? '';
    approved.checked = false;
    snapshot = null;
    dot = null;
    draw();
  };
  const reset = () => {
    current = 'home'; ix = 0;
    trace.replaceChildren(); result.replaceChildren(); prep();
  };
  preset.addEventListener('change', reset);
  resetButton.addEventListener('click', reset);
  shift.addEventListener('change', () => {
    snapshot = null;
    dot = null;
    approved.checked = false;
    feedback(result, 'warn', '布局条件变化', node('span', {}, '旧观察失效；查询时请重新观察后再执行。'));
    draw();
  });
  observe.addEventListener('click', () => {
    snapshot = guiTarget(current, shift.checked);
    dot = null;
    draw();
    trace.append(traceRow('观察', observation.textContent));
    feedback(result, '', '已观察当前画面', node('span', {}, action() ? '比较目标范围和脚本，再决定输入坐标。' : describe()));
  });
  execute.addEventListener('click', () => {
    if (!action()) {
      feedback(result, 'good', '脚本已完成', node('span', {}, '如需比较其他动作，切换脚本或点击「重放起点」。'));
      return;
    }
    const proposed = {target: action().target, x: x.valueAsNumber, y: y.valueAsNumber};
    const next = guiAction(current, proposed, shift.checked, snapshot !== null, approved.checked);
    const messages = {
      observe_first: '每步执行前要获得当前观察；布局变化也会使旧观察失效。',
      action_denied: '目标与当前页面步骤不匹配。', outside_viewport: '请输入 480×320 视口内的整数坐标。',
      target_mismatch: '坐标未命中脚本目标；没有发生点击。重新观察后可改坐标重试。',
      waiting_confirmation: '目标命中，但尚未确认登记；页面保持在 rule。',
      clicked: `执行后核对状态：${next.screen}。`,
    };
    const position = `${proposed.x}, ${proposed.y}`;
    trace.append(traceRow(`动作 (${position})`, `\`${next.state}\` · ${messages[next.state]}`));
    if (next.state === 'clicked') {
      current = next.screen;
      ix += 1;
      prep();
    } else {
      if (snapshot && proposed.x >= 0 && proposed.y >= 0 && proposed.x < VIEW.width && proposed.y < VIEW.height) dot = proposed;
      draw();
    }
    feedback(result, next.state === 'clicked' ? 'good' : 'warn', next.state,
      node('span', {}, next.state === 'clicked' && !action() ? `${messages.clicked} ${describe()}` : messages[next.state]));
  });
  reset();
  return node('div', {class: 'lab-frame'}, field('坐标回放脚本', preset),
    node('label', {class: 'toggle-field', for: shift.id}, shift, '模拟布局变化：教材按钮下移 40 px'),
    panel, observation, command, node('div', {class: 'form-row'}, field('x 坐标', x), field('y 坐标', y)), gate,
    node('div', {class: 'button-row'}, observe, execute, resetButton), result, trace);
}

function renderReasoning({reasoning, rules}) {
  const cases = {...reasoning, 'wrong-majority': {...reasoning.compare, demo_offsets: [1, 1, 0]}};
  const labels = {single: 'single · 单规则', compare: 'compare · 比较，有多数', split: 'split · 三票分歧',
    'wrong-majority': '独立练习 · 错误多数'};
  const choice = select('votes-case', Object.keys(cases).map(id => [id, labels[id]]));
  choice.value = 'compare';
  const turns = select('votes-turns', [[4, '4 轮（基线）'], [2, '2 轮'], [1, '1 轮']]);
  const verify = node('input', {id: 'votes-verify', type: 'checkbox'});
  const question = node('p', {id: 'votes-question'});
  const result = feedbackBox('votes-result');
  const details = node('div', {class: 'stack', id: 'votes-details'});
  const run = () => {
    const input = cases[choice.value];
    const r = reasoningResult(input, rules, Number(turns.value), verify.checked);
    const types = {vote: '有效票', budget: '到达轮次上限，无票', evidence_mismatch: '与工具证据不符，剔除'};
    question.textContent = input.question;
    const rendered = r.answer ? `${rules[r.answer.id].title} · ${r.answer.days} 天（${r.answer.count}/${r.planned} 票）` :
      `尚无一致答案；须超过计划 ${r.planned} 票的一半。`;
    const conflicts = r.answer && r.answer.days !== r.expectedDays;
    feedback(result, r.answer && !conflicts ? 'good' : 'warn',
      r.answer ? (conflicts ? '多数答案与工具证据冲突' : '产生多数答案') : 'no_consensus', node('span', {}, rendered));
    const evidence = r.terms.length === 1 ? `${r.terms[0].total} 天` : `${Math.max(...r.terms.map(t => t.total))} − ${Math.min(...r.terms.map(t => t.total))} = ${Math.abs(r.terms[0].total - r.terms[1].total)} 天`;
    details.replaceChildren(
      caption(`路由 ${r.route.join(' / ')} · 模型轮次 ${r.modelCalls} · 工具调用 ${r.toolCalls} · 计划 ${r.planned} 票`),
      table('逐样本的工具观察、候选与判定', ['样本', 'borrow_term 观察', '候选 / 判定'], r.ballots.map((b, i) => [i + 1,
        b.observed.map((term, j) => `term_${j + 1}：${term.id}=${term.total}`).join('；'),
        b.candidate ? `${b.candidate.id} / ${b.candidate.days} 天；${types[b.state]}` : types[b.state]])),
      caption(`有效票：${r.votes.map(v => `${v.days} 天 × ${v.count}`).join('；') || '无'}。`),
      r.ballots.some(b => b.observed.length === r.terms.length) ? caption(`用完整工具观察重算：${evidence}。多数答案仍要对照证据。`) : null,
      caption(verify.checked ? '此开关演示项目独立练习的算术校验扩展。' : '关闭算术校验时，项目基线只核对格式和规则范围。'));
  };
  for (const el of [choice, turns, verify]) el.addEventListener('change', run);
  run();
  return node('div', {class: 'lab-frame'}, field('选择样本场景', choice), question, field('每次采样的模型轮数上限', turns),
    node('label', {class: 'toggle-field', for: verify.id}, verify, '用工具证据校验算术（教学扩展）'), result, details);
}

function renderLoop({jobs, rules}) {
  const job = select('loop-job', Object.entries(jobs).map(([id, spec]) => [id, `${id} · ${rules[spec.source_id].title}`]));
  const actionBar = node('div', {class: 'button-row'});
  const tick = button('触发一次 tick', {id: 'loop-tick'});
  const enqueue = button('所选任务入队', {id: 'loop-enqueue', class: 'button secondary'});
  const approve = button('批准所选草稿', {id: 'loop-approve', class: 'button secondary'});
  const power = button('结束模拟进程', {id: 'loop-power', class: 'button quiet'});
  const mutate = button('模拟批准后草稿漂移', {id: 'loop-mutate', class: 'button quiet'});
  const clear = button('重开空队列', {id: 'loop-reset', class: 'button quiet'});
  const result = feedbackBox('loop-result');
  const taskList = node('div', {id: 'loop-tasks', class: 'stack'});
  const trace = traceList('持久化事件');
  let runner = newLoop();
  let persisted = JSON.stringify(runner);
  const draw = () => {
    const saved = runner ?? JSON.parse(persisted);
    power.textContent = runner ? '结束模拟进程' : '启动新进程';
    for (const control of [tick, enqueue, approve, mutate]) control.disabled = !runner;
    const rows = orderJobs(saved);
    taskList.replaceChildren(...(rows.length ? rows.map(row => node('div', {class: 'lab-panel'},
      node('h3', {}, code(row.id), ' · ', row.state),
      caption(`规则快照 ${row.days} 天 · 优先级 ${row.priority} · 草稿 ${row.draft ?? '—'} · 批准 ${row.approved ?? '—'}`),
      node('p', {}, row.result ?? '结果为空。'))) : [caption('队列为空。先入队课程教材或外文期刊任务。')]));
    trace.replaceChildren(...saved.events.map(e => traceRow(`${e.id} → ${e.state}`, e.reason)));
  };
  const update = event => {
    persisted = JSON.stringify(runner);
    feedback(result, ['blocked', 'not_enqueued', 'approval_denied'].includes(event.state) ? 'warn' : event.state === 'done' ? 'good' : '',
      `${event.state}${event.id ? ` · ${event.id}` : ''}`, node('span', {}, event.reason));
    draw();
  };
  actionBar.append(enqueue, tick, approve, power, mutate, clear);
  enqueue.addEventListener('click', () => update(loopEnqueue(runner, job.value, jobs[job.value], rules[jobs[job.value].source_id])));
  tick.addEventListener('click', () => update(loopTick(runner)));
  approve.addEventListener('click', () => update(loopApprove(runner, job.value)));
  power.addEventListener('click', () => {
    if (runner) {
      persisted = JSON.stringify(runner);
      runner = null;
      feedback(result, '', '进程已结束', node('span', {}, '仅保留模拟的数据库快照。启动新进程可继续。'));
    } else {
      runner = JSON.parse(persisted);
      feedback(result, 'good', '已从快照恢复', node('span', {}, '任务、规则、草稿和批准状态不变。'));
    }
    draw();
  });
  mutate.addEventListener('click', () => {
    const current = runner.jobs[job.value];
    if (current?.state === 'approved') {
      current.draft += 1;
      update({id: current.id, state: 'snapshot_changed', reason: '只改了草稿值，批准快照不变；下一次 tick 应阻断。'});
    } else feedback(result, 'warn', '此时不能模拟批准后漂移', node('span', {}, '先让所选任务进入 approved。'));
  });
  clear.addEventListener('click', () => { runner = newLoop(); persisted = JSON.stringify(runner); result.replaceChildren(); draw(); });
  draw();
  return node('div', {class: 'lab-frame'}, field('任务', job),
    caption('建议先入队 course-guide：两次 tick 后结束、重启，先观察等待，再尝试批准。数据库在页面内模拟；刷新课程会重开实验。'),
    actionBar, result, taskList, node('h3', {}, '持久化事件'), trace);
}
