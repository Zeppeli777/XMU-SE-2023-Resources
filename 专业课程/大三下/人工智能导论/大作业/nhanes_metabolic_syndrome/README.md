# NHANES 代谢综合征两阶段筛查项目

## 项目简介

本项目基于 **NHANES 2017-March 2020 Pre-pandemic** 公开数据，构建成年人代谢综合征识别的两阶段机器学习框架。

项目的核心思路包括：

1. 使用临床联合标准构造代谢综合征标签；
2. 设计“低成本初筛 + 关键临床指标精细判别”两阶段框架；
3. 通过四组逐步加信息对比实验分析不同变量层级带来的性能提升。

## 目录结构

```text
nhanes_metabolic_syndrome/
  data/
    raw/
    processed/
  output/
    figures/
    tables/
  src/
    analysis.py
    config.py
    data_loader.py
    label_builder.py
    models.py
    preprocess.py
    visualization.py
  main.py
  README.md
  requirements.txt
  NHANES数据下载清单.md
  课程论文最终稿_NHANES代谢综合征两阶段筛查.md
```

## 数据准备

将 NHANES 原始文件放到 `data/raw/` 目录下。当前主实验使用以下核心模块：

- `P_DEMO.XPT`
- `P_BMX.XPT`
- `P_BPXO.XPT`
- `P_TRIGLY.XPT`
- `P_HDL.XPT`
- `P_GLU.XPT`

可选模块：

- `P_SMQ.XPT`
- `P_ALQ.XPT`
- `P_PAQ.XPT`

## 运行方式

```bash
python main.py
```

运行后将自动完成：

1. NHANES 多模块数据读取与合并；
2. 代谢综合征标签构造；
3. 四组特征实验的批量训练与评估；
4. 两阶段比较表、逐步加信息比较表输出；
5. 性能图、混淆矩阵、特征重要性图与 SHAP 图输出；
6. 第一阶段最佳模型的亚组分析。

## 主要输出

表格位于 `output/tables/`：

- `stage_framework_comparison.csv`
- `progressive_information_comparison.csv`
- `all_experiment_model_metrics.csv`
- `subgroup_metrics.csv`

图像位于 `output/figures/`：

- `stage_framework_comparison.png`
- `progressive_information_comparison.png`
- `metrics_comparison.png`
- `confusion_matrices.png`
- `feature_importance_primary_screening.png`
- `shap_summary_primary_screening.png`