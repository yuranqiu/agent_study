// Deterministic teaching transitions; only fixed case IDs and bounded inputs are used.
function borrowVerdict(rules, candidates, source, rawDays) {
  if (!source) return {state: 'choose_source'};
  if (candidates.length === 0) return {state: source === 'insufficient' ? 'stop' : 'no_evidence'};
  if (candidates.length > 1) return {state: source === 'clarify' ? 'clarify' : 'ambiguous'};
  if (source !== candidates[0]) return {state: 'wrong_source', expected: candidates[0]};
  const rule = rules[source];
  const total = rule.loan_days + rule.renewal_days;
  if (rawDays.trim() === '' || !Number.isSafeInteger(Number(rawDays)) || Number(rawDays) < 0) {
    return {state: 'invalid_days', rule, total};
  }
  const days = Number(rawDays);
  return {state: days === total ? 'ok' : days === rule.loan_days ? 'only_first' : 'wrong_sum', rule, total};
}

function startCollaboration() {
  return {next: 'researcher', status: 'ready', drafts: 0, source: null, draft: null, notice: null, event: null};
}

function collaborationStep(state, brief, rules, budget) {
  const rule = rules[brief.source_id];
  const source = brief.source_id;
  if (state.next === 'researcher') {
    if (!rule) return {...state, next: null, status: 'missing',
      event: ['研究员', `找不到 \`${source}\`，没有证据，跳过写作与审校。`]};
    return {...state, next: 'writer', status: 'evidence', source,
      event: ['研究员', `交接证据 \`${source}\`：${rule.title}初始借期 ${rule.loan_days} 天。`]};
  }
  if (state.next === 'writer') {
    const draft = state.drafts === 0 ? brief.first_draft_days : rule.loan_days;
    return {...state, next: 'reviewer', status: 'draft', draft, drafts: state.drafts + 1,
      event: ['写作者', `第 ${state.drafts + 1} 稿：\`${source}\`，初始借期写作 ${draft} 天。`]};
  }
  if (state.next !== 'reviewer') return state;
  if (state.draft === rule.loan_days) {
    return {...state, next: null, status: 'approved', notice: `${rule.title}初始借期 ${state.draft} 天。来源 [${source}]。`,
      event: ['审校员', `草稿的 ${state.draft} 天与原规则一致，接受该稿。`]};
  }
  const revise = state.drafts < budget;
  return {...state, next: revise ? 'writer' : null, status: revise ? 'revision' : 'rejected',
    event: ['审校员', `草稿 ${state.draft} 天，原规则 ${rule.loan_days} 天。${revise ? '退回写作者修改。' : '稿数耗尽，不出公告。'}`]};
}

const VIEW = {width: 480, height: 320};
const KIOSK = {
  home: {target: 'search-button', y: 100, next: 'catalog', label: '查询借阅规则'},
  catalog: {target: 'course-button', y: 160, next: 'rule', label: '课程教材'},
  rule: {target: 'register-button', y: 220, next: 'registered', label: '登记本次演练'},
};
function guiTarget(screen, shifted) {
  if (!KIOSK[screen]) return null;
  const {y, ...rest} = KIOSK[screen];
  return {...rest, y: y + (screen === 'catalog' && shifted ? 40 : 0), x: 48, w: 224, h: 40};
}

function guiAction(screen, action, shifted, observed, approved) {
  const {target, x, y} = action;
  const rect = guiTarget(screen, shifted);
  if (!observed) return {state: 'observe_first', screen};
  if (!rect || rect.target !== target) return {state: 'action_denied', screen};
  if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 || x >= VIEW.width || y >= VIEW.height) {
    return {state: 'outside_viewport', screen};
  }
  if (x < rect.x || x >= rect.x + rect.w || y < rect.y || y >= rect.y + rect.h) {
    return {state: 'target_mismatch', screen};
  }
  if (target === 'register-button' && !approved) return {state: 'waiting_confirmation', screen};
  return {state: 'clicked', screen: rect.next};
}

function reasoningResult(input, rules, maxTurns, verifyMath) {
  const terms = input.source_ids.map(id => ({id, total: rules[id].loan_days + rules[id].renewal_days}));
  const fast = terms.length === 1;
  const route = fast ? ['fast', 'low'] : ['reasoning', 'medium'];
  const min = terms.reduce((a, b) => a.total <= b.total ? a : b);
  const days = fast ? min.total : Math.max(...terms.map(t => t.total)) - min.total;
  const planned = fast ? 1 : 3;
  const ballots = input.demo_offsets.slice(0, planned).map(offset => {
    const observed = terms.slice(0, maxTurns);
    const modelCalls = Math.min(maxTurns, terms.length + 1);
    if (modelCalls <= terms.length) return {observed, modelCalls, state: 'budget', candidate: null};
    const candidate = {id: min.id, days: days + offset};
    return {observed, modelCalls, candidate, state: (verifyMath && offset !== 0) || candidate.days < 0 ? 'evidence_mismatch' : 'vote'};
  });
  const tally = new Map();
  for (const b of ballots.filter(b => b.state === 'vote')) {
    const {id, days} = b.candidate;
    const key = `${id}:${days}`;
    tally.set(key, {id, days, count: (tally.get(key)?.count ?? 0) + 1});
  }
  const votes = [...tally.values()].sort((a, b) => b.count - a.count);
  return {route, terms, planned, ballots, votes, expectedDays: days, answer: votes.find(v => v.count > planned / 2) ?? null,
    modelCalls: ballots.reduce((n, b) => n + b.modelCalls, 0), toolCalls: ballots.reduce((n, b) => n + b.observed.length, 0)};
}

function newLoop() {
  return {jobs: {}, events: []};
}

function loopLog(db, job, state, reason, change = {}) {
  Object.assign(job, change, {state});
  const event = {id: job.id, state, reason};
  db.events.push(event);
  return event;
}

function orderJobs(db) {
  return Object.values(db.jobs).sort((a, b) => b.priority - a.priority || a.id.localeCompare(b.id));
}

function loopEnqueue(db, id, spec, rule) {
  if (db.jobs[id]) return {id, state: 'already_queued', reason: '已有同 ID 任务，不覆写规则快照。'};
  const job = {id, title: rule.title, source: spec.source_id, days: rule.loan_days, priority: spec.priority,
    first: spec.first_draft_days, draft: null, approved: null, result: null};
  db.jobs[id] = job;
  return loopLog(db, job, 'queued', '保存原规则快照。');
}

function loopTick(db) {
  const job = orderJobs(db).find(j => ['queued', 'revision', 'review', 'approved'].includes(j.state));
  if (!job) return {state: 'idle', reason: '没有可推进任务；待批准和终态不会被重新领取。'};
  if (job.state === 'queued') return loopLog(db, job, 'review', `写入初稿 ${job.first} 天。`, {draft: job.first});
  if (job.state === 'revision') return loopLog(db, job, 'review', `按规则快照改稿为 ${job.days} 天。`, {draft: job.days});
  if (job.state === 'review') {
    return job.draft === job.days ? loopLog(db, job, 'awaiting_approval', '审校通过，等待人工批准。') :
      loopLog(db, job, 'revision', `初稿 ${job.draft} 天，规则 ${job.days} 天，退回修订。`);
  }
  if (job.draft !== job.approved || job.draft !== job.days) {
    return loopLog(db, job, 'blocked', '草稿、批准版本与规则快照不一致，不产出。');
  }
  return loopLog(db, job, 'done', '验证通过，只写入一次结果。',
    {result: `${job.title}初始借期 ${job.days} 天。来源 [${job.source}]。`});
}

function loopApprove(db, id) {
  const job = db.jobs[id];
  if (!job) return {id, state: 'not_enqueued', reason: '请先入队。'};
  if (['approved', 'done'].includes(job.state)) return {id, state: 'already_approved', reason: '已有批准，不重复记录。'};
  if (job.state !== 'awaiting_approval') return {id, state: 'approval_denied', reason: `状态 ${job.state} 不允许批准。`};
  return loopLog(db, job, 'approved', `批准当前草稿 ${job.draft} 天，仍需下一次 tick 验证。`, {approved: job.draft});
}

if (typeof module === 'object' && module.exports) {
  module.exports = {borrowVerdict, startCollaboration, collaborationStep, guiTarget, guiAction, reasoningResult,
    newLoop, orderJobs, loopEnqueue, loopTick, loopApprove};
}
