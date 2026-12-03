# 数据与 SQL：一行、一次调用和一项任务怎么数？

阅览室记录预约任务和它们的请求事件。同一项任务可调用多次，一次调用也会留下多行。先预测联接后的行，再读聚合，不需要装数据库。

## 先修与深度：让指标跟记录粒度对应 {#objectives}

- 先修：会读表格、知道 ID 可以把两张表关联。下面按 PostgreSQL 的查询和 NULL 语义手推。
- 必会：列出 JOIN 结果的粒度，解释 `COUNT(*)`、`COUNT(列)`、按键去重和 `GROUP BY`，区分查询去重和写入约束。能复核两组数字并指出哪一步放大行数就够，可跳过索引优化、锁类型和分布式事务。

## 典型题：没有事件的任务为何被数成一行？ {#grain}

同一批数据：`tasks(id, room)` 每行一项任务；`events(id, task_id, call_id, kind)` 每行一个事件。这里事件 ID 与调用 ID 都非空，调用 ID 全局唯一地标识一次调用，但同一次调用的多条事件共享它。假定表里已记录了这批所有调用。

```text
tasks(id, room)             events(id, task_id, call_id, kind)
T1 红厅                     e1 T1 c1 sent     e2 T1 c1 reply
T2 红厅                     e3 T1 c2 sent     e4 T1 c2 timeout
T3 蓝厅                     e5 T2 c3 sent     e6 T2 c3 reply
```

```sql
SELECT t.room, COUNT(*) AS joined_rows, COUNT(e.id) AS event_rows,
       COUNT(DISTINCT e.call_id) AS calls, COUNT(DISTINCT t.id) AS tasks
FROM tasks AS t
LEFT JOIN events AS e ON t.id = e.task_id
GROUP BY t.room;
```

**先联接，后分组。** 红厅 T1 对四行，T2 对两行；蓝厅 T3 对不上，LEFT JOIN 仍给 T3 一行，右侧全为 NULL（INNER JOIN 才直接丢掉它）。`COUNT(*)` 数输入行，`COUNT(e.id)` 跳过 NULL，`COUNT(DISTINCT ...)` 数非 NULL 的不同值。按房间汇总后，红厅是 `6 行 / 6 事件 / 3 调用 / 2 任务`；蓝厅是 `1 行 / 0 事件 / 0 调用 / 1 任务`。没有 `ORDER BY` 不承诺显示顺序。

**反例。** 要「保留所有预约任务、只数 reply」，把 `e.kind = 'reply'` 放在 `LEFT JOIN ... ON` 中。放到 `WHERE` 会在联接后筛行，`NULL = 'reply'` 不为真，T3 整组会消失。若 T1 还有两条标签，直接再联接标签表会把它的四条事件变成八条；按房间 `GROUP BY` 不会自动消重。可先按任务聚合事件后再联，或按明确定义的事件/调用键分别计数；`DISTINCT` 不是每种金额汇总的补丁。

## 重复与事务：约束针对哪一份状态？ {#boundary}

同一预约请求 K 可能因为回执丢失被再投递。查询里的 `DISTINCT` 只改变这里看到的结果，不能阻止同时写两次。若要「每个有效 K 只登记一次本库操作」，给正确作用域内的业务键 `NOT NULL` 和 `UNIQUE`，并在同一个数据库事务内写入登记与本地状态/事件。事务让这些库内更改一起提交或不提交；唯一约束阻止重复键，不负责选择业务键、验证入参或制造回执。重复 K 还要核对入参是否同一意图；PostgreSQL 的普通唯一约束默认不把多个 NULL 当同一值。

**换条件。** 若写事务时另向外部预约服务发请求，外部可能已提交而本地回滚。要靠服务端受正确业务键保护的写入、查询回执或转人工核对，不能把 `COMMIT`、唯一索引或查询去重称作跨系统恰好一次。P6 用 SQLite 维护任务及事件的本地推进；Harness 的重入记录另解释为什么外部效果必须自己对账。
