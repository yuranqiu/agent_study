"""只在回环地址提供课程和教学说明，不列目录或暴露整个工作树。"""
from argparse import ArgumentParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def allowed_paths():
    course = "/course/index.html"
    paths = {p: ROOT / course[1:] for p in ("/", "/course", "/course/", course)}
    exact = ["README.md", "paper-notes-index.md", "course/MAPPING.md", "course/READINGS.md", "course/PROJECTS.md", "course/GAPS.md", "course/lessons/capstone.md",
             "roadmap/phase-1-fundamentals.md", "projects/README.md"]
    patterns = ["notes/concept-notes/*.md", "notes/interview-qa/*.md", "notes/paper-notes/*.md", "tools/*.md",
                "projects/*/README.md"]
    files = [ROOT / name for name in exact] + [p for match in patterns for p in ROOT.glob(match)]
    paths.update({"/" + p.relative_to(ROOT).as_posix(): p for p in files
                  if p.is_file() and p.resolve().is_relative_to(ROOT)})
    return paths


class CourseHandler(BaseHTTPRequestHandler):
    def send_page(self, include_body):
        try:
            name = unquote(urlsplit(self.path).path)
            path = self.server.paths[name]
            if not path.resolve().is_relative_to(ROOT):
                raise KeyError(name)
            content = path.read_bytes()
        except (KeyError, OSError, ValueError):
            self.send_error(404, "Only the course and its teaching references are served")
            return
        type_ = "text/html" if path.suffix == ".html" else "text/plain"
        self.send_response(200)
        self.send_header("Content-Type", f"{type_}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if include_body:
            self.wfile.write(content)

    def do_GET(self):
        self.send_page(True)

    def do_HEAD(self):
        self.send_page(False)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765, help="回环监听端口（默认 8765）")
    args = parser.parse_args()
    if not (ROOT / "course/index.html").is_file():
        parser.exit(1, "未找到课程首页，请先运行 python3 -B course/build.py\n")
    try:
        with ThreadingHTTPServer(("127.0.0.1", args.port), CourseHandler) as server:
            server.paths = allowed_paths()
            print(f"Agent 工程自学课：http://127.0.0.1:{server.server_port}/course/ （Ctrl+C 停止）", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        parser.exit(1, f"无法启动课程：{exc}；可以使用 --port 换端口。\n")


if __name__ == "__main__":
    main()
