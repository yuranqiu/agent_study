# 读 BEIR：同样召回，为什么排序不同

BEIR 值得读的不只是论文排行榜。它把查询、人工相关性与检索分数分开，让两种检索器能交给同一个评测器。适合应用、检索和模型评测方向；先会读嵌套字典即可。

## 起点：三张表、一条真实输入 {#objectives}

先看官方 `evaluate_custom_dataset.py` 中 `q1`：「Who developed the mass-energy equivalence formula?」；它的 `qrels` 是 `q1 → {doc1: 1}`，这里 doc1 是相关文档。不要把它误当成检索器输出了 1.0 置信度。corpus 存文档，queries 存问题，qrels 是评判资料；自定义示例使用密集检索。另一个 `evaluate_bm25.py` 使用 SciFact 和 Elasticsearch，不是同一份两题样例，不要混写成一场实验。

## 从 retrieve 走到 evaluate {#trace}

1. 文件版 `GenericDataLoader.load(split="test")` 读 `corpus.jsonl`、`queries.jsonl` 与 `qrels/test.tsv`；本版本会根据该 split 的 qrels 筛选 queries。没有标注的题可能根本不在评测分母里。
2. BM25 示例调用 `retriever.retrieve(corpus, queries)`。每个 query id 对应一组 doc id 与检索分数；排序分数只在该方法和查询的约定下解读。qrels 不应用于给测试查询排出候选。
3. `EvaluateRetrieval.evaluate(qrels, results, k_values)` 用 pytrec_eval 对照排名与标注，汇总 nDCG、MAP、Recall、Precision。固定版本默认删除同 ID 的 query–doc 对；读者比较自定义数据时要说明 ID、截断 k、相关阈值与纳入的查询数。上游示例有建索引操作，阅读不需要执行。

## 两道纸笔题：排名与覆盖 {#metrics}

假设 q1 只有一篇相关文档。方案甲把它排第 5，乙排第 1。两者 Recall@5=1/1=1；二元标注下，nDCG@5 的理想 DCG 为 1，甲为 1/log₂(6)≈0.387，乙为 1。命中集合相同，用户先读到的证据不同。这是自拟排名，不是 BEIR 运行结果。

再假设两道可答题，相关集合分别是 {a,b} 和 {d}，top-2 分别只命中 a 与 d。Hit@2=有至少一个命中的题数/可答题数=2/2；macro Recall@2=(1/2+1/1)/2=0.75；若把命中数汇总后再除以全部相关文档数则是 2/3，那叫微平均。无答案题相关集合为空，不能硬塞进这个除法；若有明确的无答案标注，另报正确拒答数/无答案题数、可答却拒答数/可答题数、带引用但证据不足的答复数。

## 如何解释一个「更高的分数」 {#interview}

论文在异质公开数据域上研究零样本迁移，并采用 nDCG@10；BM25 是应保留的强词项对照，不代表每个新域都赢。标注可能不全，一个没被判相关的文档不一定没用。固定划分、问题集、k 与指标后，再讨论召回和重排的各自贡献。自拟追问：排名改善能证明客服答案更可信吗？不能，还缺最终上下文、答案逐条引用、拒答/误答与必要人工判读。不要把阅读他人的评测框架写成自己的业务涨幅。
