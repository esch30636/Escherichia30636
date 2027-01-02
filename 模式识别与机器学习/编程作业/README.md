# 模式识别编程作业（Python 实现）

本目录把 `D:\Repositories\Escherichia30636\模式识别` 下各次作业 docx 中的**编程题**
全部用 Python 实现，按讲义分成 8 个文件夹（L1、L2、L3、L4-1、L4-2、L5、L6、L7-8），
文件以「讲义号_题号」命名。每个脚本可独立运行，运行后在**本文件夹的** `results/`
下保存图与表格，并在控制台打印题目要求的结果（迭代过程、正确率、支撑向量、
概率值等）。L1 绪论只有理论题，没有编程作业。

```
编程作业/
├── L1/            说明.txt（无编程题）
├── L2/            L2_编程1~4 + results/
├── L3/            L3_编程1~5 + results/
├── L4-1/          L4-1_编程1~2 + results/
├── L4-2/          L4-2_编程1~2 + results/
├── L5/            L5_编程1~4 + results/
├── L6/            L6_编程1~2、mnist_loader.py、data/MNIST + results/
├── L7-8/          L7-8_编程1~2、mnist_loader.py、data/MNIST + results/
└── README.md
```

## 运行环境（统一一个 conda 环境：`pr`）

基于本机 Anaconda（`D:\Applications\Anaconda3`）创建，Python 3.11：

```bash
conda create -n pr python=3.11 -y
conda activate pr
pip install numpy matplotlib scikit-learn scipy pillow torch cvxopt
```

已安装版本：numpy 2.4.6、matplotlib 3.11.2、scikit-learn 1.9.1、scipy 1.17.1、
pillow 13.0.0、torch 2.15.0+cpu、cvxopt 1.3.3。**所有脚本都只用这一个环境**：

```bash
conda activate pr
python L2/L2_编程2_高斯数据实验.py
# 或不激活环境直接用解释器全路径：
D:\Applications\Anaconda3\envs\pr\python.exe L2\L2_编程2_高斯数据实验.py
```

说明：
- 绘图使用 Agg 后端，图只保存不弹窗（`results/*.png`）；中文字体用 Microsoft YaHei。
- MNIST 数据在 `data/MNIST/`（idx.gz 已预下载；缺失时脚本自动从官方镜像下载）。
- IRIS 使用 scikit-learn 自带数据，无需联网。
- 各脚本的超参数（学习率、epoch、batch、C、核参数等）均按题目"自定"要求写在
  文件头部 docstring 与代码常量中，便于修改复现。

## 题目 ↔ 脚本对照表

| 来源 docx | 题号 | 脚本 |
|---|---|---|
| L2感知器算法作业 | 编程1（PLA 与 Pocket 算法） | `L2_编程1_PLA与Pocket.py` |
| L2感知器算法作业 | 编程2（高斯数据 a–e） | `L2_编程2_高斯数据实验.py` |
| L2感知器算法作业 | 编程3（改均值 [1,0]/[0,1]） | `L2_编程3_改变均值实验.py` |
| L2感知器算法作业 | 编程4（超参数/样本/分布讨论） | `L2_编程4_超参数讨论.py` |
| L3线性回归作业 | 编程1（广义逆 + 梯度下降） | `L3_编程1_广义逆与梯度下降.py` |
| L3线性回归作业 | 编程2（高斯数据 a–e） | `L3_编程2_高斯数据实验.py` |
| L3线性回归作业 | 编程3（改均值 [1,0]/[0,1]） | `L3_编程3_改变均值实验.py` |
| L3线性回归作业 | 编程4（lr/batch/epoch 等讨论） | `L3_编程4_超参数讨论.py` |
| L3线性回归作业 | 编程5（六种优化器对比） | `L3_编程5_六种优化器对比.py` |
| L4-1Fisher线性判别作业 | 编程1（Fisher 线性判别） | `L4-1_编程1_Fisher线性判别.py` |
| L4-1Fisher线性判别作业 | 编程2（高斯数据 a–d） | `L4-1_编程2_高斯数据实验.py` |
| L4-2逻辑斯蒂回归作业 | 编程1（Logistic 回归） | `L4-2_编程1_逻辑斯蒂回归.py` |
| L4-2逻辑斯蒂回归作业 | 编程2（高斯数据 a–f，含逐样本概率） | `L4-2_编程2_高斯数据实验.py` |
| L5支撑向量机作业2026 | 编程1（Primal/Dual/Kernel-SVM，二次规划） | `L5_编程1_三种SVM实现.py` |
| L5支撑向量机作业2026 | 编程2（70/30，a–e，含支撑向量标注） | `L5_编程2_高斯数据实验.py` |
| L5支撑向量机作业2026 | 编程3（改均值 [3,0]/[0,3]） | `L5_编程3_改变均值实验.py` |
| L5支撑向量机作业2026 | 编程4（C/核/样本/分布讨论） | `L5_编程4_超参数讨论.py` |
| L6多类分类作业 | 编程1（IRIS：OVO+感知器、Softmax） | `L6_编程1_IRIS多类分类.py` |
| L6多类分类作业 | 编程2（MNIST Softmax，10 epoch） | `L6_编程2_MNIST_Softmax.py` |
| L7-8神经网络与深度学习作业 | 编程1（IRIS 自设计神经网络讨论） | `L7-8_编程1_IRIS神经网络.py` |
| L7-8神经网络与深度学习作业 | 编程2（LeNet on MNIST，10 epoch） | `L7-8_编程2_MNIST_LeNet.py` |

辅助模块（非题目）：`mnist_loader.py` —— MNIST idx.gz 读取/自动下载，在 `L6/` 和
`L7-8/` 各放一份，供各自的编程 2 使用；数据默认读自本文件夹 `data/MNIST`（缺失
自动下载）。

## 实现要点

- **增广权向量**约定 `w = (b, w1, w2, ...)`，分类面为 `w·[1,x]^T = 0`。
- **PLA/Pocket**：每次迭代在错分样本中随机挑一个更新；Pocket 保留样本内错分
  最少的权向量，故线性不可分时也能停机。
- **线性回归分类**：以 ±1 为回归目标做最小二乘，`sign(w·x~)` 为分类函数；
  广义逆闭式解与梯度下降解互相验证。
- **Fisher**：`w ∝ S_W^{-1}(m1-m2)`，阈值取投影均值先验加权中点。
- **Logistic**：交叉熵 + （小批量）梯度下降，损失用稳定形式防溢出；输出每样本
  `P(y=+1|x)`（另存 CSV）。
- **SVM**：二次规划用 cvxopt `solvers.qp`（Primal 变量 (w,b,ξ)，Dual/Kernel 变量
  α，含等式与盒约束）；支撑向量取 α>1e-6；间隔面 g=±1 与分类面一同作图。
- **多类**：OVO 投票（基分类器为感知器）与线性 Softmax 回归（交叉熵 GD）。
- **神经网络**：IRIS 用纯 numpy 反向传播 MLP（可配层数/节点/激活/学习率）；
  MNIST LeNet 用 PyTorch 按题目结构搭建（Sigmoid 激活、AvgPool、120/84/10 全连接）。

## 结果概览（本机运行，seed 固定可复现）

- L2 编程2：两类远离时 PLA/Pocket 均 2 次迭代收敛，训练/测试 100%；编程3 重叠时
  PLA 不收敛、Pocket 测试约 74%。
- L3 编程2：广义逆与 GD 分类面一致，训练/测试 100%；编程5 展示六种优化器轨迹差异。
- L4-1 编程2：Fisher 投影方向 ≈(-0.70,-0.71)，阈值 ≈0，训练/测试 100%。
- L4-2 编程2：Logistic 测试 100%，逐样本概率见 `results/L4-2_编程2_测试集概率.csv`。
- L5 编程2：四种 SVM 测试 99.2%–100%；Dual 支撑向量 3 个；并观察到"数值上落在
  间隔面但 α≈0"的样本（容差所致），回应第 (e) 问。
- L6 编程1：OVO 与 Softmax 测试均 100%（混淆矩阵全对角）。
- L6 编程2：线性 Softmax 10 epoch 测试精度 91.76%。
- L7-8 编程1：单层 relu 网络测试 100%；两层 relu + lr=0.1 发散（nan），lr=0.05 稳定。
- L7-8 编程2：LeNet 10 epoch 测试精度 98.60%（Adam lr=3e-3 + 输入标准化；若用
  普通 SGD，全 Sigmoid 网络梯度消失、10 epoch 仍停在随机水平）。
