"""Drive the shipped page in actual Chromium (Python Playwright is only a test dependency)."""
import argparse
from pathlib import Path
import re
from urllib.parse import urljoin, urlparse

from playwright.sync_api import expect, sync_playwright


def has(page, selector, text):
    expect(page.locator(selector)).to_contain_text(text)


def choose(page, name, value):
    page.locator(f"#{name}").select_option(str(value))


def click(page, id_):
    page.locator(f"#{id_}").click()


def expect_url(page, suffix):
    expect(page).to_have_url(re.compile(re.escape(suffix) + r'$'))


def route(page, where, expected_id=None):
    page.locator(f"main a[href='#{where}']").first.click()
    expect_url(page, f"#{where}")
    if expected_id:
        expect(page.locator(f"#{expected_id}")).to_be_focused()


def no_overflow(page):
    sizes = page.evaluate("""() => ({width: document.documentElement.clientWidth,
      scroll: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)})""")
    assert sizes['scroll'] <= sizes['width'], (page.url, sizes)


def observed(page):
    problems = []
    page.on('pageerror', lambda e: problems.append(f'pageerror {e}'))
    page.on('console', lambda m: problems.append(f'console {m.text}') if m.type == 'error' else None)
    page.on('response', lambda r: problems.append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
    return problems


def quiz(page, anchor, choice, keyboard=False):
    form = page.locator(f'#{anchor}')
    radio = form.locator('input[type=radio]').nth(choice)
    if keyboard:
        radio.focus()
        expect(radio).to_be_focused()
        page.keyboard.press('Space')
        expect(radio).to_be_checked()
        page.keyboard.press('Tab')
        expect(form.get_by_role('button', name='核对这题')).to_be_focused()
        page.keyboard.press('Enter')
    else:
        radio.check()
        form.get_by_role('button', name='核对这题').click()


def borrow(page, exhaustive):
    choose(page, 'borrow-source', 'course-books')
    page.locator('#borrow-days').fill('45')
    submit = page.get_by_role('button', name='核对证据与天数')
    submit.click()
    has(page, '#borrow-result', '来源选错了')
    choose(page, 'borrow-source', 'general-books')
    page.locator('#borrow-days').fill('30')
    submit.click()
    has(page, '#borrow-result', '你算的是首次借期')
    page.locator('#borrow-days').fill('45')
    submit.click()
    has(page, '#borrow-result', '正确，合计 45 天')
    has(page, '.trace', '30 + 15 = 45')
    choose(page, 'borrow-scenario', 'course-books')
    choose(page, 'borrow-source', 'course-books')
    page.locator('#borrow-days').fill('21')
    submit.click()
    has(page, '#borrow-result', '正确，合计 21 天')
    choose(page, 'borrow-scenario', 'ebook')
    choose(page, 'borrow-source', 'insufficient')
    expect(page.locator('#borrow-days')).to_be_hidden()
    submit.click()
    has(page, '#borrow-result', '正确：资料不足，停止')
    expect(page.locator('.trace li')).to_have_count(2)
    if exhaustive:
        choose(page, 'borrow-scenario', 'ambiguous')
        choose(page, 'borrow-source', 'clarify')
        submit.click()
        has(page, '#borrow-result', '正确：请先澄清')
        choose(page, 'borrow-scenario', 'journals')
        choose(page, 'borrow-source', 'journals')
        page.locator('#borrow-days').fill('10')
        submit.click()
        has(page, '#borrow-result', '正确，合计 10 天')


def learner_journey(browser, url, width, dark, screenshots):
    context = browser.new_context(viewport={'width': width, 'height': 900 if width > 700 else 812},
                                  color_scheme='dark' if dark else 'light', is_mobile=width < 500, has_touch=width < 500)
    page = context.new_page()
    problems = observed(page)
    page.goto(url)
    has(page, 'main h1', '第一次工具调用')
    has(page, '#tool-loop--trace + p', 'tool_call_id')
    no_overflow(page)
    if screenshots and width > 700:
        page.screenshot(path=str(screenshots / 'course-desktop.png'))
    page.keyboard.press('Tab')
    expect(page.locator('#skip-link')).to_be_focused()
    page.keyboard.press('Enter')
    expect(page.locator('#main')).to_be_focused()
    if width < 500:
        expect(page.locator('#phase-list')).to_be_hidden()
        click(page, 'toc-toggle')
        expect(page.locator('#phase-list')).to_be_visible()
        assert page.locator('#toc-toggle').get_attribute('aria-expanded') == 'true'
        click(page, 'toc-toggle')
    lab = page.get_by_role('link', name='打开浏览器实验')
    lab.focus()
    page.keyboard.press('Enter')
    expect(page.locator('#tool-loop--lab')).to_be_focused()
    borrow(page, exhaustive=width > 700)
    no_overflow(page)
    if screenshots and width < 500:
        page.locator('#tool-loop--lab').scroll_into_view_if_needed()
        page.screenshot(path=str(screenshots / 'course-phone-lab.png'))
    if width > 700:
        page.get_by_text('到对应 Python 项目实操与自测').click()
        page.get_by_role('link', name='P1 项目说明：输入、独立练习和验收').click()
        expect_url(page, '/projects/react-agent/README.md')
        has(page, 'body', '校图书馆借阅规则助手')
        page.go_back()
        expect_url(page, '#tool-loop--lab')
        has(page, '#tool-loop--lab', '借阅规则助手')
    route(page, 'tool-loop--quiz', 'tool-loop--quiz')
    quiz(page, 'tool-loop--q-u6', 0, keyboard=True)
    has(page, '#tool-loop--q-u6-feedback', '来源适用范围不对')
    page.goto(url)
    expect(page.locator('#resume-link')).to_have_attribute('href', '#tool-loop--q-u6')
    click(page, 'resume-link')
    has(page, '#tool-loop--q-u6-feedback', '还没有答对')
    page.reload()
    has(page, '#tool-loop--q-u6-feedback', '来源适用范围不对')
    click(page, 'review-link')
    has(page, 'main', '待复习错题（1）')
    route(page, 'tool-loop--evidence', 'tool-loop--evidence')
    page.go_back()
    has(page, 'main h1', '进度与错题')
    route(page, 'tool-loop--q-u6', 'tool-loop--q-u6')
    quiz(page, 'tool-loop--q-u6', 1, keyboard=True)
    has(page, '#tool-loop--q-u6-feedback', '合计 21 天')
    quiz(page, 'tool-loop--q-u5', 2)
    has(page, '#lesson-status', '未标已读 · 已通过')
    click(page, 'mark-read')
    has(page, '#lesson-status', '已读 · 已通过')
    click(page, 'review-link')
    has(page, 'main', '待复习错题（0）')
    assert page.locator('#review-progress dd').all_inner_texts() == ['1 / 25', '1 / 25', '0']
    page.locator('#search').fill('归还点')
    has(page, '#results', 'RAG 基础')
    page.locator('#search-items a[data-result=retrieval]').press('Enter')
    expect_url(page, '#retrieval--evidence')
    expect(page.locator('#retrieval--evidence')).to_be_focused()
    route(page, 'retrieval--lab', 'retrieval--lab')
    choose(page, 'rag-case', 1)
    choose(page, 'rag-method', 'bm25')
    has(page, '#rag-result', '0 个候选 · 拒答')
    choose(page, 'rag-method', 'hybrid')
    has(page, '#rag-candidates', '一楼流通台')
    choose(page, 'rag-case', 2)
    choose(page, 'rag-k', 3)
    has(page, '#rag-result', '0 个候选')
    route(page, 'retrieval-scale', 'retrieval-scale')
    page.go_back()
    expect_url(page, '#retrieval--lab')
    no_overflow(page)
    assert not problems, problems
    context.close()
    print(f'PASS 读课→键盘操作→实验切换→错题反馈→刷新/继续→复习→下一课：{width}px / {"dark" if dark else "light"}', flush=True)


def labs(browser, url):
    context = browser.new_context(viewport={'width': 1440, 'height': 900})
    page = context.new_page()
    problems = observed(page)
    page.goto(url + '#retrieval--lab')
    choose(page, 'rag-case', 1)
    choose(page, 'rag-method', 'vector')
    has(page, '#rag-candidates', 'return-desk')
    choose(page, 'rag-case', 0)
    has(page, '#rag-candidates', '初始借期 14 天')
    choose(page, 'rag-k', 1)
    expect(page.locator('#rag-candidates article')).to_have_count(1)
    choose(page, 'rag-k', 3)
    expect(page.locator('#rag-candidates article')).to_have_count(3)
    page.goto(url + '#collaboration--lab')
    choose(page, 'review-budget', 1)
    for _ in range(3):
        click(page, 'review-step')
    has(page, '#review-lab-result', 'rejected')
    has(page, '.trace', '草稿 45 天，原规则 30 天')
    choose(page, 'review-budget', 2)
    for _ in range(5):
        click(page, 'review-step')
    has(page, '#review-lab-result', '普通图书初始借期 30 天')
    choose(page, 'review-scenario', 'notice')
    for _ in range(3):
        click(page, 'review-step')
    has(page, '#review-lab-result', '课程教材初始借期 14 天')
    choose(page, 'review-scenario', 'missing')
    click(page, 'review-step')
    has(page, '#review-lab-result', 'missing')
    expect(page.locator('.trace li')).to_have_count(1)
    page.goto(url + '#gui--lab')
    choose(page, 'gui-replay', 'drift')
    for _ in range(2):
        click(page, 'gui-observe')
        click(page, 'gui-act')
    has(page, '#gui-result', 'target_mismatch')
    page.locator('#gui-shift').check()
    click(page, 'gui-act')
    has(page, '#gui-result', 'observe_first')
    click(page, 'gui-observe')
    page.locator('#gui-x').fill('480')
    click(page, 'gui-act')
    has(page, '#gui-result', 'outside_viewport')
    page.locator('#gui-x').fill('160')
    page.locator('#gui-y').fill('220')
    click(page, 'gui-act')
    has(page, '#gui-result', '初始借期 14 天')
    page.locator('#gui-shift').uncheck()
    choose(page, 'gui-replay', 'register')
    for _ in range(3):
        click(page, 'gui-observe')
        click(page, 'gui-act')
    has(page, '#gui-result', 'waiting_confirmation')
    page.locator('#gui-approve').check()
    click(page, 'gui-act')
    has(page, '#gui-result', '本次演练已登记')
    page.goto(url + '#reasoning--lab')
    has(page, '#votes-result', '24 天（2/3 票）')
    has(page, '#votes-details', '模型轮次 9 · 工具调用 6')
    choose(page, 'votes-case', 'single')
    has(page, '#votes-result', '21 天（1/1 票）')
    choose(page, 'votes-case', 'split')
    has(page, '#votes-result', 'no_consensus')
    has(page, '#votes-details', '23 天 × 1；24 天 × 1；25 天 × 1')
    choose(page, 'votes-case', 'wrong-majority')
    has(page, '#votes-result', '多数答案与工具证据冲突')
    has(page, '#votes-result', '25 天（2/3 票）')
    page.locator('#votes-verify').check()
    has(page, '#votes-result', 'no_consensus')
    has(page, '#votes-details', '与工具证据不符，剔除')
    choose(page, 'votes-case', 'compare')
    choose(page, 'votes-turns', 2)
    has(page, '#votes-details', '有效票：无')
    page.goto(url + '#long-loop--lab')
    click(page, 'loop-enqueue')
    click(page, 'loop-enqueue')
    has(page, '#loop-result', 'already_queued')
    click(page, 'loop-approve')
    has(page, '#loop-result', 'approval_denied')
    click(page, 'loop-tick')
    click(page, 'loop-tick')
    has(page, '#loop-tasks', 'awaiting_approval')
    click(page, 'loop-power')
    expect(page.locator('#loop-tick')).to_be_disabled()
    click(page, 'loop-power')
    has(page, '#loop-result', '已从快照恢复')
    click(page, 'loop-tick')
    has(page, '#loop-result', 'idle')
    click(page, 'loop-approve')
    has(page, '#loop-tasks', '结果为空')
    click(page, 'loop-tick')
    has(page, '#loop-tasks', '初始借期 14 天')
    click(page, 'loop-tick')
    expect(page.locator('.trace li').filter(has_text='→ done')).to_have_count(1)
    click(page, 'loop-reset')
    choose(page, 'loop-job', 'journal-guide')
    click(page, 'loop-enqueue')
    click(page, 'loop-tick')
    click(page, 'loop-tick')
    has(page, '#loop-tasks', 'revision')
    has(page, '.trace', '初稿 17 天，规则 7 天')
    click(page, 'loop-tick')
    click(page, 'loop-tick')
    click(page, 'loop-approve')
    click(page, 'loop-mutate')
    click(page, 'loop-tick')
    has(page, '#loop-tasks', 'blocked')
    has(page, '#loop-tasks', '结果为空')
    assert not problems, problems
    context.close()
    print('PASS P2–P6：候选/拒答、退回/无公告、漂移/批准、分歧/预算、重启/一次完成/版本阻断', flush=True)


def audit_routes(browser, url):
    context = browser.new_context(viewport={'width': 375, 'height': 812})
    page = context.new_page()
    problems = observed(page)
    page.goto(url)
    lessons = page.locator('#course-data').evaluate('(el) => JSON.parse(el.textContent).lessons')
    anchors = {'#home', '#review', '#resources', '#main'}
    for lesson in lessons:
        root = '#' + lesson['id']
        anchors.add(root)
        anchors.update(f"{root}--{s['id']}" for s in lesson['sections'])
        anchors.update(f"{root}--q-{q['id']}" for q in lesson['questions'])
        anchors.update({root + '--quiz', root + '--links'})
        if lesson['lab']:
            anchors.add(root + '--lab')
    links = set()
    choices = 0
    for lesson in lessons:
        page.goto(url + '#' + lesson['id'])
        expect(page.locator('main h1')).to_have_text(lesson['title'])
        no_overflow(page)
        dups = page.evaluate("""() => Array.from(document.querySelectorAll('[id]'), el => el.id)
          .filter((id, idx, ids) => ids.indexOf(id) !== idx)""")
        assert not dups, (page.url, dups)
        for q in lesson['questions']:
            key = f"{lesson['id']}--q-{q['id']}"
            for n, (_, explanation) in enumerate(q['options']):
                if n != q['answer']:
                    quiz(page, key, n)
                    has(page, f'#{key}-feedback', explanation)
                    choices += 1
            quiz(page, key, q['answer'])
            has(page, f'#{key}-feedback', '正确')
            has(page, f'#{key}-feedback', q['options'][q['answer']][1])
            choices += 1
        has(page, '#lesson-status', '已通过')
        links.update(page.locator('a[href]').evaluate_all('(els) => els.map(el => el.getAttribute("href"))'))
    page.goto(url + '#resources')
    no_overflow(page)
    links.update(page.locator('a[href]').evaluate_all('(els) => els.map(el => el.getAttribute("href"))'))
    assert {href for href in links if href.startswith('#')} <= anchors
    files = {urljoin(url, ref) for ref in links if not ref.startswith('#')}
    for ref in sorted(files):
        response = context.request.head(ref)
        assert response.ok and 'text/plain' in response.headers['content-type'], (ref, response.status)
    for blocked in ('/transcript', '/.git/config'):
        assert context.request.get(urljoin(url, blocked)).status == 404
    assert not problems, problems
    context.close()
    print(f'PASS {len(lessons)} 课在 375px 无横滚；{choices} 个选项匹配既定解析；{len(files)} 个本地资料目标可达', flush=True)


def storage_blocked(browser, url):
    context = browser.new_context()
    context.add_init_script("Object.defineProperty(window, 'localStorage', {get() {throw new DOMException('blocked', 'SecurityError')}})")
    page = context.new_page()
    problems = observed(page)
    page.goto(url + '#tool-loop--q-u6')
    quiz(page, 'tool-loop--q-u6', 0)
    has(page, '#tool-loop--q-u6-feedback', '来源适用范围不对')
    click(page, 'review-link')
    has(page, 'main', '存储不可用')
    has(page, 'main', '待复习错题（1）')
    page.reload()
    has(page, 'main', '待复习错题（0）')
    assert not problems, problems
    context.close()
    print('PASS 拒绝 localStorage 时仍可正常答题并在本次会话复习', flush=True)


def offline_file(browser, html, standalone):
    context = browser.new_context(offline=True, viewport={'width': 390, 'height': 820})
    page = context.new_page()
    problems = observed(page)
    reqs = []
    page.on('request', lambda r: reqs.append(r.url))
    base = html.resolve().as_uri()
    page.goto(base)
    has(page, 'main h1', '第一次工具调用')
    if standalone:
        has(page, '#preview-note', '离线')
    route(page, 'tool-loop--lab', 'tool-loop--lab')
    choose(page, 'borrow-source', 'general-books')
    page.locator('#borrow-days').fill('45')
    page.get_by_role('button', name='核对证据与天数').click()
    has(page, '#borrow-result', '正确，合计 45 天')
    route(page, 'tool-loop--quiz', 'tool-loop--quiz')
    quiz(page, 'tool-loop--q-u6', 1)
    has(page, '#tool-loop--q-u6-feedback', '21 天')
    no_overflow(page)
    assert reqs == [base] and not problems, (reqs, problems)
    context.close()
    print(f'PASS file:// 离线打开课文、实验与自测，无附加请求：{html.name}', flush=True)


def sandboxed_preview(browser, html):
    """Embedded viewers may allow scripts but not form submission or storage."""
    context = browser.new_context(offline=True, viewport={'width': 410, 'height': 850})
    page = context.new_page()
    problems = observed(page)
    reqs = []
    page.on('request', lambda r: reqs.append(r.url))
    page.set_content('<iframe sandbox="allow-scripts" title="离线试学" width="390" height="812"></iframe>')
    page.locator('iframe').evaluate('(el, source) => el.srcdoc = source', html.read_text(encoding='utf-8'))
    frame = page.frame_locator('iframe')
    frame.get_by_role('link', name='打开浏览器实验').click()
    expect(frame.locator('#tool-loop--lab')).to_be_focused()
    frame.locator('#borrow-source').select_option('general-books')
    frame.locator('#borrow-days').fill('45')
    frame.get_by_role('button', name='核对证据与天数').press('Enter')
    expect(frame.locator('#borrow-result')).to_contain_text('正确，合计 45 天')
    form = frame.locator('#tool-loop--q-u6')
    form.locator('input[type=radio]').first.check()
    form.get_by_role('button', name='核对这题').click()
    expect(form.locator('.feedback')).to_contain_text('来源适用范围不对')
    frame.get_by_role('link', name=re.compile('进度与错题')).first.click()
    expect(frame.locator('main')).to_contain_text('待复习错题（1）')
    assert not reqs and not problems, (reqs, problems)
    context.close()
    print('PASS 带走版在仅允许脚本的离线嵌入框中可核对实验和复习错题', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8765/course/')
    parser.add_argument('--file', type=Path, default=Path(__file__).resolve().parents[1] / 'index.html')
    parser.add_argument('--preview', type=Path)
    parser.add_argument('--screenshots', type=Path)
    options = parser.parse_args()
    if options.screenshots:
        options.screenshots.mkdir(parents=True, exist_ok=True)
    url = options.url
    assert urlparse(url).fragment == '', 'Supply a URL without a fragment'
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        print(f'Chromium {browser.version}', flush=True)
        learner_journey(browser, url, 1440, False, options.screenshots)
        learner_journey(browser, url, 375, True, options.screenshots)
        labs(browser, url)
        audit_routes(browser, url)
        storage_blocked(browser, url)
        offline_file(browser, options.file, False)
        if options.preview:
            offline_file(browser, options.preview, True)
            sandboxed_preview(browser, options.preview)


if __name__ == '__main__':
    main()
