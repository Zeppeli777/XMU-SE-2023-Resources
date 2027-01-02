"""
Cirrhosis Patient Survival Prediction - 数据加载与预处理
数据来源: Mayo Clinic Primary Biliary Cirrhosis (PBC) Study, 1974-1984
UCI Dataset #878: https://archive.ics.uci.edu/dataset/878/
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import warnings
warnings.filterwarnings('ignore')


def load_cirrhosis_data():
    """
    加载Cirrhosis患者生存预测数据集
    优先从本地CSV加载，无本地文件时尝试网络下载
    返回: DataFrame, 特征列表, 目标变量名
    """
    import os
    
    # 获取可能的文件路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    local_paths = [
        os.path.join(project_dir, 'cirrhosis.csv'),
        os.path.join(os.getcwd(), 'cirrhosis.csv'),
        'cirrhosis.csv',
    ]
    
    df = None
    
    # 1. 优先从本地CSV加载
    for path in local_paths:
        if os.path.exists(path):
            print(f"  从本地加载数据: {path}")
            df = pd.read_csv(path)
            break
    
    # 2. 本地无文件则尝试网络下载
    if df is None:
        print("  本地未找到数据，尝试从网络下载...")
        try:
            import ssl
            import urllib.request
            ssl._create_default_https_context = ssl._create_unverified_context
            
            # UCI官方数据下载链接
            zip_url = "https://archive.ics.uci.edu/static/public/878/cirrhosis+patient+survival+prediction+dataset-1.zip"
            zip_path = '/tmp/cirrhosis_uci.zip'
            
            req = urllib.request.Request(zip_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=60) as resp:
                with open(zip_path, 'wb') as f:
                    f.write(resp.read())
            
            import zipfile
            with zipfile.ZipFile(zip_path) as z:
                z.extract('cirrhosis.csv', '/tmp/cirrhosis_uci/')
            
            df = pd.read_csv('/tmp/cirrhosis_uci/cirrhosis.csv')
            # 保存到本地供下次使用
            df.to_csv(local_paths[0], index=False)
            print(f"  下载成功，已保存到: {local_paths[0]}")
        except Exception as e:
            print(f"  网络下载失败: {e}")
            print("  请从 https://archive.ics.uci.edu/dataset/878/ 手动下载数据")
            print("  将 cirrhosis.csv 放在项目根目录下")
            raise
    
    # 删除ID列（无意义标识符）和N_Days（与目标变量高度相关，属于数据泄漏）
    df = df.drop(columns=['ID', 'N_Days'])
    
    # 目标变量编码: D(death)=0, C(censored)=1, CL(liver tx)=2
    status_map = {'D': 0, 'C': 1, 'CL': 2}
    df['Status'] = df['Status'].map(status_map)

    # 二分类转换: D(0) + CL(2) -> 0 (不良结局), C(1) -> 1 (存活)
    # 原因: CL类样本极少(4.5%)，三分类下模型完全无法识别CL类
    # D和CL均代表病情严重至死亡或需移植，合并为"不良结局"具有临床合理性
    df['Status_Binary'] = df['Status'].map({0: 0, 2: 0, 1: 1})

    feature_cols = [c for c in df.columns if c not in ['Status', 'Status_Binary']]

    print("=" * 60)
    print("  数据集: Cirrhosis Patient Survival Prediction")
    print("  来源: Mayo Clinic PBC Study (1974-1984)")
    print("=" * 60)
    print(f"  总样本数: {len(df)}")
    print(f"  特征数量: {len(feature_cols)}")
    print(f"  原始三分类分布:")
    print(f"    D (Death)      : {(df['Status']==0).sum()} ({(df['Status']==0).mean()*100:.1f}%)")
    print(f"    C (Censored)   : {(df['Status']==1).sum()} ({(df['Status']==1).mean()*100:.1f}%)")
    print(f"    CL (Transplant): {(df['Status']==2).sum()} ({(df['Status']==2).mean()*100:.1f}%)")
    print(f"  二分类分布 (D+CL vs C):")
    print(f"    0 (不良结局: D+CL): {(df['Status_Binary']==0).sum()} ({(df['Status_Binary']==0).mean()*100:.1f}%)")
    print(f"    1 (存活: C)        : {(df['Status_Binary']==1).sum()} ({(df['Status_Binary']==1).mean()*100:.1f}%)")
    print("=" * 60)
    
    return df, feature_cols, 'Status_Binary'


def preprocess_data(df, feature_cols, target_col):
    """
    数据预处理:
    1. 类别特征编码
    2. 缺失值处理 (>30%丢弃, 其余中位数填充)
    3. 异常值边界裁剪
    4. 分层采样划分训练集/测试集
    5. Z-Score标准化
    """
    X = df[feature_cols].copy()
    y = df[target_col].copy()
    
    # Step 1: 类别特征编码
    print("\n[Step 1] 类别特征编码")
    
    # 二元类别: Y/N -> 1/0
    binary_cols = ['Ascites', 'Hepatomegaly', 'Spiders']
    for col in binary_cols:
        X[col] = X[col].map({'Y': 1, 'N': 0})
    
    # Sex: M/F -> 1/0
    X['Sex'] = X['Sex'].map({'M': 1, 'F': 0})
    
    # Drug: D-penicillamine=1, Placebo=0
    X['Drug'] = X['Drug'].map({'D-penicillamine': 1, 'Placebo': 0})
    
    # Edema: N=0, S=1, Y=2（有序编码，严重程度递增）
    X['Edema'] = X['Edema'].map({'N': 0, 'S': 1, 'Y': 2})
    
    print(f"  已编码: {binary_cols + ['Sex', 'Drug', 'Edema']}")
    
    # Step 2: 缺失值处理
    print("\n[Step 2] 缺失值处理")
    missing_ratio = X.isnull().sum() / len(X)
    print(f"  各特征缺失率:")
    for col in feature_cols:
        if missing_ratio[col] > 0:
            print(f"    {col}: {missing_ratio[col]*100:.1f}%")
    
    # 删除缺失率>30%的特征列
    cols_to_drop = missing_ratio[missing_ratio > 0.3].index.tolist()
    if cols_to_drop:
        print(f"  删除特征(缺失率>30%): {cols_to_drop}")
        X = X.drop(columns=cols_to_drop)
    else:
        print("  没有特征缺失率超过30%")
    
    # 剩余缺失值用中位数填充
    imputer = SimpleImputer(strategy='median')
    X_imputed = pd.DataFrame(
        imputer.fit_transform(X),
        columns=X.columns,
        index=X.index
    )
    print(f"  剩余缺失值已用中位数填充")
    
    # Step 3: 异常值处理（临床合理范围裁剪）
    print("\n[Step 3] 异常值处理 (边界裁剪)")
    clip_ranges = {
        'Bilirubin': (0, 30),          # 血清胆红素 (mg/dl), 正常<1.2, 重度黄疸<20
        'Cholesterol': (50, 600),      # 胆固醇 (mg/dl), 正常<200, 极罕见>500
        'Albumin': (1.5, 5.5),         # 白蛋白 (gm/dl), 正常3.5-5.0
        'Copper': (0, 400),            # 尿铜 (ug/day), 正常<60, Wilson病<300
        'Alk_Phos': (0, 3000),         # 碱性磷酸酶 (U/L), 正常40-130, 胆道梗阻<2000
        'SGOT': (0, 400),              # SGOT (U/ml), 正常<40, 急性肝损伤<350
        'Tryglicerides': (0, 400),     # 甘油三酯 (mg/dl), 正常<150
        'Platelets': (20, 800),        # 血小板 (ml/1000), 脾亢可低至50
        'Prothrombin': (5, 20),        # 凝血酶原时间 (s), 正常11-13.5, INR>1.5有风险
    }
    
    for col, (low, high) in clip_ranges.items():
        if col in X_imputed.columns:
            before = ((X_imputed[col] < low) | (X_imputed[col] > high)).sum()
            X_imputed[col] = X_imputed[col].clip(low, high)
            if before > 0:
                print(f"    {col}: 裁剪了{before}个异常值 -> [{low}, {high}]")
    
    # Age从天数转为年数（更直观）
    if 'Age' in X_imputed.columns:
        X_imputed['Age'] = X_imputed['Age'] / 365.25
        print(f"    Age: 已从天数转换为年数")
    
    # Step 4: 数据集划分 (分层采样)
    print("\n[Step 4] 数据集划分 (分层采样, 训练集70%, 测试集30%)")
    X_train, X_test, y_train, y_test = train_test_split(
        X_imputed, y,
        test_size=0.3,
        random_state=42,
        stratify=y
    )
    print(f"  训练集: {len(X_train)} 样本")
    print(f"  测试集: {len(X_test)} 样本")
    for cls, name in [(0, '不良结局(D+CL)'), (1, '存活(C)')]:
        print(f"  训练集 {name}: {(y_train==cls).sum()} ({(y_train==cls).mean()*100:.1f}%)")
        print(f"  测试集  {name}: {(y_test==cls).sum()} ({(y_test==cls).mean()*100:.1f}%)")
    
    # Step 5: Z-Score标准化
    print("\n[Step 5] Z-Score标准化")
    scaler = StandardScaler()
    X_train_scaled = pd.DataFrame(
        scaler.fit_transform(X_train),
        columns=X_train.columns,
        index=X_train.index
    )
    X_test_scaled = pd.DataFrame(
        scaler.transform(X_test),
        columns=X_test.columns,
        index=X_test.index
    )
    print("  标准化完成")
    
    final_features = list(X_train_scaled.columns)
    
    return X_train_scaled, X_test_scaled, y_train, y_test, final_features, scaler


def get_feature_description():
    """获取特征的中文/英文对照说明"""
    return {
        'Drug': 'Treatment drug',
        'Age': 'Age (years)',
        'Sex': 'Sex (1=M, 0=F)',
        'Ascites': 'Ascites',
        'Hepatomegaly': 'Hepatomegaly',
        'Spiders': 'Spider angiomata',
        'Edema': 'Edema severity',
        'Bilirubin': 'Serum Bilirubin (mg/dl)',
        'Cholesterol': 'Cholesterol (mg/dl)',
        'Albumin': 'Albumin (gm/dl)',
        'Copper': 'Urine Copper (ug/day)',
        'Alk_Phos': 'Alkaline Phosphatase (U/L)',
        'SGOT': 'SGOT (U/ml)',
        'Tryglicerides': 'Triglycerides (mg/dl)',
        'Platelets': 'Platelets (ml/1000)',
        'Prothrombin': 'Prothrombin Time (s)',
        'Stage': 'Histologic Stage (1-4)'
    }


def get_clinical_background():
    """获取临床背景说明（用于实验报告）"""
    return """
Primary Biliary Cirrhosis (PBC) 是一种慢性自身免疫性肝病，主要影响中年女性。
其特征是肝内小胆管的进行性破坏，导致胆汁淤积、肝纤维化，最终发展为肝硬化。
Mayo Clinic于1974-1984年开展了针对PBC的随机对照试验，比较D-penicillamine
与安慰剂的疗效。本数据集包含418名患者的人口学特征、临床症状、生化指标和
组织学分期，用于预测患者的生存结局（死亡/存活/肝移植）。

三分类生存结局定义:
- D (Death): 研究期间死亡
- C (Censored): 存活至研究结束 (1986年7月)
- CL (Liver Transplant): 因肝移植而审查
    """
