# 读 PEFT：冻结的层仍参与前向

微调方向在能读懂线性层之后再看 Hugging Face PEFT。第一遍只看 v0.14.0 的 Quicktour、LoraConfig 和一条 Linear.forward 分支；不是安装指南，也不需要账户。

## 先分清 Quicktour 的两个例子 {#objectives}

上游训练段把 `bigscience/mt0-large` 和 `LoraConfig` 交给 `get_peft_model`，任务是 SEQ_2_SEQ_LM，`r=8, lora_alpha=32, lora_dropout=0.1`。推理段换用了 OPT 的因果语言模型适配器，真实输入是以「Preheat the oven to 350 degrees …」开头的一段食谱文字。不是对同一个模型训练完接着复现这段生成；不要把训练段的配置或百分比直接移给推理段。

## 追一枚输入 token 到适配后的线性层 {#forward}

推理例中 tokenizer 将文字变成 input_ids，模型把它们变成隐藏表示。沿任一被选中且未合并的标准线性层看：`base_layer(x)` 仍先计算，随后对当前适配器加上 `B(A(dropout(x))) × scaling`，返还与原结果兼容的形状和 dtype。标准 LoRA 的 scaling 是 α/r；这里若使用上面训练配置则为 4。默认初始化 A 非零、B 为零，因此一开始增量为零，而非底座权重为零。输入是 [B,T,d_in]，降到 r 再升到 d_out；推理 `eval()` 时 dropout 不再随机丢值。

## 用一张小矩阵看合并条件 {#merge}

课程手算：W 为 2×2 单位阵，r=1，A=[1,0]，B=[0,2]ᵀ，固定缩放 s=1。对输入列向量 [3,4]ᵀ，基座输出 [3,4]，增量 [0,6]，总和 [3,10]。纸上写出 W+BA 再乘同一个 x 也得 [3,10]。读 `get_delta_weight` 和 `Linear.forward` 的 merged 分支：普通浮点线性推理可先合并；已合并还加一遍就重复计算。量化表示、训练时 dropout、不同适配器或变体不能不加区分地套这道等式作部署承诺。

## 哪些主张值得带到面试 {#interview}

`target_modules` 决定替换哪些模块，`bias`、额外可训练模块与变体会改变计数。`print_trainable_parameters` 说的是权重元素而非峰值显存；适配器文件一般不包含底座。自拟追问：冻结 W 还需不需要它算前向和向更早层传播信号？要；不对 W 求更新不等于跳过这段计算。要比较全量和 LoRA，应要求同模型、相同输入长度和批量、精度、设备、留出集；本课不提供这类实测。延伸只在需要低比特底座时读 QLoRA §3。
