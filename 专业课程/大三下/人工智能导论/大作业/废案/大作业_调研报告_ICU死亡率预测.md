# 大作业调研报告：基于MIMIC-IV的ICU患者院内死亡率预测

## 一、选题与动机

### 1.1 选题

**基于MIMIC-IV数据库的ICU患者院内死亡率预测模型构建**

### 1.2 动机与价值（汇报时需要讲清的三点）

**临床价值**：ICU患者病情危重，早期识别高死亡风险患者对临床决策至关重要。准确的死亡率预测可以帮助医生合理分配医疗资源、制定个性化治疗方案、及时与家属沟通。

**技术价值**： mortality prediction 是医学AI领域的经典基准任务，涵盖数据预处理、特征工程、模型训练与评估的完整流程，非常适合作为入门级的课程大作业。

**社会价值**：降低ICU患者死亡率、减轻医疗系统负担，体现了人工智能辅助精准医疗的应用前景。

---

## 二、已有工作调研

### 论文1：Machine learning for prediction of in-ICU mortality in sepsis (MIMIC-IV)

- **方法**：从MIMIC-IV提取脓毒症患者数据，采用多变量插补处理缺失值，使用LASSO、弹性网络、随机森林进行特征筛选，训练6种机器学习模型
- **结论**：ML模型可有效预测ICU死亡率，特征筛选能显著提升模型性能
- **参考点**：特征工程思路（缺失值处理>30%丢弃，多变量插补）

### 论文2：Machine Learning for In-hospital Mortality Prediction in AHF Patients (MIMIC-IV)

- **方法**：提取5114名急性心衰患者，LASSO回归筛选变量，训练5种ML算法
- **结论**：XGBoost模型预测能力最优，AUC优于传统SOFA评分系统
- **参考点**：XGBoost在医学预测任务中的优势；LASSO特征筛选流程

### 论文3：Explainable AI for Mortality Prediction (MIMIC-III)

- **方法**：对比8种ML算法（SVM、KNN、DT、GB、RF、NB、LR、ET），使用SHAP解释特征重要性
- **结论**：Extra Trees和Gradient Boosting准确率最高（98%+），SHAP一致识别高血压、肿瘤、内分泌疾病为最主要预测因子
- **参考点**：多种算法对比实验设计；SHAP模型解释方法

### 论文4：Feature-Enhanced ML for Mortality Prediction (MIMIC-III)

- **方法**：LASSO特征选择 + Random Forest + Grid Search调参 + SHAP解释
- **结论**：构建了一个鲁棒且可解释的预测框架，RF有效处理高维临床数据
- **参考点**：完整的pipeline设计（预处理→特征工程→特征选择→模型训练→可解释分析）

### GitHub开源参考

| 项目 | 技术栈 | 性能 | 特点 |
|------|--------|------|------|
| early-icu-mortality-prediction | XGBoost Ensemble | AUC 0.8465 | 使用入ICU前6h数据，多种模型对比 |
| MIMIC_Extract | Python Pipeline | - | 自动化特征提取工具 |
| PyHealth | Python Library | - | 提供MIMIC mortality预测示例代码 |

---

## 三、MIMIC-IV数据申请与获取指南

### 3.1 申请流程（尽早启动，需1-2周）

**Step 1：注册PhysioNet账号**
- 访问 https://physionet.org/ 注册账号
- 邮箱激活

**Step 2：完成CITI伦理培训（约2小时）**
- 访问 https://about.citiprogram.org/ 注册
- 机构选择 **Massachusetts Institute of Technology Affiliates**
- 选择课程：Data or Specimens Only Research
- 考试可无限次，答错可记录正确答案后重考
- 下载Completion Certificate

**Step 3：提交MIMIC-IV申请**
- 在PhysioNet搜索MIMIC-IV，进入申请页面
- 上传CITI证书
- 填写推荐人信息（导师/教授，需点击确认邮件）
- 填写研究说明（课程作业，注明课程名称和编号）
- 等待推荐人确认 + 官方审核（约1-2周）

**Step 4：下载数据**
- 方式A（本地）：下载Hosp + ICU模块CSV文件（约60GB压缩包，解压后100GB+）
- 方式B（推荐，云端）：使用 Google BigQuery 直接SQL查询，无需下载

### 3.2 数据说明（简化版）

MIMIC-IV v2.2/v3.1 核心模块：

| 模块 | 核心表 | 内容 |
|------|--------|------|
| HOSP | patients, admissions | 人口学信息、入院/出院信息、死亡标志 |
| ICU | icustays, chartevents | ICU停留记录、床旁监护数据（生命体征） |
| HOSP | labevents | 实验室检验结果 |
| HOSP | diagnoses_icd | ICD诊断编码 |

**关键字段说明**：
- `subject_id`：患者唯一标识
- `hadm_id`：住院记录标识
- `stay_id`：ICU停留标识
- `hospital_expire_flag`：**死亡标签（1=院内死亡，0=存活）**
- `admittime/disctime`：入院/出院时间
- `deathtime`：死亡时间（NULL表示存活）

---

## 四、技术路线设计（简化版，2-3天可完成）

### 4.1 整体Pipeline

```
MIMIC-IV数据库
    |
    v
[数据提取] --- SQL查询/Pandas读取 --> 患者人口学 + 首24h生命体征 + 实验室指标
    |
    v
[数据预处理] --- 缺失值处理(>30%丢弃，其余中位数填充) --> 异常值剔除 --> 标准化
    |
    v
[特征工程] --- 连续特征：年龄、HR、BP、SpO2、体温、实验室指标均值
           --- 离散特征：性别（0/1编码）
    |
    v
[数据集划分] --- 训练集70% + 测试集30%（分层采样保持死亡/存活比例）
    |
    v
[模型训练] --- 模型1：Logistic Regression（基线模型）
           --- 模型2：Random Forest（集成学习）
           --- 模型3：XGBoost（梯度提升，通常最优）
    |
    v
[模型评估] --- AUC-ROC、Accuracy、Precision、Recall、F1-Score、混淆矩阵
    |
    v
[可解释分析] --- 特征重要性排序（SHAP值或模型自带importance）
    |
    v
[结果可视化] --- ROC曲线对比、混淆矩阵热力图、特征重要性柱状图
```

### 4.2 建议提取的特征列表（简化版，约10-15个特征）

| 类别 | 特征 | 说明 | 来源表 |
|------|------|------|--------|
| 人口学 | age | 年龄 | patients + admissions |
| 人口学 | gender | 性别（0=女，1=男） | patients |
| 生命体征 | heart_rate_mean | 心率均值（首24h） | chartevents |
| 生命体征 | sbp_mean | 收缩压均值 | chartevents |
| 生命体征 | dbp_mean | 舒张压均值 | chartevents |
| 生命体征 | spo2_mean | 血氧饱和度均值 | chartevents |
| 生命体征 | temp_mean | 体温均值 | chartevents |
| 生命体征 | resp_rate_mean | 呼吸频率均值 | chartevents |
| 实验室 | wbc_mean | 白细胞计数均值 | labevents |
| 实验室 | creatinine_mean | 肌酐均值 | labevents |
| 实验室 | bun_mean | 血尿素氮均值 | labevents |
| 实验室 | sodium_mean | 血钠均值 | labevents |
| 实验室 | potassium_mean | 血钾均值 | labevents |
| 实验室 | glucose_mean | 血糖均值 | labevents |
| 实验室 | bicarbonate_mean | 碳酸氢盐均值 | labevents |
| 标签 | hospital_expire_flag | 是否院内死亡（0/1） | admissions |

### 4.3 模型架构图（汇报用）

```
+------------------+     +------------------+     +------------------+
|   输入特征层      | --> |   特征处理层      | --> |   分类预测层      |
|  (15维临床特征)   |     |  缺失值填充       |     | Logistic Regression|
|                  |     |  异常值剔除       |     | Random Forest      |
|  年龄、性别       |     |  Z-Score标准化    |     | XGBoost           |
|  生命体征(6项)    |     |                  |     |                  |
|  实验室指标(8项)  |     |                  |     | 输出: 死亡概率(0~1)|
+------------------+     +------------------+     +------------------+
                                                        |
                                                        v
                                                +------------------+
                                                |   评估与解释层    |
                                                | AUC/Accuracy/F1  |
                                                | 特征重要性(SHAP) |
                                                +------------------+
```

---

## 五、代码框架建议

### 5.1 项目结构

```
project/
  data/                    # 数据文件夹（gitignore）
    mimiciv_hosp/          # HOSP模块CSV
    mimiciv_icu/           # ICU模块CSV
  src/
    extract_data.py        # 数据提取
    preprocess.py          # 数据预处理
    train_models.py        # 模型训练
    evaluate.py            # 模型评估
    visualize.py           # 结果可视化
  main.py                  # 主程序入口
  requirements.txt         # 依赖包
```

### 5.2 依赖包

```
pandas
numpy
scikit-learn
xgboost
matplotlib
seaborn
shap
```

### 5.3 核心代码流程

**Step 1：数据提取**（从CSV读取，筛选首次ICU入院患者，合并demographics + vitals + labs）

**Step 2：预处理**
- 缺失值：列缺失率>30%则丢弃该列，其余用中位数填充
- 异常值：根据临床合理范围剔除（如HR<25或>225，SBP<20或>300）
- 标准化：对连续特征做Z-Score标准化

**Step 3：模型训练**
```python
# 1. Logistic Regression（基线）
from sklearn.linear_model import LogisticRegression
lr = LogisticRegression(max_iter=1000)
lr.fit(X_train, y_train)

# 2. Random Forest
from sklearn.ensemble import RandomForestClassifier
rf = RandomForestClassifier(n_estimators=100, max_depth=10)
rf.fit(X_train, y_train)

# 3. XGBoost
import xgboost as xgb
xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.1)
xgb_model.fit(X_train, y_train)
```

**Step 4：评估**
- 对每个模型计算：Accuracy, Precision, Recall, F1, AUC
- 绘制ROC曲线（三条曲线对比）
- 绘制混淆矩阵

**Step 5：可解释分析**
```python
import shap
explainer = shap.TreeExplainer(xgb_model)
shap_values = explainer.shap_values(X_test)
shap.summary_plot(shap_values, X_test)
```

---

## 六、汇报PPT建议结构

| 页码 | 内容 | 说明 |
|------|------|------|
| 1 | 封面 | 题目、姓名、学号、日期 |
| 2 | 研究背景与动机 | 为什么做（ICU死亡率预测的重要性） |
| 3 | 相关工作 | 3-4篇已有论文的结论概述 |
| 4 | 数据集介绍 | MIMIC-IV简介、数据来源、样本量 |
| 5 | 特征设计 | 提取了哪些特征、为什么选这些特征 |
| 6 | **模型架构图** | 上面画的pipeline图或模型结构图 |
| 7 | 实验设置 | 数据划分方式、模型参数设置 |
| 8 | **实验结果** | 三个模型的AUC/Accuracy/F1对比表格 + ROC曲线 |
| 9 | 结果分析 | 哪个模型最好、为什么、混淆矩阵分析 |
| 10 | 特征重要性 | SHAP分析结果、哪些因素最影响死亡预测 |
| 11 | 结论与展望 | 总结+不足+改进方向 |
| 12 | 致谢 | |

---

## 七、时间规划建议（2-3天完成）

| 时间 | 任务 | 产出 |
|------|------|------|
| **第0天（现在）** | 注册PhysioNet + CITI培训 | 证书到手，提交MIMIC申请 |
| 第1天上午 | 等待数据权限期间，先搭建代码框架 | 可运行的代码骨架（用模拟数据测试） |
| 第1天下午 | 数据权限获批后，提取数据 | 清洗好的数据集CSV |
| 第1天晚上 | 数据预处理 + 模型训练 | 三个训练好的模型 |
| 第2天上午 | 模型评估 + 可视化 + SHAP分析 | 所有图表和评估指标 |
| 第2天下午 | 撰写实验报告 / 制作PPT | 完整报告或PPT |

**注意**：MIMIC数据申请需要1-2周，建议**今天立即开始申请**。在等待期间可以先完成代码框架的搭建和模拟数据测试。

---

## 八、预期结果参考

根据已有工作，你的实验结果大致应该在这个范围：

| 模型 | AUC | Accuracy | F1 |
|------|-----|----------|----|
| Logistic Regression | 0.75~0.80 | 0.78~0.82 | 0.45~0.55 |
| Random Forest | 0.82~0.88 | 0.83~0.88 | 0.50~0.60 |
| XGBoost | 0.84~0.90 | 0.85~0.90 | 0.52~0.65 |

> 注：由于ICU死亡率通常是类别不平衡问题（存活患者远多于死亡），Accuracy可能较高但F1对死亡类的识别能力更重要。
