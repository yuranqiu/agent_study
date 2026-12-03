# P2 · RAG 知识库助手

> 把 P1 的借阅规则和一份流通手册放入同一个索引。用同一组问题比较检索方式，检查回答能否回到原文。

[项目索引](../README.md) · [U4 · RAG 基础](../../notes/concept-notes/U4-RAG基础.md) · [U15 · RAG 进阶](../../notes/concept-notes/U15-RAG进阶.md)

## 本地参考实现

在仓库根目录运行，使用 Python 3.10 或更新版本。输入为 [P1 的 JSON 规则](../react-agent/rules.json)、[Markdown 流通手册](handbook.md) 和 [验收问题](cases.json)，均为教学数据。

```bash
python3 -B projects/rag-assistant/rag.py --trace
python3 -B projects/rag-assistant/rag.py --trace --method bm25 '归还点'
python3 -B projects/rag-assistant/rag.py --trace --method hybrid '归还点'
python3 -B projects/rag-assistant/rag.py --trace '电子书怎么下载？'
python3 -B projects/rag-assistant/rag.py --eval
python3 -B -m unittest discover -s projects/rag-assistant -v
```

| 输入 | 预期结果 |
| --- | --- |
| 默认问题「课程教材的初始借期是几天？」 | 证据含「初始借期 14 天」，引用 `[course-books]` |
| 「归还点」，BM25 | 候选为空，助手说明资料不足 |
| 「归还点」，混合检索 | 找到 `handbook.md`，回答含「一楼流通台」并引用 `[return-desk]` |
| 「电子书怎么下载？」 | 候选为空，返回「库中没有匹配的资料，暂时无法回答。」 |
| `--eval` | BM25 的 `hit_at_1` 为 `1/2`，向量和混合检索为 `2/2`，三种模式的 `declined` 均为 `1/1` |

[rag.py](rag.py) 把每条 JSON 规则和每个 Markdown 二级标题下的文字各切成一个块，原始 ID 随块进入索引。BM25 使用中文字符二元组和拉丁词项。向量分支先将「归还点」等别名映射为手册用词，再对词频向量计算余弦相似度。混合分支用 RRF 合并两个排名。本地回答器提取首位片段并标注 ID，`--trace` 显示候选的顺序和来源文件。

`hit_at_1` 检查可回答问题的首位 ID，`evidence_matches` 进一步核对指定原文，`declined` 单独统计无答案问题。用例规模为两条可回答和一条无答案。 [测试](test_rag.py) · [U12 · Agent 评估](../../notes/concept-notes/U12-Agent评估标准.md)

## 独立练习

1. 在 `cases.json` 新增「还件处」，预期 ID 为 `return-desk`，证据含「一楼流通台」。先运行 `--eval`，记录混合检索的 `hit_at_1` 为 `2/3`。
2. 在 `ALIASES` 里加入「还件处」到「还书」的映射。重跑并确认混合检索的 `hit_at_1` 和 `evidence_matches` 都为 `3/3`，BM25 的 `hit_at_1` 仍为 `1/3`。同步修改评估回归用例的分母，并保留电子书的拒答用例。
3. 试着把自助还书和人工交书拆成两个块。给「自助还书机」和「设备停用时在哪交书」各加一条用例，检查引用是否指向各自的块。

## 完整项目扩展

用 U4 的 PDF 示例加入文本型 PDF，或接入获准读取的 Notion 页面。然后比较切分策略，用本地 Embedding 模型或需要 API Key 的 OpenAI Embeddings 替换词频向量，接入向量库和 Reranker。保留同一批问题与引用，再接生成模型、流式输出和 Web UI。按 U15 扩充评估集，实测 RAGAS 的四项指标。线上 Embedding、生成和评估分别需要相应的模型或服务。 [U4 · PDF 检索示例](../../notes/concept-notes/U4-RAG基础.md) · [U15 · RAGAS](../../notes/concept-notes/U15-RAG进阶.md) · [LlamaIndex 速查](../../tools/llamaindex-guide.md)
