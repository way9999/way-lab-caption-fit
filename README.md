# caption-fit

给一条字幕断行，保留原文并减少行尾空白。

状态为可本地运行的实验。需要 Python 3.10 或更高版本，仅用标准库。示例使用合成数据。

```sh
python -B project.py example.json
python -B selfcheck.py
```

text 用单个 ASCII 空格分词，只接受可打印字符。width 是每行列数，max_lines 是最多行数，均为正整数。输出 lines 和 [行数, 各行剩余列数的平方和]，最后一行也计入。无可行断行时两种方案均为 null。

命令读取一份 UTF-8 JSON。baseline 和 candidate 返回两套方案。objective 按顺序最小化，第一项相同时再比较第二项。无效输入退出码为 2。

基线尽量填满当前行。精确算法用后缀动态规划枚举可用断点。Unicode 标记符计零列，东亚 W/F 字符两列，其余一列。此模型无法预测特定字体的像素宽度或组合表情的实际显示宽度。

自检逐项核对基线决策和候选方案，在小规模输入上穷举最优目标。相同目标允许不同方案。许可证见 LICENSE。
