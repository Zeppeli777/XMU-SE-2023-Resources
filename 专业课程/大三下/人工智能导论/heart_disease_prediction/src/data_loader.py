"""
数据加载与预处理模块
UCI Heart Disease Dataset (Cleveland)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
import warnings
warnings.filterwarnings('ignore')


def load_heart_disease_data():
    """
    加载UCI心脏病数据集
    返回: DataFrame, 特征列表, 目标变量名
    """
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"
    
    columns = [
        'age',           # 年龄
        'sex',           # 性别 (1=男, 0=女)
        'cp',            # 胸痛类型 (1-4)
        'trestbps',      # 静息血压 (mmHg)
        'chol',          # 血清胆固醇 (mg/dl)
        'fbs',           # 空腹血糖>120 (1=是, 0=否)
        'restecg',       # 静息心电图结果 (0-2)
        'thalach',       # 最大心率
        'exang',         # 运动诱发心绞痛 (1=是, 0=否)
        'oldpeak',       # ST段压低幅度
        'slope',         # 峰值ST段斜率 (1-3)
        'ca',            # 主要血管数 (0-3)
        'thal',          # 地中海贫血类型 (3=正常, 6=固定缺陷, 7=可逆缺陷)
        'target'         # 目标: 0=无心脏病, 1-4=有心脏病(不同程度)
    ]
    
    df = pd.read_csv(url, names=columns)
    
    # 缺失值在原始数据中用 '?' 表示，先转为NaN
    df = df.replace('?', np.nan)
    
    # 将所有列转为数值类型
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # 将target转为二分类: 0=无心脏病, 1=有心脏病 (1-4都转为1)
    df['target'] = df['target'].apply(lambda x: 1 if x > 0 else 0)
    
    feature_cols = [c for c in df.columns if c != 'target']
    
    print(f"=" * 50)
    print(f"数据集加载完成")
    print(f"总样本数: {len(df)}")
    print(f"特征数量: {len(feature_cols)}")
    print(f"正样本(有心脏病): {df['target'].sum()} ({df['target'].mean()*100:.1f}%)")
    print(f"负样本(无心脏病): {(df['target']==0).sum()} ({(1-df['target'].mean())*100:.1f}%)")
    print(f"=" * 50)
    
    return df, feature_cols, 'target'


def preprocess_data(df, feature_cols, target_col):
    """
    数据预处理流程:
    1. 缺失值处理 (列缺失率>30%丢弃, 其余中位数填充)
    2. 异常值剔除 (基于临床合理范围)
    3. 数据集划分 (训练集70%, 测试集30%, 分层采样)
    4. Z-Score标准化
    """
    X = df[feature_cols].copy()
    y = df[target_col].copy()
    
    # Step 1: 缺失值处理
    print("\n[Step 1] 缺失值处理")
    missing_ratio = X.isnull().sum() / len(X)
    print(f"各特征缺失率:")
    for col in feature_cols:
        print(f"  {col}: {missing_ratio[col]*100:.1f}%")
    
    # 删除缺失率>30%的特征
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
    
    # Step 2: 异常值剔除 (基于临床合理范围进行边界裁剪)
    print("\n[Step 2] 异常值处理 (边界裁剪)")
    clip_ranges = {
        'age': (20, 100),
        'trestbps': (80, 220),
        'chol': (100, 600),
        'thalach': (60, 220),
        'oldpeak': (0, 6.5)
    }
    
    for col, (low, high) in clip_ranges.items():
        if col in X_imputed.columns:
            before = (X_imputed[col] < low) | (X_imputed[col] > high)
            X_imputed[col] = X_imputed[col].clip(low, high)
            n_clipped = before.sum()
            if n_clipped > 0:
                print(f"  {col}: 裁剪了{n_clipped}个异常值到范围[{low}, {high}]")
    
    # Step 3: 数据集划分 (分层采样)
    print("\n[Step 3] 数据集划分 (分层采样, 训练集70%, 测试集30%)")
    X_train, X_test, y_train, y_test = train_test_split(
        X_imputed, y, 
        test_size=0.3, 
        random_state=42, 
        stratify=y
    )
    print(f"  训练集: {len(X_train)} 样本")
    print(f"  测试集: {len(X_test)} 样本")
    print(f"  训练集正样本比例: {y_train.mean()*100:.1f}%")
    print(f"  测试集正样本比例: {y_test.mean()*100:.1f}%")
    
    # Step 4: Z-Score标准化
    print("\n[Step 4] Z-Score标准化")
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
    print("  标准化完成 (使用训练集参数对测试集进行转换)")
    
    # 保存特征名供后续使用
    final_features = list(X_train_scaled.columns)
    
    return X_train_scaled, X_test_scaled, y_train, y_test, final_features, scaler


def get_feature_description():
    """获取特征的中文说明"""
    return {
        'age': '年龄',
        'sex': '性别(1=男,0=女)',
        'cp': '胸痛类型',
        'trestbps': '静息血压(mmHg)',
        'chol': '胆固醇(mg/dl)',
        'fbs': '空腹血糖>120',
        'restecg': '静息心电图',
        'thalach': '最大心率',
        'exang': '运动诱发心绞痛',
        'oldpeak': 'ST段压低',
        'slope': 'ST段斜率',
        'ca': '主要血管数',
        'thal': '地中海贫血类型'
    }
