// Tiny DOM helpers. Teaching text and learner inputs never become HTML.
const $ = selector => document.querySelector(selector);

function node(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === false || value === null || value === undefined) continue;
    el.setAttribute(key, value === true ? '' : String(value));
  }
  el.append(...children.flat(Infinity).filter(child => child !== null && child !== undefined));
  return el;
}

function rich(text) {
  return text.split(/(`[^`\n]+`|\*\*[^*\n]+\*\*)/g).map((part, i) => i % 2 === 0 ? part :
    part.startsWith('`') ? node('code', {}, part.slice(1, -1)) : node('strong', {}, part.slice(2, -2)));
}

const link = (href, label, attrs = {}) => node('a', {href, ...attrs}, label);
const button = (label, attrs = {}) => node('button', {type: 'button', class: 'button', ...attrs}, label);
const caption = text => node('p', {class: 'caption'}, text);
const code = text => node('code', {}, text);
const pre = text => node('pre', {}, code(text));
const feedbackBox = id => node('div', {id, class: 'feedback', role: 'status', 'aria-atomic': 'true'});
const live = el => el.setAttribute('aria-live', 'polite');

function onLocalCheck(form, check) {
  const handle = event => {
    event.preventDefault();
    check();
  };
  form.addEventListener('submit', handle);
  // Some embedded viewers allow scripts but block native form submission.
  form.querySelector('button[type="submit"]').addEventListener('click', handle);
}

function feedback(el, tone, title, ...body) {
  el.dataset.tone = tone;
  el.replaceChildren(node('strong', {}, title), ...body.flat());
}

function select(id, items) {
  return node('select', {id}, items.map(([value, text]) => node('option', {value}, text)));
}

function field(label, control, hint = '') {
  const hintId = `${control.id}-hint`;
  if (hint) control.setAttribute('aria-describedby', hintId);
  return node('div', {class: 'field'}, node('label', {for: control.id}, label), control,
    hint ? node('small', {class: 'hint', id: hintId}, hint) : null);
}

function traceList(label = '运行轨迹') {
  return node('ol', {class: 'trace', 'aria-label': label});
}

function traceRow(title, detail) {
  return node('li', {}, node('strong', {}, title), ' · ', ...rich(detail));
}

function table(captionText, labels, rows) {
  return node('div', {class: 'table-wrap'}, node('table', {class: 'table'},
    node('caption', {}, captionText),
    node('thead', {}, node('tr', {}, labels.map(label => node('th', {scope: 'col'}, label)))),
    node('tbody', {}, rows.map(row => node('tr', {}, row.map(value => node('td', {}, value)))))));
}
