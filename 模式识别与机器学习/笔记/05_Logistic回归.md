# 第五讲：逻辑斯蒂回归（Logistic Regression）

> **来源课件**：`5-第四次课-Logistic回归yang24.pdf`（共 21 页）  
> **授课信息**：华中科技大学人工智能与自动化学院 · 杨卫东、胡静

---

## 本讲结构导览（P1, P5, P14, P16, P21）

- **5.1 逻辑斯蒂回归问题**（P2–P5）：硬分类 vs 软分类、Sigmoid 函数与性质
- **5.2 逻辑斯蒂回归损失**（P6–P14）：为何不用平方误差、含噪标签与交叉熵（附 MLE 补充推导）、交叉熵梯度推导与对比
- **5.3 逻辑斯蒂回归算法**（P14–P16）：BGD / SGD 迭代算法（附与 PLA 的对比）
- **5.4 二元分类线性模型讨论**（P16–P21）：感知器 / 线性回归 / Logistic 回归三大模型对比与损失上界

---

## 5.1 逻辑斯蒂回归问题（Logistic Regression Problem，P2–P5）

### 5.1.1 从硬分类到软分类（P2–P3）

- **感知器（硬分类，Hard binary classification，P2）**：直接输出确定标签 $\hat{y}_n = \text{sign}(\mathbf{w}^T\mathbf{x}_n) \in \{+1, -1\}$，线性可分时收敛至 $L_{in} = \sum_{n=1}^N \llbracket y_n \ne \hat{y}_n \rrbracket = 0$。
- **逻辑斯蒂回归（软分类，Soft binary classification，P3）**：目标函数不是 $\{+1, -1\}$ 而是**正类后验概率**：
  $$f(\mathbf{x}_n) = y_n' = P(+1 \mid \mathbf{x}_n) \in [0, 1]$$
  （典型应用如目标检测置信度：`person: 0.925`、`dog: 0.996` 等，P3。）若最终需要硬分类标签，只需以 $0.5$ 为阈值：
  $$\hat{y}_n = \text{sign}\big(P(+1 \mid \mathbf{x}_n) - 0.5\big) \in \{+1, -1\}$$

### 5.1.2 假设空间与 Sigmoid 函数（P4–P5）

先计算增广输入的线性加权得分 $s = \mathbf{w}^T\mathbf{x} = \sum_{i=0}^{d} w_i x_i \in (-\infty, +\infty)$，再通过 **Logistic / Sigmoid 函数** $\theta(\cdot)$ 将实数得分压缩映射到 $(0, 1)$ 区间：

$$h(\mathbf{x}) = \theta(\mathbf{w}^T\mathbf{x}) = \frac{e^{\mathbf{w}^T\mathbf{x}}}{1 + e^{\mathbf{w}^T\mathbf{x}}} = \frac{1}{1 + \exp(-\mathbf{w}^T\mathbf{x})}$$

#### Sigmoid 函数 $\theta(s) = \dfrac{1}{1 + e^{-s}}$ 的核心性质（P4 slide 8，含补充常用导数性质）

1. **值域与关键点**：$\theta(-\infty) = 0$，$\theta(0) = \dfrac{1}{2}$，$\theta(+\infty) = 1$（值域 $(0,1)$）；
2. **平滑（Smooth）且严格单调递增（Monotonic）**：克服了 $\text{sign}(\cdot)$ 在 $s=0$ 处不连续不可微的缺陷；
3. **中心对称性**（非常重要！）：
   $$1 - \theta(s) = 1 - \frac{1}{1+e^{-s}} = \frac{e^{-s}}{1+e^{-s}} = \frac{1}{1+e^{s}} = \theta(-s)$$
   该性质保证 $P(y=-1 \mid \mathbf{x}) = 1 - P(y=+1 \mid \mathbf{x}) = \theta(-\mathbf{w}^T\mathbf{x})$，可与正类合并写作 $P(y \mid \mathbf{x}) = \theta(y\mathbf{w}^T\mathbf{x})$！
4. **导数自表达性**（求梯度利器）：
   $$\theta'(s) = \frac{d}{ds}(1+e^{-s})^{-1} = \frac{e^{-s}}{(1+e^{-s})^2} = \frac{1}{1+e^{-s}} \cdot \frac{e^{-s}}{1+e^{-s}} = \theta(s)\big(1 - \theta(s)\big) = \theta(s)\theta(-s)$$
   导数最大值为 $\theta'(0) = \dfrac{1}{4}$；当 $|s|$ 很大时 $\theta'(s) \to 0$（**两侧饱和区梯度消失**）。

> [!NOTE]
> 名称叫“回归”，但实际常用于**分类**——因为它回归的是连续的**正类概率值** $P(+1 \mid \mathbf{x}) \in [0, 1]$，随后可用阈值（默认 $0.5$，即 $\mathbf{w}^T\mathbf{x}=0$）完成二分类。

---

## 5.2 逻辑斯蒂回归损失（Logistic Regression Loss，P6–P14）

### 5.2.1 逻辑斯蒂回归可以用平方误差吗？（P6–P7）

若仿照线性回归直接套用平方损失 $L_{in}(\mathbf{w}) = \big(\theta(\mathbf{w}^T\mathbf{x}) - y'\big)^2$（其中 $y'=1$ 对应 $y=+1$，$y'=0$ 对应 $y=-1$）：

利用对称性 $\theta(s)-0 = 1-\theta(-s)$，两种类别可统一写成（P7 slide 14）：

$$L_{in}(\mathbf{w}, \mathbf{x}, y) = \big(\theta(y\mathbf{w}^T\mathbf{x}) - 1\big)^2$$

*核验*：$y=+1$ 时为 $(\theta(\mathbf{w}^T\mathbf{x})-1)^2$；$y=-1$ 时为 $(\theta(-\mathbf{w}^T\mathbf{x})-1)^2 = (-\theta(\mathbf{w}^T\mathbf{x}))^2 = (\theta(\mathbf{w}^T\mathbf{x})-0)^2$，完全一致！

对 $w_i$ 求偏导（链式法则）：

$$\frac{\partial L_{in}(\mathbf{w}, \mathbf{x}, y)}{\partial w_i} = 2\big(\theta(y\mathbf{w}^T\mathbf{x}) - 1\big)\underbrace{\theta(y\mathbf{w}^T\mathbf{x})\big(1 - \theta(y\mathbf{w}^T\mathbf{x})\big)}_{\partial\theta(z)/\partial z} y x_i$$

**致命缺陷（梯度消失 ＋ 非凸，P7 slide 14 & P12 slide 25）**：
1. 当 $y\mathbf{w}^T\mathbf{x} \gg 0$（预测很正确）：$\theta \to 1 \implies \theta - 1 \to 0,\ 1-\theta \to 0 \implies \nabla L_{in} \approx \mathbf{0}$（符合预期，不用再调）；
2. **当 $y\mathbf{w}^T\mathbf{x} \ll 0$（预测完全错、错得离谱！）**：$\theta \to 0 \implies \mathbf{\theta(y\mathbf{w}^T\mathbf{x}) \to 0} \implies \nabla L_{in} \approx \mathbf{0}$！  
   由于 Sigmoid 左侧饱和区导数趋近于 0，此时**误差极大（接近 1）但梯度几乎为 0，参数几乎不动**！
3. 损失曲面**非凸**，存在平坦高原与局部极小点（见 P12 slide 25 3D 对比图），极难用梯度下降优化。

### 5.2.2 含噪标签视角与交叉熵损失（P8–P11）

理想训练样本应直接给出概率 $y_n' = P(+1 \mid \mathbf{x}_n)$（如 $0.9, 0.2, 0.6$），但实际训练集只给二值采样标签 $y_n \in \{+1, -1\}$（P8 slide 15）。

#### 视角一：课件的信息论交叉熵推导（P9 slide 18）

两个离散分布 $p(x)$ 与 $q(x)$ 的**交叉熵（Cross-Entropy）**定义为：

$$H(p, q) = -\sum_{x} p(x) \ln q(x)$$

对于单个二分类样本 $\mathbf{x}_n$，令真实分布 $p$ 为 $p(1) = f(\mathbf{x}_n),\ p(0) = 1 - f(\mathbf{x}_n)$，模型预测分布 $q$ 为 $q(1) = h(\mathbf{x}_n) = \theta(\mathbf{w}^T\mathbf{x}_n),\ q(0) = 1 - \theta(\mathbf{w}^T\mathbf{x}_n)$，则总体交叉熵为：

$$H(p, q) = \sum_{n=1}^{N} -\Big[f(\mathbf{x}_n)\ln\theta(\mathbf{w}^T\mathbf{x}_n) + \big(1 - f(\mathbf{x}_n)\big)\ln\big(1 - \theta(\mathbf{w}^T\mathbf{x}_n)\big)\Big]$$

> [!WARNING]
> **原课件笔误勘误（P9 slide 18）**：  
> 课件原式印为 `-[f(x_n)ln\theta(x_n) + (1-f(x_n))ln(1 - ln\theta(x_n))]`：  
> 1. 括号内**多印了一个 `ln`**，应为 $\ln\big(1 - \theta(\mathbf{w}^T\mathbf{x}_n)\big)$ 而非 $\ln(1 - \ln\theta)$；  
> 2. 课件简写 $\theta(\mathbf{x}_n)$，规范记法为 $\theta(\mathbf{w}^T\mathbf{x}_n)$。

代入实际硬标签（$y_n=+1 \iff f(\mathbf{x}_n)=1$；$y_n=-1 \iff f(\mathbf{x}_n)=0$）：
- 当 $y_n = +1$：单样本损失 $= -\ln\theta(\mathbf{w}^T\mathbf{x}_n) = -\ln\theta(y_n\mathbf{w}^T\mathbf{x}_n)$；
- 当 $y_n = -1$：单样本损失 $= -\ln\big(1 - \theta(\mathbf{w}^T\mathbf{x}_n)\big) = -\ln\theta(-\mathbf{w}^T\mathbf{x}_n) = -\ln\theta(y_n\mathbf{w}^T\mathbf{x}_n)$。

两者统一写为**交叉熵损失（Cross-Entropy Loss，P8–P11）**：

$$L_{in}(\mathbf{w}) = \frac{1}{N}\sum_{n=1}^{N} -\ln\theta(y_n\mathbf{w}^T\mathbf{x}_n) = \frac{1}{N}\sum_{n=1}^{N} \ln\!\big(1 + \exp(-y_n\mathbf{w}^T\mathbf{x}_n)\big)$$

令 $s_n = \mathbf{w}^T\mathbf{x}_n$，则单样本交叉熵损失可简记为 $L_{ce}(s, y) = \ln\big(1 + \exp(-ys)\big)$。

#### 视角二：补充推导——最大似然估计（MLE）

> *说明：原课件从交叉熵切入，未展开显式似然连乘；以下补充考试高频的 MLE 推导，两者结果完全等价。*

假设训练样本独立同分布（i.i.d.），且模型给出条件概率：

$$P(y_n \mid \mathbf{x}_n; \mathbf{w}) = \begin{cases} \theta(\mathbf{w}^T\mathbf{x}_n), & y_n = +1 \\ 1 - \theta(\mathbf{w}^T\mathbf{x}_n) = \theta(-\mathbf{w}^T\mathbf{x}_n), & y_n = -1 \end{cases} = \theta(y_n\mathbf{w}^T\mathbf{x}_n)$$

构造参数 $\mathbf{w}$ 的**似然函数（Likelihood）**：

$$\mathcal{L}(\mathbf{w}) = \prod_{n=1}^{N} P(y_n \mid \mathbf{x}_n; \mathbf{w}) = \prod_{n=1}^{N} \theta(y_n\mathbf{w}^T\mathbf{x}_n)$$

最大化 $\mathcal{L}(\mathbf{w})$ 等价于最大化其对数均值 $\frac{1}{N}\ln\mathcal{L}(\mathbf{w})$，进而等价于**最小化负对数似然（Negative Log-Likelihood, NLL）**：

$$\mathbf{w}^* = \arg\max_{\mathbf{w}} \mathcal{L}(\mathbf{w}) = \arg\min_{\mathbf{w}} \left(-\frac{1}{N}\sum_{n=1}^{N}\ln\theta(y_n\mathbf{w}^T\mathbf{x}_n)\right) = \arg\min_{\mathbf{w}} \frac{1}{N}\sum_{n=1}^{N}\ln\!\big(1 + \exp(-y_n\mathbf{w}^T\mathbf{x}_n)\big)$$

可见：**Logistic 回归中最大化伯努利似然（MLE） $\Longleftrightarrow$ 最小化二元交叉熵损失！**

### 5.2.3 交叉熵损失的梯度推导与凸性验证（P12, P14–P15）

对单样本交叉熵损失 $\ell(\mathbf{w}, \mathbf{x}, y) = \ln\!\big(1 + \exp(-y\mathbf{w}^T\mathbf{x})\big)$，利用链式法则逐分量求偏导（P12 slide 24）：

$$\begin{aligned}
\frac{\partial \ell(\mathbf{w}, \mathbf{x}, y)}{\partial w_i}
&= \frac{1}{1 + \exp(-y\mathbf{w}^T\mathbf{x})} \cdot \exp(-y\mathbf{w}^T\mathbf{x}) \cdot \frac{\partial(-y\mathbf{w}^T\mathbf{x})}{\partial w_i} \\
&= \underbrace{\frac{\exp(-y\mathbf{w}^T\mathbf{x})}{1 + \exp(-y\mathbf{w}^T\mathbf{x})}}_{\displaystyle\frac{1}{1 + \exp(y\mathbf{w}^T\mathbf{x})}\ =\ \theta(-y\mathbf{w}^T\mathbf{x})} (-y x_i) \\
&= \theta(-y\mathbf{w}^T\mathbf{x})\,(-y x_i)
\end{aligned}$$

写成向量梯度形式：

$$\nabla_{\mathbf{w}} \ell(\mathbf{w}, \mathbf{x}, y) = \theta(-y\mathbf{w}^T\mathbf{x})\,(-y\mathbf{x})$$

对整个训练集求平均（P15 slide 30）：

$$\nabla_{\mathbf{w}} L_{in}(\mathbf{w}) = \frac{1}{N}\sum_{n=1}^{N} \theta(-y_n\mathbf{w}^T\mathbf{x}_n)\,(-y_n\mathbf{x}_n)$$

> [!TIP]
> **补充：用海森矩阵证明交叉熵损失是凸函数**  
> 对 $\nabla_{\mathbf{w}}\ell = \theta(-y\mathbf{w}^T\mathbf{x})(-y\mathbf{x})$ 再求一次导（用 $\theta'(z)=\theta(z)(1-\theta(z))$ 及 $y^2=1$）：
> $$\nabla_{\mathbf{w}}^2 \ell = \theta(-y\mathbf{w}^T\mathbf{x})\theta(y\mathbf{w}^T\mathbf{x})\, y^2 \mathbf{x}\mathbf{x}^T = \theta(y\mathbf{w}^T\mathbf{x})\big(1-\theta(y\mathbf{w}^T\mathbf{x})\big)\mathbf{x}\mathbf{x}^T$$
> 因 $\theta(1-\theta) > 0$ 且外积 $\mathbf{x}\mathbf{x}^T \succeq 0$，故 $\nabla^2 L_{in}(\mathbf{w}) = \frac{1}{N}\sum_n \nabla^2\ell_n \succeq 0$ 恒半正定！因此 **$L_{in}(\mathbf{w})$ 是连续、平滑的凸函数**——无局部极小陷阱！

### 5.2.4 交叉熵损失 vs 平方损失梯度对比（P12 slide 25）

| 损失函数 | 梯度表达式 | 当预测很对 ($y\mathbf{w}^T\mathbf{x}\gg 0$) | 当预测很错 ($y\mathbf{w}^T\mathbf{x}\ll 0$) | 凸性 |
| :--- | :--- | :--- | :--- | :---: |
| **平方损失** | $2(\theta(y\mathbf{w}^T\mathbf{x})-1)\theta(1-\theta)y\mathbf{x}$ | $\nabla \to \mathbf{0}$ | **$\nabla \to \mathbf{0}$（梯度消失，卡住！）** | 非凸 |
| **交叉熵损失** | $\theta(-y\mathbf{w}^T\mathbf{x})(-y\mathbf{x})$ | $\theta(-y\mathbf{w}^T\mathbf{x})\to 0 \implies \nabla\to\mathbf{0}$ | **$\theta(-y\mathbf{w}^T\mathbf{x})\to 1 \implies \nabla\to -y\mathbf{x}$（梯度强劲！）** | **凸函数** |

*几何直觉（P12 slide 25 的 3D 地形图）*：交叉熵像一个平滑的“碗/斜坡”，越远离正确区域坡度越稳健（趋近线性斜率），梯度下降能迅速纠偏；平方损失则像“中间陡、两边扁平的 S 形台阶”，一旦初始化落到错误一侧的平台上，梯度近乎为零难以启动。

> *注*：P13（slides 26–27）再次回顾了第三讲的梯度下降四大问题（学习率 $\eta$、梯度为 0 是否最优、batch 大小、损失函数影响），作为引子过渡到 §5.3。

---

## 5.3 逻辑斯蒂回归算法（Logistic Regression Algorithm，P14–P16）

因 $\nabla L_{in}(\mathbf{w}) = \mathbf{0}$ 是非线性超越方程，**没有闭式解析解**；好在 $L_{in}(\mathbf{w})$ 是平滑凸函数，可直接采用**梯度下降法**求全局最优！

### 5.3.1 批量梯度下降（BGD / Full-batch GD，P15 slide 31）

1. 初始化增广权向量 $\mathbf{w}_0$；
2. **for** $t = 0, 1, 2, \dots$：
   - ① 计算全量梯度：
     $$\nabla L_{in}(\mathbf{w}_t) = \frac{1}{N}\sum_{n=1}^{N} \theta(-y_n\mathbf{w}_t^T\mathbf{x}_n)\,(-y_n\mathbf{x}_n)$$
   - ② 更新权向量：
     $$\mathbf{w}_{t+1} \leftarrow \mathbf{w}_t - \eta \nabla L_{in}(\mathbf{w}_t) = \mathbf{w}_t + \frac{\eta}{N}\sum_{n=1}^{N} \theta(-y_n\mathbf{w}_t^T\mathbf{x}_n)\,(y_n\mathbf{x}_n)$$
3. ……直到 $\nabla L_{in}(\mathbf{w}) = \mathbf{0}$（或梯度足够小 / 迭代足够多次数），返回 $\mathbf{w}_{t+1}$ 作为学到的 $g$。

### 5.3.2 随机梯度下降（Mini-batch SGD / SGD，P16 slide 32）

每次仅抽取一个批量大小 $B$（纯 SGD 时 $B=1$）的样本子集计算梯度并更新：

$$\nabla L_{in}(\mathbf{w}_t) = \frac{1}{B}\sum_{n=1}^{B} \theta(-y_n\mathbf{w}_t^T\mathbf{x}_n)\,(-y_n\mathbf{x}_n), \qquad \mathbf{w}_{t+1} \leftarrow \mathbf{w}_t - \eta \nabla L_{in}(\mathbf{w}_t)$$

> [!WARNING]
> **原课件排版小瑕疵（P15 slide 31 & P16 slide 32）**：这两页左上角小节标题误留为 `3.2 线性回归算法`（复制模板未改），实际内容为 **5.3 逻辑斯蒂回归算法**。此外 P16 slide 32 的求和索引应理解为当前随机抽取的批量 $\mathcal{B}_t$（共 $B$ 个样本）。

### 5.3.3 深度联系：Logistic 回归 SGD vs 感知器 PLA

将纯 SGD（$B=1$）的更新式与 PLA 并排对比，可见**惊人的结构相似性**：

$$\begin{aligned}
\text{Logistic SGD:}\quad & \mathbf{w}_{t+1} = \mathbf{w}_t + \eta \cdot \underbrace{\theta(-y_n\mathbf{w}_t^T\mathbf{x}_n)}_{\in\ (0,1)\text{，软权重}} \cdot y_n\mathbf{x}_n \\
\text{PLA:}\quad & \mathbf{w}_{t+1} = \mathbf{w}_t + 1 \cdot \underbrace{\llbracket \text{sign}(\mathbf{w}_t^T\mathbf{x}_n) \ne y_n \rrbracket}_{\in\ \{0,1\}\text{，硬开关}} \cdot y_n\mathbf{x}_n
\end{aligned}$$

- **Logistic 回归本质上是“平滑版 / 软更新版的 PLA”**：
  - 当样本**严重错分**（$y_n\mathbf{w}_t^T\mathbf{x}_n \ll 0$）时，$\theta(-y_n\mathbf{w}_t^T\mathbf{x}_n) \approx 1$，几乎等价于步长为 $\eta$ 的 PLA 修正；
  - 当样本**已高置信分对**（$y_n\mathbf{w}_t^T\mathbf{x}_n \gg 0$）时，$\theta(-y_n\mathbf{w}_t^T\mathbf{x}_n) \approx 0$，只做极微小微调（区别于 PLA 完全不更新）。
- **注意边界行为**：若数据集**严格线性可分**，交叉熵损失没有严格有限的最小值——为了让 $\theta(y_n\mathbf{w}^T\mathbf{x}_n) \to 1$，梯度下降会推动 $\|\mathbf{w}\| \to +\infty$，因此工程上必须设置最大迭代次数、梯度阈值或加 $L_2$ 正则项。

---

## 5.4 二元分类线性模型讨论（P16–P21）

### 5.4.1 三种线性模型全景对比（P17 slide 34–35 & P20 slide 41）

统一记线性得分 $s = \mathbf{w}^T\mathbf{x}$，二元标签 $y \in \{+1, -1\}$：

| 模型 | 假设函数 $h(\mathbf{x})$ | 单样本损失 $L(s, y)$ | 总体损失 $L_{in}(\mathbf{w})$ | 凸性与优化 | 求解方法 |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **线性分类（感知器）** | $\text{sign}(s)$ | $L_{0/1}(s,y) = \llbracket \text{sign}(ys) \ne 1 \rrbracket$ | $\displaystyle\sum_{n=1}^{N}\llbracket y_n \ne \hat{y}_n \rrbracket$ | 非凸、不连续；不可分时 **NP 难** | 线性可分用 **PLA**；不可分用 **Pocket** |
| **线性回归** | $s$ | $L_{sqr}(s,y) = (s-y)^2 = (ys-1)^2$ | $\dfrac{1}{N}\displaystyle\sum_{n=1}^{N}(\mathbf{w}^T\mathbf{x}_n - y_n)^2$ | **凸函数**、最易优化 | **闭式解析解** $\mathbf{w}^*=\mathbf{X}^\dagger Y$（或 GD） |
| **逻辑斯蒂回归** | $\theta(s)$ | $L_{ce}(s,y) = \ln(1 + e^{-ys})$ | $\dfrac{1}{N}\displaystyle\sum_{n=1}^{N}\ln(1 + e^{-y_n\mathbf{w}^T\mathbf{x}_n})$ | **凸函数**、平滑易优化 | **GD / SGD**（无解析解） |

> *验算 $L_{sqr}$*：因 $y \in \{+1, -1\} \implies y^2 = 1$，故 $(s - y)^2 = \big(y(s-y)\big)^2 = (ys - y^2)^2 = (ys - 1)^2$。

### 5.4.2 损失函数曲线与 0-1 误差上界关系（P18–P20）

以**带符号间隔 $z = ys$** 为横轴对比四种损失（$z > 0$ 表示分类正确，$z \le 0$ 表示分类错误）：

1. **0-1 损失**：$L_{0/1}(s, y) = \llbracket \text{sign}(ys) \ne 1 \rrbracket$（$z \le 0$ 时为 $1$，$z > 0$ 时为 $0$，阶跃函数）
2. **平方损失**：$L_{sqr}(s, y) = (ys - 1)^2$（以 $z=1$ 为顶点的抛物线，$z=0$ 时为 $1$）
3. **交叉熵损失**：$L_{ce}(s, y) = \ln\big(1 + \exp(-ys)\big)$（$z=0$ 时为 $\mathbf{\ln 2 \approx 0.693}$；$z \to +\infty$ 时趋近 $0$；$z \to -\infty$ 时渐近于 $-z$）
4. **缩放交叉熵损失（Scaled CE，P19 slide 39）**：
   $$L_{sce}(s, y) = \log_2\!\big(1 + \exp(-ys)\big) = \frac{1}{\ln 2}\, L_{ce}(s, y)$$
   （在 $z = 0$ 处恰满足 $\log_2(1 + 1) = \log_2 2 = 1$！）

```mermaid
flowchart LR
    M["目标: 最小化 L_0/1 (NP难)"] --> S["使用凸替代损失作为上界"]
    S --> A["L_0/1 <= L_sqr (易求闭式解, 但 |ys| 大时太松)"]
    S --> B["L_0/1 <= L_sce = (1/ln2) L_ce (平滑凸, 但 ys << 0 时太松)"]
```

#### 严格上界不等式（P20 slide 40 核验）

$$\begin{aligned}
L_{0/1}(s, y) &\le L_{sqr}(s, y) = (ys - 1)^2 & &\forall\, s, y \quad (\text{成立！}) \\
L_{0/1}(s, y) &\le L_{sce}(s, y) = \log_2(1 + e^{-ys}) = \frac{1}{\ln 2} L_{ce}(s, y) & &\forall\, s, y \quad (\text{成立！})
\end{aligned}$$

> [!WARNING]
> **原课件重要数学错误勘误（P20 slide 40）**：  
> 课件 P20 右侧同时列出了三条不等式：`L_0/1 ≤ L_sqr`、`L_0/1 ≤ L_sce` 以及 **`L_0/1 ≤ L_ce`**。  
> **第三条 $L_{0/1}(s,y) \le L_{ce}(s,y)$ 并不恒成立！**  
> - 当 $ys = 0$ 时，$L_{0/1} = 1$，而 $L_{ce} = \ln(1+1) = \ln 2 \approx 0.693 < 1$！  
> - 具体反例区间：$\ln(1+e^{-ys}) < 1 \iff e^{-ys} < e - 1 \iff -\ln(e-1) < ys \le 0$（即 $ys \in (-0.5413,\ 0]$），课件 P19 slide 38 的曲线图中也可直观看到蓝色 `ce` 曲线在 $ys \in (-0.54, 0]$ 一段位于 $L_{0/1}=1$ 台阶**下方**！  
> - 正是为此才引入了 **Scaled CE**：$L_{sce} = \frac{1}{\ln 2} L_{ce} = \log_2(1+e^{-ys})$，它才对所有 $(s,y)$ 严格满足 **$L_{0/1} \le L_{sce}$**（故对经验误差有 $E_{in}^{0/1} \le \frac{1}{\ln 2} E_{in}^{ce}$，最小化 $L_{ce}$ 仍能有效压低 $L_{0/1}$）。

### 5.4.3 如何将线性回归 / Logistic 回归用于二分类及各自短板（P20 slide 41）

**通用流程**：
1. 在标签为 $\{+1, -1\}$ 的训练集 $\mathcal{D}$ 上运行线性回归或 Logistic 回归，得到 $\mathbf{w}^*$；
2. 预测时取符号输出：$g(\mathbf{x}) = \text{sign}(\mathbf{w}^{*T}\mathbf{x})$。

| 方法 | 优点 | 不足 |
| :--- | :--- | :--- |
| **感知器（PLA / Pocket）** | 线性可分时收敛有理论保障（$T \le R^2/\rho^2$） | 线性不可分时为 NP 难问题，只能靠 Pocket 近似；无概率输出 |
| **线性回归** | 凸函数、最易优化、**有闭式解析解**（可作 PLA/LR 的好初值） | 当 **$\lvert ys \rvert$ 很大时**（尤其 $ys \gg 1$ 已分对很远的点），$L_{0/1}$ 的上界过于宽松，受离群点牵引大 |
| **逻辑斯蒂回归** | **凸函数**、平滑易优化、可输出校准后的**概率值** | 当 **$ys \ll 0$ 时**（严重错分的噪声/离群点），$L_{ce}\approx -ys$ 线性发散，$L_{0/1}$ 的上界过于宽松 |

---

## 本章复习要点与自测

### 核心要点速记
1. **Sigmoid 四大性质**：$\theta(s) = \frac{1}{1+e^{-s}}$；$\theta(0)=\frac{1}{2}$；$1-\theta(s) = \theta(-s)$；$\theta'(s) = \theta(s)(1-\theta(s))$。
2. **为什么不用平方误差**：$L=(\theta(y\mathbf{w}^T\mathbf{x})-1)^2$ 非凸，且当 $y\mathbf{w}^T\mathbf{x}\ll 0$（错得很离谱）时 $\theta'(z)\to 0$ 导致**梯度消失**。
3. **交叉熵与梯度**：$L_{in}(\mathbf{w}) = \frac{1}{N}\sum_{n=1}^N \ln(1+e^{-y_n\mathbf{w}^T\mathbf{x}_n})$（等价于伯努利 NLL）；$\nabla L_{in} = \frac{1}{N}\sum_{n=1}^N \theta(-y_n\mathbf{w}^T\mathbf{x}_n)(-y_n\mathbf{x}_n)$，平滑且凸。
4. **三大损失上界对比**：$L_{0/1} \le L_{sqr}$ 恒成立；$L_{0/1} \le L_{sce} = \frac{1}{\ln 2}L_{ce} = \log_2(1+e^{-ys})$ 恒成立；但 **$L_{0/1} \le L_{ce}$ 在 $(-0.5413, 0]$ 上不成立**！

### 自测题与参考解答

**Q1. 证明：当 $y \in \{+1, -1\}$ 时，Logistic 回归的伯努利最大似然估计等价于最小化交叉熵损失 $L_{in}(\mathbf{w}) = \frac{1}{N}\sum_{n=1}^N \ln(1+e^{-y_n\mathbf{w}^T\mathbf{x}_n})$。**  
**参考解答**：由 $1 - \theta(s) = \frac{e^{-s}}{1+e^{-s}} = \frac{1}{1+e^s} = \theta(-s)$，无论 $y=+1$ 或 $y=-1$，均满足 $P(y \mid \mathbf{x};\mathbf{w}) = \theta(y\mathbf{w}^T\mathbf{x})$。i.i.d. 假设下似然函数为 $\mathcal{L}(\mathbf{w}) = \prod_{n=1}^N \theta(y_n\mathbf{w}^T\mathbf{x}_n)$。取负对数并除以 $N$（单调递减变换，最大值变最小值）：
$$-\frac{1}{N}\ln\mathcal{L}(\mathbf{w}) = \frac{1}{N}\sum_{n=1}^N -\ln\frac{1}{1+\exp(-y_n\mathbf{w}^T\mathbf{x}_n)} = \frac{1}{N}\sum_{n=1}^N \ln\big(1+\exp(-y_n\mathbf{w}^T\mathbf{x}_n)\big) = L_{in}(\mathbf{w})$$
证毕。

**Q2. 如果某样本的标签为 $y = +1$，当前模型线性得分 $\mathbf{w}^T\mathbf{x} = -10$（严重错分）。分别估算该样本在“平方误差”和“交叉熵”下的单样本损失值及梯度缩放系数（不含 $-y\mathbf{x}$）。**  
**参考解答**：因 $y\mathbf{w}^T\mathbf{x} = -10$，$\theta(-10) = \frac{1}{1+e^{10}} \approx 4.54 \times 10^{-5}$。
- **平方误差**：$L_{sqr} = (\theta(-10)-1)^2 \approx 0.9999$（几乎满分错），梯度系数为 $|2(\theta-1)\theta(1-\theta)| \approx 2 \times 1 \times 4.54\times 10^{-5} \approx \mathbf{9.08\times 10^{-5}}$（几乎为 **0**，严重梯度消失！）。
- **交叉熵**：$L_{ce} = \ln(1+e^{10}) \approx 10.00005$，梯度系数为 $\theta(+10) = \frac{1}{1+e^{-10}} \approx \mathbf{0.99995}$（接近 **1**，纠偏动力非常强劲！）。

**Q3. 比较 Logistic 回归单样本 SGD 与 PLA 更新公式，并解释为何线性可分数据上 Logistic 回归往往需要正则化或早停？**  
**参考解答**：Logistic SGD：$\mathbf{w}_{t+1} = \mathbf{w}_t + \eta\theta(-y_n\mathbf{w}_t^T\mathbf{x}_n)y_n\mathbf{x}_n$；PLA：$\mathbf{w}_{t+1} = \mathbf{w}_t + \llbracket \text{sign}(\mathbf{w}_t^T\mathbf{x}_n)\ne y_n \rrbracket y_n\mathbf{x}_n$。前者用平滑的 $(0,1)$ 软权重取代了 $\{0,1\}$ 硬指示函数。在线性可分数据上，存在 $\mathbf{w}_f$ 使所有 $y_n\mathbf{w}_f^T\mathbf{x}_n > 0$；此时若取 $\mathbf{w} = c\mathbf{w}_f$ 并令 $c \to +\infty$，则每项 $\ln(1+e^{-cy_n\mathbf{w}_f^T\mathbf{x}_n}) \to 0$，即最优解在无穷远处（$\|\mathbf{w}\|\to\infty$），因此必须靠早停、最大迭代数或 $L_2$ 正则项约束权重范数。

**Q4. 在 $y \in \{+1,-1\}$ 的二元分类中，是否对所有 $(s,y)$ 都有 $L_{0/1}(s,y) \le \ln(1+e^{-ys})$？如果不是，请举出具体反例并给出正确上界。**  
**参考解答**：**不是**。反例：取 $ys = 0$，此时 $L_{0/1}(s,y) = \llbracket \text{sign}(0)\ne 1 \rrbracket = 1$，而 $L_{ce}(s,y) = \ln(1+e^0) = \ln 2 \approx 0.693 < 1$（实际上在整个区间 $ys \in (-\ln(e-1), 0] \approx (-0.5413, 0]$ 上都有 $L_{ce} < L_{0/1}$）。正确上界需乘缩放因子 $\frac{1}{\ln 2}$，即 **Scaled Cross-Entropy**：
$$L_{0/1}(s,y) \le \log_2(1 + e^{-ys}) = \frac{1}{\ln 2} L_{ce}(s,y)$$
（因 $ys \le 0$ 时 $e^{-ys} \ge 1 \implies \log_2(1+e^{-ys}) \ge \log_2 2 = 1 = L_{0/1}$；$ys > 0$ 时 $L_{sce} > 0 = L_{0/1}$。）
