"""生成正式课程、可审阅的覆盖映射和可选的单文件离线版（标准库）。"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import sys

COURSE = Path(__file__).resolve().parent
ROOT = COURSE.parent
SLUG = re.compile(r"[a-z][a-z0-9-]*")
SECTION = re.compile(r"## (.+) \{#([a-z][a-z0-9-]*)\}")
LABS = {
    "p1": ("借阅规则助手", "标准库；固定模型替身，根据工具观察推进。",
           "python3 -B projects/react-agent/agent.py --trace", ""),
    "p2": ("RAG 知识库助手", "标准库；构建时用项目的检索器生成候选，浏览器按选择展示结果。",
           "python3 -B projects/rag-assistant/rag.py --eval", ""),
    "p3": ("多角色审校", "规则驱动的 LangGraph 节点；首次安装需要 uv、Python 3.12 与 LangGraph。",
           "python -B projects/multi-agent/workflow.py revise --trace", "langgraph==1.0.10"),
    "p4": ("GUI 操作回放", "真实项目需要 uv、Python 3.12、Playwright 与对应 Chromium，按说明安装浏览器。",
           "python -B projects/gui-agent/replay.py drift --trace", "playwright==1.65.2"),
    "p5": ("推理与工具投票", "标准库；真实 CLI 的默认决策为固定模拟样本，在线接入另需凭据和模型。",
           "python3 -B projects/reasoning-tools/reasoning.py split --trace", ""),
    "p6": ("长任务与审批", "标准库与 SQLite；每次 CLI 命令启动新进程，复用说明中的临时数据库。",
           'python3 -B projects/long-running/loop.py --db "$p6_db" enqueue course-guide', ""),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"{path}: 重复 JSON 键 {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def content_blocks(lines):
    """课程限定格式：段落、有/无序列表、围栏代码，正文一律作为文本渲染。"""
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            end = i + 1
            while end < len(lines) and lines[end] != "```":
                end += 1
            require(end < len(lines), "未闭合的代码围栏")
            blocks.append(["code", "\n".join(lines[i + 1:end])])
            i = end + 1
            continue
        for kind, prefix in (("ul", r"- "), ("ol", r"\d+\. ")):
            if re.match(prefix, line):
                items = []
                while i < len(lines) and (match := re.match(prefix, lines[i])):
                    items.append(lines[i][match.end():])
                    i += 1
                blocks.append([kind, items])
                break
        else:
            end = i + 1
            while end < len(lines) and lines[end].strip() and not re.match(r"```|- |\d+\. ", lines[end]):
                end += 1
            blocks.append(["p", " ".join(s.strip() for s in lines[i:end])])
            i = end
    return blocks


def lesson_body(id_):
    path = COURSE / "lessons" / f"{id_}.md"
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    require(lines and lines[0].startswith("# "), f"{path}: 缺少标题")
    sections = []
    in_code = False
    for i, line in enumerate(lines[1:], start=1):
        if line.startswith("```"):
            in_code = not in_code
        if in_code or not line.startswith("## "):
            continue
        match = SECTION.fullmatch(line)
        require(match is not None, f"{path}:{i+1}: 小节需有稳定 {{#id}}")
        title, anchor = match.groups()
        require(anchor not in {s[2] for s in sections} | {"lab", "quiz", "links"} and not anchor.startswith("q-"),
                f"{path}: 重复或保留小节 ID {anchor}")
        sections.append((i, title, anchor))
    require(len(sections) >= 3 and sections[0][2] == "objectives", f"{path}: 先讲学习目标，再讲方法和验证")
    lead = content_blocks(lines[1:sections[0][0]])
    require(len(lead) == 1 and lead[0][0] == "p", f"{path}: 缺少单段导语")
    result = []
    for (i, title, anchor), (j, *_) in zip(sections, sections[1:] + [(len(lines),)]):
        blocks = content_blocks(lines[i+1:j])
        require(bool(blocks), f"{path}: 空小节 {anchor}")
        result.append({"id": anchor, "title": title, "blocks": blocks})
    return {"title": lines[0][2:], "lead": lead[0][1], "sections": result}


def resource_path(path):
    p = PurePosixPath(path)
    require(str(p) == path and not p.is_absolute() and ".." not in p.parts and p.suffix == ".md",
            f"延伸资料只能指向仓库内 Markdown: {path}")
    require(path in {'course/MAPPING.md', 'course/READINGS.md'} or (ROOT / p).is_file(), f"资料不存在: {path}")
    return path


def resource_title(path):
    return next((ln[2:].strip() for ln in (ROOT / path).read_text(encoding="utf-8").splitlines()
                 if ln.startswith("# ")), PurePosixPath(path).stem)


def mapped_files(meta, category, directory, actual_units):
    entries = meta[category]
    files = {p.name for p in (ROOT / directory).glob("*.md") if p.name != "README.md"}
    require(set(entries) == files, f"{category}: 未映射 {files - entries.keys()}；已移除 {entries.keys() - files}")
    links = []
    for name, info in entries.items():
        path = resource_path(f"{directory}/{name}")
        covers = info["covers"]
        require(bool(covers) and set(covers) <= actual_units, f"{name}: 非法单元 {covers}")
        links.append({"title": resource_title(path), "path": path, "units": covers, "kind": category})
    return links


def project_data(phases, include):
    """只将这些固定的教学 fixtures 和展示用字段带进 HTML。"""
    case_files = {"p1": ("rules", "rules.json"), "p3": ("briefs", "briefs.json"),
                  "p4": ("replays", "replays.json"), "p5": ("reasoning", "cases.json"),
                  "p6": ("jobs", "jobs.json")}
    data = {}
    for id_, (key, filename) in case_files.items():
        if id_ in include or id_ == "p1":
            data[key] = read_json(ROOT / "projects" / phases[id_]["project"] / filename)
    if "p2" in include:
        project = ROOT / "projects" / phases["p2"]["project"]
        spec = importlib.util.spec_from_file_location("course_rag", project / "rag.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
            chunks = module.load_chunks()
            cases = read_json(project / "cases.json")
            data["retrieval"] = {
                "methods": list(module.METHODS),
                "aliases": module.ALIASES,
                "cases": [{"question": case["question"], "rankings": {
                    method: [hit.source_id for hit in module.retrieve(case["question"], chunks, method)]
                    for method in module.METHODS}} for case in cases],
                "chunks": {c.source_id: {"file": c.file, "text": c.text} for c in chunks},
                "metrics": [module.evaluate(chunks, cases, method) for method in module.METHODS],
            }
        finally:
            del sys.modules[spec.name]
    return data


def compile_course(content_only=False):
    catalog = read_json(COURSE / "catalog.json")
    career = read_json(COURSE / "career.json")
    sources = read_json(COURSE / "sources.json")
    source_ids = {s['id'] for s in sources}
    require(len(source_ids) == len(sources) and all(SLUG.fullmatch(i) for i in source_ids), '重复或非法资料编号')
    for s in sources:
        require(all(s.get(k) for k in ('title', 'by', 'version', 'scope', 'method', 'limit', 'use', 'links'))
                and all(url.startswith('https://') for _, url in s['links']), f"资料卡不完整：{s['id']}")
    meta = read_json(ROOT / "roadmap" / "_meta.json")
    units = meta["units"]
    require({v["file"] for v in units.values()} == {p.relative_to(ROOT).as_posix() for p in
            (ROOT / "notes/concept-notes").glob("U*.md")}, "概念笔记与 _meta.json 不一致")
    guides = mapped_files(meta, "tools", "tools", set(units))
    interviews = mapped_files(meta, "interview_qa", "notes/interview-qa", set(units))
    require([p['id'] for p in catalog['phases']] == list(LABS), '原课程阶段必须对应 P1–P6')
    phases = catalog['phases'] + career['phases']
    require(len({p['id'] for p in phases}) == len(phases), '阶段编号重复')
    seen_lessons, seen_units, lessons = set(), set(), []
    compiled_phases = []
    for phase in phases:
        phase_id = phase['id']
        legacy = phase_id in LABS
        unit_prefix = {'i1': 'I', 'f1': 'F'}.get(phase_id, 'M')
        details = None
        if legacy:
            project = f'projects/{phase["project"]}'
            name, note, run, dependency = LABS[phase_id]
            runner = f"uv run --no-project --python 3.12 --with '{dependency}' -- " if dependency else ""
            python = 'python' if dependency else 'python3'
            details = {'title': name, 'note': note, 'path': resource_path(f'{project}/README.md'),
                       'run': runner + run, 'test': f'{runner}{python} -B -m unittest discover -s {project} -v'}
        questions = read_json(COURSE / "lessons" / f"{phase_id}.questions.json")
        require(set(questions) == {s["id"] for s in phase["lessons"]}, f"{phase_id}: 题库与课节不匹配")
        require(not legacy or phase['lab'] in questions, f'{phase_id}: 缺少实验课')
        compiled_phases.append({**phase, "lessons": [s["id"] for s in phase["lessons"]], "project": details})
        for lesson in phase["lessons"]:
            id_, concepts = lesson["id"], lesson["units"]
            require(SLUG.fullmatch(id_) and "--" not in id_ and id_ not in seen_lessons | {"home", "review", "resources"},
                    f"无效/重复课程 ID: {id_}")
            require(set(lesson["requires"]) <= seen_lessons, f"{id_}: 先修课必须在前面")
            valid = set(concepts) <= units.keys() if legacy else bool(concepts) and all(re.fullmatch(fr'{unit_prefix}\d{{2}}', u) for u in concepts)
            require(valid and len(set(concepts)) == len(concepts) and not seen_units.intersection(concepts), f'{id_}: 单元未知或重复')
            require(legacy or (lesson.get('sources') and set(lesson['sources']) <= source_ids), f'{id_}: 需关联原文')
            seen_units.update(concepts)
            seen_lessons.add(id_)
            body = lesson_body(id_)
            expected = concepts or ["C-A", "C-B"]
            require([q["unit"] for q in questions[id_]] == expected, f"{id_}: 题库没有逐单元覆盖")
            sections = {section['id']: section['blocks'] for section in body['sections']}
            if phase_id == 'i1':
                require(len({q['section'] for q in questions[id_]}) == len(questions[id_]), f'{id_}: 每张题卡需有独立小节')
            for q in questions[id_]:
                require(q["section"] in sections and bool(q["prompt"].strip()), f"{id_}: 题目缺题干/正文锚点")
                if phase_id == 'i1':
                    blocks = sections[q['section']]
                    require(len(blocks) > 1 and blocks[0][0] == 'p' and blocks[0][1].startswith('先答：')
                            and q.get('readback'), f'{id_}: 题卡需分开问题与答案，并关联深读小节')
                require(0 <= q["answer"] < len(q["options"]) and len(q["options"]) >= 3, f"{id_}: 答案键无效")
                require(all(len(o) == 2 and all(s.strip() for s in o) for o in q["options"]),
                        f"{id_}: 所有选项均需有解析")
                require(len({o[0] for o in q["options"]}) == len(q["options"]), f"{id_}: 重复选项")
                q["id"] = q["unit"].lower()
            links = [{"title": f'{u} · {units[u]["name"]}', "path": resource_path(units[u]["file"]),
                      "kind": "concept"} for u in concepts if u in units]
            links.extend(r for r in guides + interviews if set(concepts).intersection(r["units"]))
            links.extend({'title': title, 'path': resource_path(path), 'kind': 'reading'}
                         for title, path in lesson.get('readings', []))
            lessons.append({**lesson, **body, 'phase': phase_id, 'lab': id_ == phase.get('lab'),
                            'related': lesson.get('related', career['legacyConnections'].get(id_, [])),
                            'questions': questions[id_], 'links': links})
    require(units.keys() <= seen_units, f'未覆盖原单元: {units.keys() - seen_units}')
    require(all(set(l['related']) <= seen_lessons for l in lessons), '有未编入课程的关联课节')
    anchors = {l['id']: {s['id'] for s in l['sections']} for l in lessons}
    for lesson in lessons:
        for q in lesson['questions']:
            for id_, section, title in q.get('readback', []):
                require(title.strip() and section in anchors.get(id_, ()), f"{q['unit']}: 未编入的回读小节 {id_}--{section}")
    require(set().union(*(l.get('sources', []) for l in lessons)) == source_ids, '有未关联的来源卡')
    require({p.stem for p in (COURSE / "lessons").glob("*.md")} == seen_lessons, "存在未编入课程的课节")
    for group in catalog["resources"]:
        for _, path in group["links"]:
            resource_path(path)
    if content_only:
        # 教材更新时复用上一版教学数据；不导入、执行项目，也不重算项目指标。
        previous = (COURSE / 'index.html').read_text(encoding='utf-8')
        match = re.search(r'<script type="application/json" id="course-data">(.*?)</script>', previous, re.S)
        require(match is not None, '纯内容构建需要之前生成的 course/index.html')
        fixtures = json.loads(match[1])['fixtures']
    else:
        fixtures = project_data({p['id']: p for p in phases}, set(LABS))
    return {'phases': compiled_phases, 'lessons': lessons, 'fixtures': fixtures, 'sources': sources,
            'guides': guides, 'interviews': interviews, 'resources': catalog['resources'],
            'standalone': False, 'partial': False}


def html_page(data):
    def source(name):
        return (COURSE / "src" / name).read_text(encoding="utf-8").rstrip()

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    js = "\n\n".join(source(name) for name in ("dom.js", "lab-models.js", "labs.js", "career.js", "app.js"))
    require("</script" not in js.casefold(), "脚本内容不可含结束标签")
    return source("template.html").replace("@@STYLES@@", source("styles.css")).replace(
        "@@DATA@@", payload).replace("@@SCRIPTS@@", js) + "\n"


def mapping(data):
    by_id = {l["id"]: l for l in data["lessons"]}
    lines = ['# 课程覆盖映射', '', '由 `course/build.py` 从原 P1–P6 目录及新增 `career.json` 生成。',
             '', f'{len(data["phases"])} 阶段 / {len(by_id)} 节 / 43 个原 U 单元 / '
             f'{sum(len(l["units"]) for l in by_id.values() if l["phase"] not in LABS)} 个新学习检查点 / '
             f'{sum(len(l["questions"]) for l in by_id.values())} 题。',
             '', '[Agent / LLM 必会与面试自查](index.html#home--interview) · [按薄弱项补基本功](index.html#home--foundations) · [Agent Harness 专精](index.html#harness-runner) · [模型新手起点](index.html#tensor-grad) · [原始资料卡](READINGS.md) · [深度审阅与岗位路线](GAPS.md)', '']
    for phase in data['phases']:
        id_, project = phase['id'], phase['project']
        extras = (f' [Python 实操与自测](../{project["path"]}) · [浏览器实验](index.html#{phase["lab"]}--lab)'
                  if project else ' 读正文与上游导读，无需运行或安装。')
        lines += [f'## {id_.upper()} · {phase["title"]}', '', phase['outcome'] + extras, '',
                  '| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |', '| --- | --- | --- |']
        for slug in phase["lessons"]:
            lesson = by_id[slug]
            concepts = "、".join(f'[{ref["title"].split(" · ", 1)[0]}](../{ref["path"]})'
                                for ref in lesson['links'] if ref['kind'] == 'concept')
            concepts = concepts or '、'.join(f'[{s}](index.html#source-{s})' for s in lesson.get('sources', [])) or '跨阶段综合'
            prereqs = "、".join(f'[{by_id[req]["title"]}](index.html#{req})' for req in lesson["requires"]) or "无"
            lines.append(f'| [{lesson["title"]}](index.html#{slug}) | {concepts} | {prereqs} |')
        lines.append("")
    lines += ["## 资源定位", "", "原笔记与工具速查是延伸资料，浏览器不运行其中代码。面试题与工具的单元映射由 `roadmap/_meta.json` 提供。", ""]
    return "\n".join(lines)


def readings(data):
    lines = ['# 一方资料与源码阅读卡', '', '由 `sources.json` 生成；上轮查阅 2026-12-02，通用基本功原文查阅 2026-12-03。只列具体读到的范围；方法与限制是课程的中文解读，不是译本、实验记录或招聘统计。',
             '', '推荐：[Agent Harness 专精第一课](index.html#harness-runner) · [Claude Code](index.html#harness-claude-code) / [Pi](index.html#harness-pi) 对读。其他路线：[检索应用](index.html#track-app) · [算法/微调](index.html#track-model) · [推理](index.html#track-serving)。', '']
    for s in data['sources']:
        lessons = [l for l in data['lessons'] if s['id'] in l.get('sources', [])]
        lines.extend([f'## {s["title"]}', '', f'{s["kind"]} · {s["by"]} · {s["version"]}', '',
                      f'**核对范围**：{s["scope"]}', '', f'**读法与方法**：{s["method"]}', '',
                      f'**成立条件/局限**：{s["limit"]}', '', f'**自拟追问**：{s["use"]}', '',
                      '原文：' + ' · '.join(f'[{name}]({url})' for name, url in s['links']), '',
                      '相关课：' + ' · '.join(f'[{l["title"]}](index.html#{l["id"]})' for l in lessons), ''])
    return '\n'.join(lines)


def output(path, text, check=False):
    result = text.encode("utf-8")
    if check:
        require(path.is_file() and path.read_bytes() == result, f"{path}: 请从源文件重新构建")
    else:
        path.write_bytes(result)
    print(f'{"已核对" if check else "已生成"} {path} ({len(result):,} B)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="比较源码与已有产物，不写文件")
    parser.add_argument("--preview", type=Path, help="另生成内联的 Orca 单文件离线版")
    parser.add_argument('--content-only', action='store_true', help='复用已生成页面中的六项旧实验数据，不执行项目代码')
    args = parser.parse_args()
    try:
        data = compile_course(content_only=args.content_only)
        output(COURSE / 'index.html', html_page(data), args.check)
        output(COURSE / 'MAPPING.md', mapping(data), args.check)
        output(COURSE / 'READINGS.md', readings(data), args.check)
        if args.preview:
            require(args.preview.resolve() != (COURSE / "index.html").resolve() and args.preview.suffix == ".html",
                    "离线版需要单独的 .html 文件名")
            page = html_page({**data, "standalone": True})
            require(len(page.encode('utf-8')) < 512_000, '完整带走版超过内嵌限额；正式文件保留全部内容，不静默裁成旧 P1')
            output(args.preview, page, args.check)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"构建失败：{exc}\n")


if __name__ == "__main__":
    main()
