# 《模式识别与机器学习》课程复习笔记总览

**算法通式详解**　[打开黑白 PDF](./00_算法通式_黑白版.pdf) · [查看 Markdown](./00_算法通式_黑白版.md)。第 2–3 页说明共用符号和运算方法。19 个算法各占两页，按符号含义、取值来源、计算步骤和输出查阅。

> 本套笔记依据华中科技大学《模式识别与机器学习》全部 19 份 PDF 课件（Yang 讲授 1–11 讲 + ZLM 讲授 12–18 讲，共 849 页）、ZLM 部分对应的 8 份原始 `.pptx`（含演讲者备注与 OMML 公式），以及 `模式识别/` 目录下全部 10 份作业/习题解答 `.docx`（含内嵌 EMF/WMF 样本表还原）编写。所有关键公式、矩阵推导、图表与数值例题均经原页渲染看图核验与 Python 复算，并明确勘误了原课件中的数十处印刷/符号笔误。

---

## 一、课程知识全景图

```mermaid
flowchart TD
    A["模式识别与机器学习"] --> B["上篇 Yang: 判别模型与深度学习 (L1-L11)"]
    A --> C["下篇 ZLM: 集成/统计决策/特征/聚类 (L12-L18)"]
    B --> B1["基础: 01 绪论"]
    B --> B2["线性模型: 02 PLA · 03 线性回归 · 04 Fisher · 05 Logistic"]
    B --> B3["非线性与核: 06 非线性分类 · 07 线性SVM · 08 对偶核SVM · 09 多类分类"]
    B --> B4["深度网络: 10 MLP与BP · 11 CNN及经典网络应用"]
    C --> C1["集成学习: 12.1 Bagging与AdaBoost · 12.2 决策树与随机森林"]
    C --> C2["统计决策与估计: 13 贝叶斯决策 · 14 参数估计MLE/BE · 15 非参数估计/近邻/PNN"]
    C --> C3["降维与无监督: 16 特征选择 · 17 特征提取PCA/KL · 18 聚类分析"]
```

---

## 二、笔记目录导航

### 上篇：判别模型、SVM 与深度学习（L1–L11）

| 序号 | 笔记文件 | 对应原课件 | 核心考点 | 重要度 |
|---|---|---|---|---|
| 1 | [01_绪论.md](./01_绪论.md) | `1-第一次课-绪论yang2024s.pdf` (42P) | PR 流程、学习类型、过拟合直观、Confusion Matrix/F1 | ★★ |
| 2 | [02_感知器算法.md](./02_感知器算法.md) | `2-第二次课-感知器算法yang2024.pdf` (30P) | 增广向量、PLA 更新规则、**收敛性证明**、Pocket 口袋算法 | ★★★ |
| 3 | [03_线性回归.md](./03_线性回归.md) | `3-第三次课-线性回归yang2024.pdf` (36P) | 最小二乘闭式解、伪逆 $X^\dagger$、帽矩阵、二分类应用 | ★★★ |
| 4 | [04_Fisher线性判别.md](./04_Fisher线性判别.md) | `4-第四次课-Fisher线性判别yang24.pdf` (16P) | 类内/类间散度、瑞利商求导、$w^*\propto S_W^{-1}(m_1-m_2)$、阈值 $y_0$ | ★★★ |
| 5 | [05_Logistic回归.md](./05_Logistic回归.md) | `5-第四次课-Logistic回归yang24.pdf` (21P) | Sigmoid、交叉熵损失与梯度、GD/SGD 与 PLA 联系、Scaled CE 上界 | ★★★ |
| 6 | [06_非线性分类.md](./06_非线性分类.md) | `6-第五次课-非线性分类yang24.pdf` (16P) | 多项式非线性映射 $\Phi(x)$、维度爆炸与过拟合代价 | ★★ |
| 7 | [07_线性支撑向量机.md](./07_线性支撑向量机.md) | `7-第五次课-线性支撑向量机yang24.pdf` (24P) | 几何/函数间隔、硬间隔最大间隔 QP、手算例题 | ★★★ |
| 8 | [08_对偶与核支撑向量机.md](./08_对偶与核支撑向量机.md) | `8-第六次课-对偶与核支撑向量机yang24.pdf` (24P) | 拉格朗日对偶、**KKT 条件**、支持向量稀疏性、核技巧与 RBF/多项式核 | ★★★ |
| 9 | [09_多类分类.md](./09_多类分类.md) | `9-第六次课-多类分类24.pdf` (13P) | OVR/OVO 分类器数与盲区、Softmax 回归与梯度推导 | ★★★ |
| 10 | [10_神经网络到深度学习.md](./10_神经网络到深度学习.md) | `10-第七次课-神经网络到深度学习24.pdf` (35P) | MLP、激活函数及导数、**BP 反向传播链式推导与计算图** | ★★★ |
| 11 | [11_卷积神经网络及应用.md](./11_卷积神经网络及应用.md) | `11-第八次课-卷积神经网络及应用yang24s.pdf` (62P) | 卷积尺寸/参数量计算、池化、LeNet/AlexNet/VGG/GoogLeNet/ResNet、检测分割 | ★★★ |

### 下篇：集成学习、统计决策、特征工程与聚类（L12–L18）

| 序号 | 笔记文件 | 对应原课件 | 核心考点 | 重要度 |
|---|---|---|---|---|
| 12.1 | [12.1_集成学习_Bagging与AdaBoost.md](./12.1_集成学习_Bagging与AdaBoost.md) | `zlm 12-part1` (55P + PPTX) | Bagging/OOB、**AdaBoost 权重更新与训练误差上界证明**、Haar 特征 | ★★★ |
| 12.2 | [12.2_集成学习_决策树与随机森林.md](./12.2_集成学习_决策树与随机森林.md) | `zlm 12-part2` (76P + PPTX) | ID3/C4.5/CART、**信息增益/增益率/Gini 手算**、CCP 剪枝、随机森林 | ★★★ |
| 13 | [13_基于统计决策的概率分类方法.md](./13_基于统计决策的概率分类方法.md) | `zlm 13` (92P + PPTX) | 最小错误率/最小风险贝叶斯、**正态判别三情形与决策边界**、ROC/AUC、朴素贝叶斯 | ★★★ |
| 14 | [14_概率密度函数的参数估计.md](./14_概率密度函数的参数估计.md) | `zlm 14` (62P + PPTX) | **MLE 最大似然推导**（单/多元正态）、**贝叶斯估计共轭递推与预测分布**、MLE/MAP/BE 对比 | ★★★ |
| 15 | [15_概率密度函数的非参数估计.md](./15_概率密度函数的非参数估计.md) | `zlm 15` (88P + PPTX) | 直方图、Parzen 窗收敛条件、$k_N$ 近邻、PNN、**1-NN 渐近错误率界证明**、剪辑/压缩近邻 | ★★★ |
| 16 | [16_特征选择.md](./16_特征选择.md) | `zlm 16` (65P + PPTX) | 维度灾难、可分性判据 $J_1\sim J_5$/Bhattacharyya/KL/熵、**分枝定界 BAB**、SFS/SBS/L-R、SVM-RFE | ★★★ |
| 17 | [17_特征提取_PCA与KL变换.md](./17_特征提取_PCA与KL变换.md) | `zlm 17` (49P + PPTX) | 散度矩阵变换、**PCA/K-L 最小均方误差证明与手算**、DKLT 白化、Eigenfaces | ★★★ |
| 18 | [18_聚类分析.md](./18_聚类分析.md) | `zlm 18` (43P + PPTX) | 距离/相似性度量、层次聚类、**K-Means/SSE**、CFSFDP、**FCM 模糊聚类**、轮廓系数 | ★★★ |

### 作业与综合刷题

| 序号 | 笔记文件 | 来源 | 内容 |
|---|---|---|---|
| 99 | [99_课后作业与习题考点解析.md](./99_课后作业与习题考点解析.md) | `模式识别/*.docx` (10 份) | L1–L8 全部作业 + 决策树 5 题（含 EMF 贷款表完整手算）+ 30 道官方解答复核 |

---

## 三、考前必背核心公式速查

| 主题 | 核心公式 | 章节 |
|---|---|---|
| PLA 更新与收敛界 | $\mathbf{w}_{t+1}=\mathbf{w}_t+y_n\mathbf{x}_n$；步数上界 $T \le R^2/\rho^2$ | [02](./02_感知器算法.md) |
| 线性回归闭式解 | $\mathbf{w}_{\text{lin}} = \mathbf{X}^\dagger \mathbf{y} = (\mathbf{X}^T\mathbf{X})^{-1}\mathbf{X}^T\mathbf{y}$ | [03](./03_线性回归.md) |
| Fisher 最佳投影 | $J(\mathbf{w})=\dfrac{\mathbf{w}^T\mathbf{S}_B\mathbf{w}}{\mathbf{w}^T\mathbf{S}_W\mathbf{w}}$，$\mathbf{w}^* \propto \mathbf{S}_W^{-1}(\mathbf{m}_1-\mathbf{m}_2)$ | [04](./04_Fisher线性判别.md) |
| Logistic 交叉熵梯度 | $\nabla E_{in}(\mathbf{w}) = \dfrac{1}{N}\sum_{n=1}^{N}\theta(-y_n\mathbf{w}^T\mathbf{x}_n)(-y_n\mathbf{x}_n)$ | [05](./05_Logistic回归.md) |
| 硬间隔 SVM 对偶 | $\max_{\boldsymbol{\alpha}} \sum_n\alpha_n - \frac{1}{2}\sum_{n,m}\alpha_n\alpha_m y_n y_m K(\mathbf{x}_n,\mathbf{x}_m)$ s.t. $\alpha_n\ge 0,\ \sum\alpha_n y_n=0$ | [08](./08_对偶与核支撑向量机.md) |
| Softmax 概率 | $p_k(\mathbf{x}) = \dfrac{e^{\mathbf{w}_k^T\mathbf{x}}}{\sum_j e^{\mathbf{w}_j^T\mathbf{x}}}$ | [09](./09_多类分类.md) |
| 卷积输出尺寸 | $O = \left\lfloor \dfrac{I - K + 2P}{S} \right\rfloor + 1$ | [11](./11_卷积神经网络及应用.md) |
| AdaBoost 权重与上界 | $\alpha_t=\frac{1}{2}\ln\frac{1-\varepsilon_t}{\varepsilon_t}$；训练误差 $\le \prod_t Z_t \le \exp\!\left(-2\sum_t \gamma_t^2\right)$ | [12.1](./12.1_集成学习_Bagging与AdaBoost.md) |
| 熵 / 增益率 / Gini | $H(D)=-\sum p_k\log_2 p_k$；$g_R=g/H_A(D)$；$\text{Gini}(D)=1-\sum p_k^2$ | [12.2](./12.2_集成学习_决策树与随机森林.md) |
| 最小风险决策 | $R(\alpha_i\mid\mathbf{x})=\sum_j \lambda(\alpha_i,\omega_j)P(\omega_j\mid\mathbf{x})$ | [13](./13_基于统计决策的概率分类方法.md) |
| 正态判别函数 | $g_i(\mathbf{x})=-\frac{1}{2}(\mathbf{x}-\boldsymbol{\mu}_i)^T\Sigma_i^{-1}(\mathbf{x}-\boldsymbol{\mu}_i)-\frac{1}{2}\ln\lvert\Sigma_i\rvert+\ln P(\omega_i)$ | [13](./13_基于统计决策的概率分类方法.md) |
| 一维正态贝叶斯递推 | $\mu_N=\frac{N\sigma_0^2}{N\sigma_0^2+\sigma^2}m_N+\frac{\sigma^2}{N\sigma_0^2+\sigma^2}\mu_0$，$\frac{1}{\sigma_N^2}=\frac{N}{\sigma^2}+\frac{1}{\sigma_0^2}$ | [14](./14_概率密度函数的参数估计.md) |
| Parzen 窗估计 | $\hat{p}_N(\mathbf{x})=\dfrac{1}{N h_N^d}\sum_{i=1}^{N}\varphi\!\left(\dfrac{\mathbf{x}-\mathbf{x}_i}{h_N}\right)$ | [15](./15_概率密度函数的非参数估计.md) |
| 1-NN 渐近界 | $P^* \le P_{\text{1-NN}} \le P^*\!\left(2 - \dfrac{c}{c-1}P^*\right)$ | [15](./15_概率密度函数的非参数估计.md) |
| K-L / PCA 最优 | $\boldsymbol{\Sigma}\mathbf{u}_i=\lambda_i\mathbf{u}_i$，截断 MSE $=\sum_{i=d+1}^{D}\lambda_i$ | [17](./17_特征提取_PCA与KL变换.md) |
| FCM 目标更新 | $u_{ij}=\left[\sum_k\left(\frac{d_{ij}}{d_{kj}}\right)^{\frac{2}{m-1}}\right]^{-1}$，$v_i=\frac{\sum_j u_{ij}^m x_j}{\sum_j u_{ij}^m}$ | [18](./18_聚类分析.md) |

---

## 四、推荐复习路线

1. **证明与推导必会**：PLA 收敛性、Fisher 广义瑞利商、Logistic 交叉熵梯度、SVM 对偶与 KKT、BP 计算图、AdaBoost 训练误差上界、1-NN 错误率界、PCA/K-L 最小均方误差。
2. **手算大题必练**：2D 硬间隔 SVM 求解、ID3/C4.5/CART（含 [99](./99_课后作业与习题考点解析.md) 贷款表）、正态贝叶斯判别函数与边界、MLE 与高斯贝叶斯后验均值方差、Parzen/$k_N$、BAB 搜索树、PCA/DKLT 投影、K-Means/层次聚类/FCM 迭代。
3. **辨析与概念题**：OVR vs OVO、Bagging vs Boosting vs RF、ID3 vs C4.5 vs CART、MLE vs MAP vs BE、Parzen vs $k_N$、特征选择 vs 特征提取、PCA vs Fisher(LDA)。
