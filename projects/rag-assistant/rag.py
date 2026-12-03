"""用校图书馆资料练习分段、检索融合、引用和评估。"""

import argparse
from collections import Counter
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "react-agent" / "rules.json"
METHODS = ("bm25", "vector", "hybrid")
ALIASES = {"归还点": "还书", "参考教材": "课程教材"}


@dataclass(frozen=True)
class Chunk:
    source_id: str
    file: str
    text: str


def load_chunks(rules_file: Path = RULES, handbook_file: Path = HERE / "handbook.md") -> list[Chunk]:
    rules = json.loads(rules_file.read_text(encoding="utf-8"))
    chunks = []
    for source_id, rule in rules.items():
        aliases = "、".join(rule["keywords"])
        text = (
            f"{rule['title']}（{aliases}）初始借期 {rule['loan_days']} 天，"
            f"续借一次增加 {rule['renewal_days']} 天。"
        )
        chunks.append(Chunk(source_id, rules_file.name, text))
    handbook = handbook_file.read_text(encoding="utf-8")
    for section in re.split(r"^## ", handbook, flags=re.MULTILINE)[1:]:
        source_id, _, text = section.partition("\n")
        chunks.append(Chunk(source_id.strip(), handbook_file.name, text.strip()))
    return chunks


def terms(text: str) -> Counter[str]:
    tokens = []
    for segment in re.findall(r"[a-z0-9]+|[一-鿿]+", text.casefold()):
        if segment.isascii() or len(segment) == 1:
            tokens.append(segment)
        else:
            tokens.extend(segment[index:index + 2] for index in range(len(segment) - 1))
    return Counter(tokens)


def normalized_terms(text: str) -> Counter[str]:
    for alias, canonical in ALIASES.items():
        text = text.replace(alias, canonical)
    return terms(text)


def bm25(query: Counter[str], documents: list[Counter[str]]) -> list[float]:
    avg_length = sum(map(Counter.total, documents)) / len(documents)
    if not avg_length:
        return [0.0] * len(documents)
    k1, b = 1.2, 0.75
    idf = {}
    for term in query:
        frequency = sum(term in doc for doc in documents)
        idf[term] = math.log1p((len(documents) - frequency + 0.5) / (frequency + 0.5))
    scores = []
    for doc in documents:
        length_weight = k1 * (1 - b + b * doc.total() / avg_length)
        scores.append(sum(
            weight * (k1 + 1) * doc[term] / (doc[term] + length_weight)
            for term, weight in idf.items() if term in doc
        ))
    return scores


def cosine(query: Counter[str], doc: Counter[str]) -> float:
    if not query or not doc:
        return 0.0
    dot_product = sum(count * doc[term] for term, count in query.items())
    return dot_product / (math.hypot(*query.values()) * math.hypot(*doc.values()))


def rank(scores: list[float], chunks: list[Chunk]) -> list[int]:
    hits = [index for index, score in enumerate(scores) if score > 0]
    return sorted(hits, key=lambda index: (-scores[index], chunks[index].source_id))


def retrieve(question: str, chunks: list[Chunk], method: str) -> list[Chunk]:
    if not chunks:
        return []
    rankings = []
    if method in {"bm25", "hybrid"}:
        rankings.append(rank(bm25(terms(question), [terms(chunk.text) for chunk in chunks]), chunks))
    if method in {"vector", "hybrid"}:
        query = normalized_terms(question)
        rankings.append(rank([cosine(query, normalized_terms(chunk.text)) for chunk in chunks], chunks))
    if method == "hybrid":
        # Reciprocal Rank Fusion 只合并有检索信号的候选。
        scores = [0.0] * len(chunks)
        for ranking in rankings:
            for position, index in enumerate(ranking, start=1):
                scores[index] += 1 / (60 + position)
        return [chunks[index] for index in rank(scores, chunks)]
    return [chunks[index] for index in rankings[0]]


def answer(hits: list[Chunk]) -> str:
    if not hits:
        return "库中没有匹配的资料，暂时无法回答。"
    first = hits[0]
    return f"{first.text} [{first.source_id}]"


def evaluate(chunks: list[Chunk], cases: list[dict], method: str) -> dict:
    answerable = [case for case in cases if case["source_id"] is not None]
    unanswerable = [case for case in cases if case["source_id"] is None]
    hits_at_one = evidence_matches = declined = 0
    for case in answerable:
        hits = retrieve(case["question"], chunks, method)
        if hits and hits[0].source_id == case["source_id"]:
            hits_at_one += 1
            evidence_matches += case["evidence"] in answer(hits)
    for case in unanswerable:
        declined += not retrieve(case["question"], chunks, method)
    return {
        "method": method,
        "hit_at_1": f"{hits_at_one}/{len(answerable)}",
        "evidence_matches": f"{evidence_matches}/{len(answerable)}",
        "declined": f"{declined}/{len(unanswerable)}",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", default="课程教材的初始借期是几天？")
    parser.add_argument("--method", choices=METHODS, default="hybrid")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--eval", action="store_true", help="用 cases.json 比较三个检索器")
    args = parser.parse_args()
    chunks = load_chunks()
    if args.eval:
        cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
        for method in METHODS:
            print(json.dumps(evaluate(chunks, cases, method), ensure_ascii=False))
        return
    hits = retrieve(args.question, chunks, args.method)
    if args.trace:
        print(json.dumps({"method": args.method, "hits": [
            {"source_id": chunk.source_id, "file": chunk.file} for chunk in hits
        ]}, ensure_ascii=False), file=sys.stderr)
    print(answer(hits))


if __name__ == "__main__":
    main()
