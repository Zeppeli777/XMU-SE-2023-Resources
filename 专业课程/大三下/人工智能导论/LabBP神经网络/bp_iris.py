import numpy as np
import random
import math

# 设置随机种子以保证可复现性（每次运行会重新设置不同的种子）

def sigmoid(x):
    """Sigmoid激活函数"""
    return 1.0 / (1.0 + np.exp(-x))

def sigmoid_derivative(x):
    """Sigmoid函数的导数（输入为sigmoid的输出值）"""
    return x * (1.0 - x)

def load_data(filepath):
    """加载数据集，返回特征和标签"""
    data = []
    labels = []
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(',')
            features = [float(p) for p in parts[:4]]
            label = int(parts[4])
            data.append(features)
            labels.append(label)
    return np.array(data), np.array(labels)

class BPNetwork:
    """4-10-3结构的BP神经网络"""
    def __init__(self, input_size=4, hidden_size=10, output_size=3, lr=0.1):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        self.lr = lr  # 学习率

        # 初始化权值和阈值（使用较小的随机值）
        # 输入层到隐含层
        self.w_ih = np.random.uniform(-0.5, 0.5, (input_size, hidden_size))
        self.theta_h = np.random.uniform(-0.5, 0.5, hidden_size)
        # 隐含层到输出层
        self.w_ho = np.random.uniform(-0.5, 0.5, (hidden_size, output_size))
        self.theta_o = np.random.uniform(-0.5, 0.5, output_size)

    def forward(self, x):
        """前向传播
        x: 单个样本的特征向量，shape=(4,)
        返回: 输出层输出和隐含层输出（用于反向传播）
        """
        # 隐含层
        self.net_h = np.dot(x, self.w_ih) + self.theta_h  # net = sum(w*x) + theta
        self.out_h = sigmoid(self.net_h)                   # 隐含层输出
        # 输出层
        self.net_o = np.dot(self.out_h, self.w_ho) + self.theta_o
        self.out_o = sigmoid(self.net_o)                   # 输出层输出
        return self.out_o, self.out_h

    def backward(self, x, t):
        """反向传播，更新权值和阈值
        x: 输入特征
        t: 目标输出（one-hot编码）
        """
        # 计算输出层误差项 delta_o = (t - o) * f'(net_o)
        # 由于f'(net) = f(net)*(1-f(net)) = out_o*(1-out_o)
        error_o = t - self.out_o
        delta_o = error_o * sigmoid_derivative(self.out_o)

        # 计算隐含层误差项 delta_h = sum(delta_o * w_ho) * f'(net_h)
        delta_h = np.dot(delta_o, self.w_ho.T) * sigmoid_derivative(self.out_h)

        # 更新隐含层到输出层的权值和阈值
        # Δw = η * delta * x
        for j in range(self.hidden_size):
            for k in range(self.output_size):
                self.w_ho[j][k] += self.lr * delta_o[k] * self.out_h[j]
        for k in range(self.output_size):
            self.theta_o[k] += self.lr * delta_o[k]

        # 更新输入层到隐含层的权值和阈值
        for i in range(self.input_size):
            for j in range(self.hidden_size):
                self.w_ih[i][j] += self.lr * delta_h[j] * x[i]
        for j in range(self.hidden_size):
            self.theta_h[j] += self.lr * delta_h[j]

    def train(self, X, Y, epochs=1000, error_threshold=0.01):
        """训练网络
        X: 训练样本特征
        Y: 训练样本标签（1,2,3）
        epochs: 最大迭代次数
        error_threshold: 误差阈值
        """
        n_samples = len(X)
        for epoch in range(epochs):
            total_error = 0.0
            for i in range(n_samples):
                x = X[i]
                # 将标签转换为one-hot编码（标签1,2,3对应索引0,1,2）
                t = np.zeros(self.output_size)
                t[Y[i] - 1] = 1.0

                # 前向传播
                out_o, out_h = self.forward(x)

                # 计算误差（均方误差 MSE = 0.5 * sum(t - o)^2）
                error = 0.5 * np.sum((t - out_o) ** 2)
                total_error += error

                # 反向传播
                self.backward(x, t)

            mse = total_error / n_samples
            if mse < error_threshold:
                break
        return mse

    def predict(self, x):
        """预测单个样本的类别"""
        out_o, _ = self.forward(x)
        # 输出值最大的位置即为预测类别（0,1,2对应类别1,2,3）
        return np.argmax(out_o) + 1

    def evaluate(self, X, Y):
        """评估模型准确率"""
        correct = 0
        for i in range(len(X)):
            pred = self.predict(X[i])
            if pred == Y[i]:
                correct += 1
        return correct / len(X)


def main():
    # 加载数据
    train_X, train_Y = load_data('Iris-train.txt')
    test_X, test_Y = load_data('Iris-test.txt')

    # 实验参数
    lr = 0.1          # 学习率
    epochs = 2000     # 最大迭代次数
    hidden_size = 10  # 隐含层神经元数
    runs = 10         # 独立运行次数

    accuracies = []

    print("=" * 50)
    print("BP神经网络 Iris 分类实验")
    print("=" * 50)
    print(f"网络结构: 4-{hidden_size}-3")
    print(f"学习率 η: {lr}")
    print(f"最大迭代次数: {epochs}")
    print(f"独立运行次数: {runs}")
    print("=" * 50)

    for run in range(1, runs + 1):
        # 每次运行使用不同的随机种子，重新初始化权值
        seed = random.randint(0, 10000)
        np.random.seed(seed)
        random.seed(seed)

        # 创建并训练网络
        net = BPNetwork(input_size=4, hidden_size=hidden_size, output_size=3, lr=lr)
        final_mse = net.train(train_X, train_Y, epochs=epochs, error_threshold=0.001)

        # 在测试集上评估
        acc = net.evaluate(test_X, test_Y)
        accuracies.append(acc)
        print(f"第 {run:2d} 次运行: 准确率 = {acc*100:.2f}%  (最终MSE={final_mse:.6f})")

    # 统计结果
    avg_acc = np.mean(accuracies)
    std_acc = np.std(accuracies)

    print("=" * 50)
    print("实验结果汇总")
    print("=" * 50)
    print(f"10次准确率: {[f'{a*100:.2f}%' for a in accuracies]}")
    print(f"平均准确率: {avg_acc*100:.2f}%")
    print(f"标准差:     {std_acc*100:.2f}%")
    print("=" * 50)


if __name__ == '__main__':
    main()
