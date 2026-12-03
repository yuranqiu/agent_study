# Python / TS 读码：调用、等待和取消不是同一件事

阅览室页面要读取开放时间。两个语言都写 `async`，但「我只调用了函数，还没 await」这一步已经不同。以下是用于手推的最小片段，不需要运行。

## 先修与深度：会追顺序、所有者和失败出口 {#objectives}

- 先修：看懂变量赋值、函数返回，能区分调用和定义。Python 的 `-> int` 和 TS 的 `: Promise<number>` 是类型提示；本题以 Python 3.12 的普通 asyncio 和标准 JS 运行语义为边界。
- 必会：手推两段顺序，指出在哪接到异常、谁负责取消和回收。不必学事件循环各阶段、线程池实现、TS 泛型或编译配置。遇到卡住的任务，能问出「谁启动、谁在等、谁会停」就够。

## 手推：两份九行片段的输出 {#order}

省略 import 和外层 `async` 驱动。把每段定义留在外面，将定义后的语句放入各自同一个 `async` 外层；假设没有其他输出。普通同步函数调用时就执行函数体，正常返回值或当场沿调用栈抛异常。现在先遮住答案，分别排出 A、B、C、D 和 7。

```python
async def read() -> int:
    print("B")
    await asyncio.sleep(0)
    print("D")
    return 7
print("A")
p = read()
print("C")
print(await p)
```

```typescript
async function read(): Promise<number> {
  console.log("B");
  await Promise.resolve();
  console.log("D");
  return 7;
}
console.log("A");
const p = read();
console.log("C"); console.log(await p);
```

**答案。** Python 是 `A C B D 7`：`p = read()` 只得到协程对象；本例到 `await p` 才进入协程体，`sleep(0)` 让出调度。也可把协程包装进 Task 来调度，不等同于直接调用。TS 是 `A B C D 7`：执行的是 JavaScript 的 async 语义，调用就跑到第一个 `await`，然后返回 Promise。就算等待的是已经完成的 Promise，后半段也要等当前同步代码先走完。TS 的返回类型不改变时序；其它 Python `await` 如果不需要等待也未必让出执行权。

**反例。** 两次 `await` 连写是先后等；`async` 也不会自动把长 CPU 循环移到另一个线程。把 Python 的 `p = read()` 改成 `create_task(read())`，再在 C 前加一个会真正让出的等待，B 就有机会先印；不能沿用「调用处必然没有任务」。

## 失败与取消：谁停止等，谁实际停 {#propagation}

1. **异常从哪里被看见？** Python 裸调用不执行协程体，所以只围住 `p = read()` 的 `try` 不会捕到体内失败，应围住 `await p`。JS async 函数体里没处理的 `throw` 会让 Promise 拒绝；同样在 `try` 中 `await p` 才可捕这个拒绝。取消和失败可以各走不同的业务分支，别都映射成正常空结果。
2. **聚合返回，不等于所有工作都停。** Python 的 `asyncio.gather` 在默认设置下会把首个普通异常传给等它的调用方，不会因此取消其它子任务；JS 的 `Promise.all` 有一项拒绝就让聚合拒绝，本身不向其它操作发取消信号。假设事件循环/宿主仍继续工作，另一路之后仍可能产出结果。若必须同生共止，需要能发取消、能等待清理的明确所有者；Python 的 `TaskGroup` 对子任务的普通异常有取消同组兄弟的专门语义。
3. **发取消，再确认。** Python `task.cancel()` 给协程一次在执行中收到 `CancelledError` 的机会；通常在 `finally` 清理，若捕到取消，应在清理后继续抛出。它直接派生自 `BaseException`，不能以为 `except Exception` 已处理。Web/TS 常把 `AbortSignal` 传给支持的 `fetch` 等 API，拥有者用 `AbortController.abort()` 停止这次操作的本地等待或读取；忽略 signal 的函数不会因为 Promise 不再被等待而自己停。

**换条件。** 假设读变成远端登记，取消后能说「不等了」，不能说「数据库回滚了」。要核对服务端记录。读 Runner 里的批调用或 TS 循环时也先分清「聚合返回」「单次回填」和「外部效果」。
