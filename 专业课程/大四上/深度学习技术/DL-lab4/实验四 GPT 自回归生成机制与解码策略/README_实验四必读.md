# 实验四 GPT 自回归生成机制与解码策略

本实验以离线 DistilGPT2 观察 Token、Token ID、前向计算、logits、下一 Token 概率、因果注意力、loss/perplexity 与五种解码方案。按 Task 1、2、3 顺序完成。

## 目录

- `code/`：三个 Notebook 与仅含工程辅助函数的 `common/utils.py`。
- `models/distilgpt2/`：预先下载的离线模型。
- `outputs/`：运行时自动产生 CSV、JSON；初始只有说明文件。
- 根目录两份 Word：实验说明和详细实验步骤。

## 环境与启动

在本实验包根目录打开 PowerShell。建议安装 Conda 后执行：

```powershell
conda create -n gpt_exp4 python=3.10 -y
conda activate gpt_exp4
python -m pip install -r requirements.txt
python -m ipykernel install --user --name gpt_exp4 --display-name "Python gpt_exp4"
jupyter notebook
```

若 PowerShell 中 `conda activate` 未生效，先运行 `conda init powershell` 并重新打开终端。浏览器中进入 `code/`，依次打开三个 Notebook，选择 `Python gpt_exp4` kernel，填写 TODO，然后选择 Restart & Run All。必须从实验包根目录启动 Jupyter；模型加载设置 `local_files_only=True`，实验不需要联网下载模型。设备使用 CPU，因此首次运行 Task 3 可能较慢。

## 八个核心 TODO

Task 1：TODO 1 取得末位置 logits；TODO 2 softmax 与 Top-5；TODO 3 拼接新 Token ID。

Task 2：TODO 4 比较前缀末位置 logits；TODO 5 根据 loss 计算 perplexity。

Task 3：TODO 6 Greedy 采样开关；TODO 7 低温值；TODO 8 Top-k 值。

TODO 单元格中的 `...` 是待填内容，填完后再运行该单元及后续单元。每个 TODO 上方有解释。运行结果在 `outputs/task1/`、`outputs/task2/`、`outputs/task3/`。

## 常见问题

- 找不到模型：检查从本包根目录启动，且 `models/distilgpt2/` 含配置、Tokenizer 和权重文件。
- 找不到模块：确认当前 Notebook kernel 对应安装依赖的 Python 3.10 环境。
- 中文路径：保持完整目录结构，不在 Notebook 中改为本机绝对路径。
- 生成提示：Notebook 显式传 `pad_token_id`，避免 GPT-2 无独立 padding token 时的提示。
- 前缀差异不是严格零：先确认 ID 一致、`model.eval()`、比较位置和浮点精度。

## 实验报告

记录环境、Prompt、种子、Token/ID、张量形状、Top-5、八步手工生成与 `generate` 的逐 Token 比较；Task 2 的前缀 ID、差异值、两段文本的 loss/perplexity；Task 3 五组完整参数、文本、耗时和稳定性/多样性/重复性分析。另用结构、上下文、训练目标、典型任务四项比较 BERT 与 GPT。原 Word 如与实际运行配置不同，以 Notebook 与结果文件为准，并在报告中注明。
