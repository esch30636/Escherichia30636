# 第四讲：Fisher 线性判别（Fisher Discriminant Analysis, FDA / LDA）

> **来源课件**：`4-第四次课-Fisher线性判别yang24.pdf`（共 16 页）  
> **授课信息**：华中科技大学人工智能与自动化学院 · 杨卫东、胡静

> **常用教材记号对照**：本笔记严格遵循课件记号，括号内列出常见教材（如张学工/Duda）别名以便复习对照：
> - 类别均值：$\boldsymbol{\mu}_1,\ \boldsymbol{\mu}_{-1}$（亦常记作 $\mathbf{m}_1,\ \mathbf{m}_2$）
> - 类内散度矩阵（类内总离差阵）：$\mathbf{S}_w = \mathbf{S}_1 + \mathbf{S}_{-1}$（亦常记作 $\mathbf{S}_W$）
> - 类间散度矩阵：$\mathbf{S}_B$
> - 判别门限（阈值）：$s'$（亦常记作 $y_0$ 或 $w_0$）

---

## 本讲结构导览（P1–P2, P9, P15–P16）

- **前情回顾**：分类器设计流图与课程主线（P1–P2）
- **4.1 Fisher 线性判别动机**（P2–P8）：高维降维、投影表示、好投影 vs 坏投影
- **4.2 Fisher 线性判别分析**（P9–P15）：广义瑞利商目标函数、$\mathbf{S}_B$ 与 $\mathbf{S}_w$、拉格朗日乘子法推导 $\mathbf{S}_B\mathbf{w}=\lambda\mathbf{S}_w\mathbf{w}$ 与 $\mathbf{w}^* \propto \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1-\boldsymbol{\mu}_{-1})$、判别门限 $s'$
- **4.3 Fisher 线性判别算法**（P16）：完整 8 步算法流程与总结
- **拓展补充**：多类 Fisher 线性判别（C-LDA）简介（原课件仅讲二分类）

---

## 4.1 Fisher 线性判别动机（P2–P8）

### 4.1.1 应用示例与降维思想（P3–P6）

- **应用场景（P3）**：人脸检测（*Detection*：找图里哪里有人脸）与人脸识别（*Recognition*：认出是谁）。
- **高维特征困境（P4–P6）**：一张 $100 \times 100 \times 3$ 的彩色图像就是 $30{,}000$ 维特征空间中的一个“点”；而人脸样本只占据该高维空间中相对集中的局部区域。
- **核心思想（P6）**：捕获关键判别特征，将其**压缩（线性投影）到低维空间**（二分类时压到 1 维直线）。

### 4.1.2 投影表示与好/坏投影（P6–P8）

将样本 $\mathbf{x} \in \mathbb{R}^d$ 向方向向量 $\mathbf{w} \in \mathbb{R}^d$ 投影，得到一维标量投影得分（P6–P7）：

$$s = g(\mathbf{x}) = \mathbf{w}^T \mathbf{x} = \|\mathbf{x}\|\,\|\mathbf{w}\|\cos\theta$$

（严格的正交投影坐标长度为 $r = \dfrac{\mathbf{w}^T\mathbf{x}}{\|\mathbf{w}\|} = \|\mathbf{x}\|\cos\theta$；因为缩放 $\|\mathbf{w}\|$ 不改变投影点相对次序与可分性，故重点在于寻找**最优投影方向** $\mathbf{w}$。）

**直观对比（P6–P7）**：
- **坏的投影（Poor Projection）**：虽然可能拉开两类均值，但两类点在投影轴上**严重交叠**（类内发散太大）。
- **好的投影（Good Projection）**：投影后**两类中心尽可能远离**（类间散布大），同时**同一类内部尽可能聚拢**（类内散布小），使一维轴上两类清晰分离。

**Fisher 线性判别的三大目标（P8）**：
1. 在尽可能保留类别可区分性的前提下实现**降维**；
2. 找到让类别**最好区分**的投影方向 $\mathbf{w}^*$；
3. **同时考虑**类内散布（*within-class scatter*）和类间散布（*between-class scatter*）。

> [!NOTE]
> **课件页面提示（P9 slide 18）**：原课件 P9 下半页误留了一张第三讲的过渡页（`3.1 线性回归问题`），与 Fisher 判别推导无关，复习时跳过即可。

---

## 4.2 Fisher 线性判别分析（二分类，P9–P15）

### 4.2.1 基本符号与统计量（P10）

设样本 $\mathbf{x} \in \mathbb{R}^d$，二分类类别集合 $\mathcal{C} = \{+1, -1\}$，投影结果 $s = \mathbf{w}^T\mathbf{x} \in \mathbb{R}$，第 $c$ 类有 $N_c$ 个样本。

- **第 $c$ 类样本均值（Mean）**：
  $$\boldsymbol{\mu}_c = E[\mathbf{x} \mid y = c] = \frac{1}{N_c}\sum_{n=1}^{N_c} [\mathbf{x}_n \mid y_n = c] \in \mathbb{R}^d$$
- **第 $c$ 类类内散度矩阵 / 离差阵（Scatter Matrix）**（课件写作 $\boldsymbol{\Sigma}_c$）：
  $$\mathbf{S}_c = \sum_{n=1}^{N_c} \big[(\mathbf{x}_n - \boldsymbol{\mu}_c)(\mathbf{x}_n - \boldsymbol{\mu}_c)^T \mid y_n = c\big] \in \mathbb{R}^{d \times d}$$

> [!WARNING]
> **原课件重要概念与公式勘误（P10 slide 19 & P16 slide 32）**：  
> 课件将 $\boldsymbol{\Sigma}_c$ 称为“第 $c$ 个类别的协方差”，并写出：
> $$\boldsymbol{\Sigma}_c = E\big[(\mathbf{x}-\boldsymbol{\mu}_c)(\mathbf{x}-\boldsymbol{\mu}_c)^T \mid y=c\big] = \sum_{n=1}^{N_c}\big[(\mathbf{x}_n-\boldsymbol{\mu}_c)(\mathbf{x}_n-\boldsymbol{\mu}_c)^T \mid y=c\big]$$
> **此处漏掉了 $\dfrac{1}{N_c}$ 因子！** 严格来说：
> - **样本协方差矩阵**应除以样本数：$\hat{\boldsymbol{\Sigma}}_c = \dfrac{1}{N_c}\displaystyle\sum_{\mathbf{x}_n \in \mathcal{D}_c} (\mathbf{x}_n - \boldsymbol{\mu}_c)(\mathbf{x}_n - \boldsymbol{\mu}_c)^T$（无偏估计除以 $N_c - 1$）；
> - **类内离差阵（散度矩阵）**才是不除 $N_c$ 的求和：$\mathbf{S}_c = \displaystyle\sum_{\mathbf{x}_n \in \mathcal{D}_c} (\mathbf{x}_n - \boldsymbol{\mu}_c)(\mathbf{x}_n - \boldsymbol{\mu}_c)^T = N_c \hat{\boldsymbol{\Sigma}}_c$。  
> 课件在 P13 slide 26 写 $\mathbf{S}_w = \boldsymbol{\Sigma}_1 + \boldsymbol{\Sigma}_{-1} = \mathbf{S}_1 + \mathbf{S}_2$ 并在 P16 称其为“类内总离差阵”，说明**算法实际采用的是散度矩阵之和 $\mathbf{S}_w = \mathbf{S}_1 + \mathbf{S}_{-1}$**（经典 Fisher LDA 定义）。  
> *补充说明*：当两类样本量相等（$N_1 = N_{-1}$）时，用 $\mathbf{S}_1 + \mathbf{S}_{-1}$ 与用 $\hat{\boldsymbol{\Sigma}}_1 + \hat{\boldsymbol{\Sigma}}_{-1}$ 只差常数倍，求得的最佳投影**方向完全相同**；但若 $N_1 \ne N_{-1}$，两者结果方向会略有差异（使用 $\mathbf{S}_w = \mathbf{S}_1 + \mathbf{S}_{-1}$ 相当于按类样本数加权）。

### 4.2.2 目标函数：广义瑞利商（Generalized Rayleigh Quotient，P10–P13）

直观目标：**最大化“类间散布 / 类内散布”**（P10 slide 20）：

$$J(\mathbf{w}) = \frac{\text{between-class scatter}}{\text{within-class scatter}} = \frac{\big(E[s \mid y=1] - E[s \mid y=-1]\big)^2}{\operatorname{var}[s \mid y=1] + \operatorname{var}[s \mid y=-1]}$$

$$\mathbf{w}^* = \arg\max_{\mathbf{w}} J(\mathbf{w})$$

#### 1. 分子（类间散度）化简（P11 slide 21）

利用期望的线性性质，注意 $\mathbf{w}^T(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})$ 为标量，其平方等于自身乘以自身转置：

$$\begin{aligned}
\big(E[s \mid y=1] - E[s \mid y=-1]\big)^2
&= \big(E[\mathbf{w}^T\mathbf{x} \mid y=1] - E[\mathbf{w}^T\mathbf{x} \mid y=-1]\big)^2 \\
&= \Big(\mathbf{w}^T \big(E[\mathbf{x} \mid y=1] - E[\mathbf{x} \mid y=-1]\big)\Big)^2 \\
&= \big(\mathbf{w}^T(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})\big)^2 \\
&= \mathbf{w}^T \underbrace{(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})^T}_{\mathbf{S}_B} \mathbf{w} = \mathbf{w}^T \mathbf{S}_B \mathbf{w}
\end{aligned}$$

定义**类间散度矩阵（Between-class Scatter Matrix）**：

$$\mathbf{S}_B = (\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})^T \in \mathbb{R}^{d \times d}$$

- **性质**：$\mathbf{S}_B$ 对称半正定，且由于是单个列向量与自身转置的外积，**秩至多为 1**（当 $\boldsymbol{\mu}_1 \ne \boldsymbol{\mu}_{-1}$ 时 $\text{rank}(\mathbf{S}_B) = 1$）。

#### 2. 分母（类内散度）化简（P11 slide 22）

对任意类别 $c \in \{1, -1\}$：

$$\begin{aligned}
\operatorname{var}[s \mid y=c]
&= E\big[(s - E[s \mid y=c])^2 \mid y=c\big] \\
&= E\big[(\mathbf{w}^T\mathbf{x} - E[\mathbf{w}^T\mathbf{x} \mid y=c])^2 \mid y=c\big] \\
&= E\big[(\mathbf{w}^T(\mathbf{x} - \boldsymbol{\mu}_c))^2 \mid y=c\big] \\
&= E\big[\mathbf{w}^T(\mathbf{x} - \boldsymbol{\mu}_c)(\mathbf{x} - \boldsymbol{\mu}_c)^T \mathbf{w} \mid y=c\big] \\
&= \mathbf{w}^T E\big[(\mathbf{x} - \boldsymbol{\mu}_c)(\mathbf{x} - \boldsymbol{\mu}_c)^T \mid y=c\big] \mathbf{w} \\
&= \mathbf{w}^T \boldsymbol{\Sigma}_c \mathbf{w}
\end{aligned}$$

（在实际样本计算时，以散度矩阵 $\mathbf{S}_c = \sum_{\mathbf{x}_n\in\mathcal{D}_c}(\mathbf{x}_n-\boldsymbol{\mu}_c)(\mathbf{x}_n-\boldsymbol{\mu}_c)^T$ 代入，见 P10 勘误。）

定义**类内总散度矩阵 / 类内总离差阵（Within-class Scatter Matrix）**：

$$\mathbf{S}_w = \mathbf{S}_1 + \mathbf{S}_{-1} \quad \text{（课件亦记作 } \boldsymbol{\Sigma}_1 + \boldsymbol{\Sigma}_{-1} = \mathbf{S}_1 + \mathbf{S}_2\text{）} \in \mathbb{R}^{d \times d}$$

- **性质**：$\mathbf{S}_w$ 对称半正定；当训练样本充分（通常 $N_1 + N_{-1} - 2 \ge d$ 且不共超平面）时，$\mathbf{S}_w$ **严格正定且可逆**。

#### 3. 合成广义瑞利商（P12–P13）

$$J(\mathbf{w}) = \frac{\mathbf{w}^T \mathbf{S}_B \mathbf{w}}{\mathbf{w}^T \mathbf{S}_w \mathbf{w}}$$

### 4.2.3 最优投影方向推导：拉格朗日乘子法（P14 slides 27–28）

#### 关键观察：尺度不变性
对任意非零标量 $\alpha \ne 0$：

$$J(\alpha \mathbf{w}) = \frac{\alpha^2 \mathbf{w}^T \mathbf{S}_B \mathbf{w}}{\alpha^2 \mathbf{w}^T \mathbf{S}_w \mathbf{w}} = J(\mathbf{w})$$

说明 $J(\mathbf{w})$ **只与 $\mathbf{w}$ 的方向有关，与模长 $\|\mathbf{w}\|$ 无关**！因此可固定分母为任意正常数 $K > 0$（例如 $K = 1$），将分式优化等价转化为有约束优化：

$$\max_{\mathbf{w}} \ \mathbf{w}^T \mathbf{S}_B \mathbf{w} \qquad \text{s.t.} \quad \mathbf{w}^T \mathbf{S}_w \mathbf{w} = K$$

#### 第一步：构造拉格朗日函数并求驻点（P14 slide 27）

$$L(\mathbf{w}, \lambda) = \mathbf{w}^T \mathbf{S}_B \mathbf{w} + \lambda\big(K - \mathbf{w}^T \mathbf{S}_w \mathbf{w}\big) = \mathbf{w}^T(\mathbf{S}_B - \lambda \mathbf{S}_w)\mathbf{w} + \lambda K$$

（注：课件 P15 slide 29 写作 $\mathbf{w}^T\mathbf{S}_B\mathbf{w} - \lambda(\mathbf{w}^T\mathbf{S}_w\mathbf{w} - K)$，两者代数完全等价。）

因 $\mathbf{S}_B, \mathbf{S}_w$ 均为对称矩阵，对 $\mathbf{w}$ 求梯度并令为零：

$$\nabla_{\mathbf{w}} L(\mathbf{w}, \lambda) = 2(\mathbf{S}_B - \lambda \mathbf{S}_w)\mathbf{w} = \mathbf{0}$$

得到**广义特征值问题（Generalized Eigenvalue Problem）**：

$$\mathbf{S}_B \mathbf{w} = \lambda \mathbf{S}_w \mathbf{w} \tag{1}$$

> **检验 $\lambda$ 的物理意义**：在式 (1) 两边左乘 $\mathbf{w}^T$，得 $\mathbf{w}^T \mathbf{S}_B \mathbf{w} = \lambda \mathbf{w}^T \mathbf{S}_w \mathbf{w}$，故：
> $$\lambda = \frac{\mathbf{w}^T \mathbf{S}_B \mathbf{w}}{\mathbf{w}^T \mathbf{S}_w \mathbf{w}} = J(\mathbf{w})$$
> 因此，**最大化 $J(\mathbf{w})$ 等价于取广义特征值方程 (1) 的最大特征值 $\lambda_{\max}$ 对应的特征向量！**

> *小细节*：课件 P14 slide 27 把梯度等式写成了 $\frac{\partial L}{\partial \mathbf{w}} = \mathbf{0}^T$（行向量约定），紧接着又写成列向量 $2(\mathbf{S}_B-\lambda\mathbf{S}_w)\mathbf{w}=\mathbf{0}$；答题时统一用列向量 $\nabla_{\mathbf{w}}L = \mathbf{0}$ 即可。

#### 第二步：利用 $\mathbf{S}_B$ 的秩 1 结构求出闭式解（P14 slide 28）

假设 $\mathbf{S}_w$ 可逆（即 $\mathbf{S}_w^{-1}$ 存在），式 (1) 两边左乘 $\mathbf{S}_w^{-1}$：

$$\mathbf{S}_w^{-1} \mathbf{S}_B \mathbf{w} = \lambda \mathbf{w}$$

代入 $\mathbf{S}_B = (\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})^T$：

$$\mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})\underbrace{\big((\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})^T \mathbf{w}\big)}_{a\ \text{（标量）}} = \lambda \mathbf{w}$$

$$a\,\mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}) = \lambda \mathbf{w}$$

分两种情况讨论：
- 若 $a = 0$（即 $\mathbf{w} \perp (\boldsymbol{\mu}_1-\boldsymbol{\mu}_{-1})$），则 $\lambda = J(\mathbf{w}) = 0$，取得的是**最小值**而非最大值（舍去，假设 $\boldsymbol{\mu}_1 \ne \boldsymbol{\mu}_{-1}$）；
- 若 $a \ne 0$，则 $\lambda \ne 0$，从而 $\mathbf{w} = \dfrac{a}{\lambda}\mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})$。

由于我们**只关心投影向量的方向**（常数倍 $\frac{a}{\lambda}$ 不影响 $J(\mathbf{w})$），得到 Fisher 线性判别的经典闭式解：

$$\mathbf{w}^* \propto \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}) \quad \Longrightarrow \quad \text{取}\ \mathbf{w}^* = \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}) \tag{2}$$

> [!IMPORTANT]
> **代回验算最大值 $\lambda_{\max}$**：将 $\mathbf{w}^* = \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1-\boldsymbol{\mu}_{-1})$ 代入 $J(\mathbf{w})$（记 $\Delta\boldsymbol{\mu} = \boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}$）：
> $$J(\mathbf{w}^*) = \frac{\big(\Delta\boldsymbol{\mu}^T \mathbf{S}_w^{-1} \Delta\boldsymbol{\mu}\big)^2}{\Delta\boldsymbol{\mu}^T \mathbf{S}_w^{-1} \mathbf{S}_w \mathbf{S}_w^{-1} \Delta\boldsymbol{\mu}} = \Delta\boldsymbol{\mu}^T \mathbf{S}_w^{-1} \Delta\boldsymbol{\mu} = \lambda_{\max} > 0$$
> 这恰是两类均值之间关于 $\mathbf{S}_w$ 的**马氏距离平方**！

> [!TIP]
> **另一种常用直接求导法（供对照）**：直接对商式 $J(\mathbf{w}) = \frac{\mathbf{w}^T\mathbf{S}_B\mathbf{w}}{\mathbf{w}^T\mathbf{S}_w\mathbf{w}}$ 求导并令 $\nabla_{\mathbf{w}} J(\mathbf{w}) = \mathbf{0}$：
> $$\frac{(2\mathbf{S}_B\mathbf{w})(\mathbf{w}^T\mathbf{S}_w\mathbf{w}) - (\mathbf{w}^T\mathbf{S}_B\mathbf{w})(2\mathbf{S}_w\mathbf{w})}{(\mathbf{w}^T\mathbf{S}_w\mathbf{w})^2} = \mathbf{0} \implies \mathbf{S}_B\mathbf{w} = \underbrace{\frac{\mathbf{w}^T\mathbf{S}_B\mathbf{w}}{\mathbf{w}^T\mathbf{S}_w\mathbf{w}}}_{\lambda} \mathbf{S}_w\mathbf{w}$$
> 同样立即得到 $\mathbf{S}_B\mathbf{w} = \lambda \mathbf{S}_w\mathbf{w}$！

### 4.2.4 判别门限（阈值）$s'$ 的确定（P15 slide 29）

得到 $\mathbf{w}^* = \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})$ 后，Fisher 判别完成的是“从 $\mathbb{R}^d$ 到 $\mathbb{R}^1$ 的最优投影”，要做**分类决策**还需在一维投影轴上确定判别门限 $s'$。

课件采用两类投影均值的**中点**作为门限：

$$s' = \frac{\mathbf{w}^{*T}\boldsymbol{\mu}_1 + \mathbf{w}^{*T}\boldsymbol{\mu}_{-1}}{2} = \frac{\mathbf{w}^{*T}(\boldsymbol{\mu}_1 + \boldsymbol{\mu}_{-1})}{2}$$

**符号方向检验（为何 $> s'$ 必判为 $y=+1$？）**：

因为 $\mathbf{S}_w$ 对称正定，其逆 $\mathbf{S}_w^{-1}$ 也对称正定，故只要 $\boldsymbol{\mu}_1 \ne \boldsymbol{\mu}_{-1}$：

$$\mathbf{w}^{*T}\boldsymbol{\mu}_1 - \mathbf{w}^{*T}\boldsymbol{\mu}_{-1} = (\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})^T \mathbf{S}_w^{-1} (\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}) > 0$$

从而恒有 $\mathbf{w}^{*T}\boldsymbol{\mu}_1 > s' > \mathbf{w}^{*T}\boldsymbol{\mu}_{-1}$！因此决策规则为：

$$\begin{cases} y = +1, & \text{if } s = \mathbf{w}^{*T}\mathbf{x} > s' \\ y = -1, & \text{if } s = \mathbf{w}^{*T}\mathbf{x} < s' \end{cases}$$

> [!NOTE]
> **补充：门限 $s'$ 的其他取法**：取均值中点隐含假设了两类投影分布大致对称、先验与方差相近。若两类样本数不均衡或投影方差悬殊，实际中也常采用按样本数/标准差加权的阈值（如 $\frac{\sigma_{-1}\tilde{\mu}_1 + \sigma_1\tilde{\mu}_{-1}}{\sigma_1+\sigma_{-1}}$），或直接在一维投影轴上用高斯贝叶斯决策/经验错误率最小化搜索最优阈值。

---

## 4.3 Fisher 线性判别算法（P16 slide 32）

完整 8 步算法流程：

```mermaid
flowchart LR
    A["1. 获取两类带标签样本"] --> B["2. 计算类均值 mu_1, mu_-1"]
    B --> C["3. 计算类内离差阵 S_1, S_-1"]
    C --> D["4. 求类内总离差阵 S_w = S_1 + S_-1"]
    D --> E["5. 求逆 S_w^-1"]
    E --> F["6. 求最佳投影 w* = S_w^-1 (mu_1 - mu_-1)"]
    F --> G["7. 求阈值 s' = w*^T (mu_1 + mu_-1) / 2"]
    G --> H["8. 测试: 比较 w*^T x 与 s'"]
```

1. 获取具有标签的两类样本 $\{(\mathbf{x}_n, y_n)\}$，$y_n \in \{+1, -1\}$；
2. 计算两类均值：$\boldsymbol{\mu}_c = \dfrac{1}{N_c}\displaystyle\sum_{n=1}^{N_c} [\mathbf{x}_n \mid y_n = c]$，$c \in \{1, -1\}$；
3. 计算两类类内离差阵（课件记作 $\boldsymbol{\Sigma}_c$）：$\mathbf{S}_c = \displaystyle\sum_{n=1}^{N_c} [(\mathbf{x}_n - \boldsymbol{\mu}_c)(\mathbf{x}_n - \boldsymbol{\mu}_c)^T \mid y_n = c]$；
4. 计算类内总离差阵：$\mathbf{S}_w = \mathbf{S}_1 + \mathbf{S}_{-1}$；
5. 计算逆矩阵：$\mathbf{S}_w^{-1}$；
6. 计算最佳投影方向：$\mathbf{w}^* = \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})$；
7. 计算判别门限：$s' = \dfrac{\mathbf{w}^{*T}(\boldsymbol{\mu}_1 + \boldsymbol{\mu}_{-1})}{2}$；
8. 对任一测试样本 $\mathbf{x}$，计算投影得分 $s = \mathbf{w}^{*T}\mathbf{x}$：若 $s > s'$ 判为 $+1$，若 $s < s'$ 判为 $-1$。

---

## 拓展补充：多类 Fisher 线性判别（C-LDA）

> *说明：原第四讲课件**仅讲解二分类情形，未涉及多类推广**。以下简要补充供延伸了解。*

设有 $C$ 个类别（$C \ge 2$），样本总数 $N = \sum_{c=1}^C N_c$，全局均值 $\boldsymbol{\mu} = \frac{1}{N}\sum_{n=1}^N \mathbf{x}_n$，目标是将 $\mathbf{x} \in \mathbb{R}^d$ 投影到 $d'$ 维子空间（投影矩阵 $\mathbf{W} \in \mathbb{R}^{d \times d'}$）：

- **类内总散度矩阵**：$\mathbf{S}_W = \displaystyle\sum_{c=1}^{C} \sum_{\mathbf{x}_n \in \mathcal{D}_c} (\mathbf{x}_n - \boldsymbol{\mu}_c)(\mathbf{x}_n - \boldsymbol{\mu}_c)^T$
- **类间散度矩阵**：$\mathbf{S}_B = \displaystyle\sum_{c=1}^{C} N_c (\boldsymbol{\mu}_c - \boldsymbol{\mu})(\boldsymbol{\mu}_c - \boldsymbol{\mu})^T$（因为 $\sum_c N_c(\boldsymbol{\mu}_c - \boldsymbol{\mu}) = \mathbf{0}$，这 $C$ 个向量线性相关，故 **$\text{rank}(\mathbf{S}_B) \le C - 1$**！）
- **广义特征分解**：最大化 $\operatorname{tr}\!\big((\mathbf{W}^T\mathbf{S}_W\mathbf{W})^{-1}(\mathbf{W}^T\mathbf{S}_B\mathbf{W})\big)$，取 $\mathbf{S}_W^{-1}\mathbf{S}_B \mathbf{w} = \lambda \mathbf{w}$ 的前 $d'$ 个**最大非零特征值**对应的特征向量作为 $\mathbf{W}$ 的列向量。
- **核心结论**：$C$ 类 Fisher 判别最多只能提取 **$C - 1$** 个有效判别维度（二分类 $C=2$ 恰好退化为 $d'=1$ 维直线）。

---

## 本章复习要点与自测

### 核心要点速记
1. **目标函数**：$J(\mathbf{w}) = \dfrac{\mathbf{w}^T\mathbf{S}_B\mathbf{w}}{\mathbf{w}^T\mathbf{S}_w\mathbf{w}}$（广义瑞利商，具有尺度不变性）。
2. **两个矩阵**：$\mathbf{S}_B = (\boldsymbol{\mu}_1-\boldsymbol{\mu}_{-1})(\boldsymbol{\mu}_1-\boldsymbol{\mu}_{-1})^T$（秩 1）；$\mathbf{S}_w = \mathbf{S}_1 + \mathbf{S}_{-1}$（对称半正定/正定）。
3. **两个核心式子**：广义特征值方程 $\mathbf{S}_B\mathbf{w}=\lambda\mathbf{S}_w\mathbf{w}$；闭式方向解 $\mathbf{w}^* = \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1})$；判别阈值 $s' = \frac{1}{2}\mathbf{w}^{*T}(\boldsymbol{\mu}_1 + \boldsymbol{\mu}_{-1})$。
4. **易错点**：区分样本协方差 $\hat{\boldsymbol{\Sigma}}_c$（除 $N_c$）与离差阵 $\mathbf{S}_c$（不除 $N_c$）；注意多类最多降到 $C-1$ 维。

### 自测题与参考解答

**Q1. 为什么在用拉格朗日乘子法最大化 $J(\mathbf{w}) = \frac{\mathbf{w}^T\mathbf{S}_B\mathbf{w}}{\mathbf{w}^T\mathbf{S}_w\mathbf{w}}$ 时，可以无损地加入等式约束 $\mathbf{w}^T\mathbf{S}_w\mathbf{w} = K$（$K > 0$）？**  
**参考解答**：$J(\mathbf{w})$ 是 $\mathbf{w}$ 的零次齐次函数（广义瑞利商），对任意非零标量 $\alpha \ne 0$ 都有 $J(\alpha \mathbf{w}) = J(\mathbf{w})$，说明最优解只取决于方向而与模长无关。因此对任意方向 $\mathbf{w}$（满足 $\mathbf{w}^T\mathbf{S}_w\mathbf{w}>0$），总能缩放使分母恰好等于正常数 $K$ 而不改变目标函数值。

**Q2. 为什么最大化类间均值差平方 $(\mathbf{w}^T(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}))^2$（不除类内散度，只约束 $\|\mathbf{w}\|=1$）往往不是好的投影方向？**  
**参考解答**：只最大化分子会得到 $\mathbf{w} \propto \boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}$（两均值连线方向）。如果两类样本分布呈细长椭圆且长轴斜交于连线方向，按均值连线投影后两类在各自长轴方向的高方差会严重混叠，导致不可分；Fisher 判别乘以 $\mathbf{S}_w^{-1}$ 相当于先做“白化/去相关压缩”，在高方差方向收缩权重、低方差方向放大权重，从而有效分离两类。

**Q3. 【计算题】二维平面上两类样本为：$\mathcal{D}_1 = \{(1,2)^T, (2,3)^T, (3,3)^T\}$（$y=+1$），$\mathcal{D}_{-1} = \{(1,1)^T, (2,1)^T, (3,2)^T\}$（$y=-1$）。求 $\boldsymbol{\mu}_1, \boldsymbol{\mu}_{-1}, \mathbf{S}_w, \mathbf{w}^*, s'$，并判断点 $\mathbf{x}=(2, 2.5)^T$ 的类别。**  
**参考解答**：  
- 均值：
  $$\boldsymbol{\mu}_1 = \frac{1}{3}\begin{pmatrix} 6 \\ 8 \end{pmatrix} = \begin{pmatrix} 2 \\ 8/3 \end{pmatrix}, \qquad \boldsymbol{\mu}_{-1} = \frac{1}{3}\begin{pmatrix} 6 \\ 4 \end{pmatrix} = \begin{pmatrix} 2 \\ 4/3 \end{pmatrix}, \qquad \boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1} = \begin{pmatrix} 0 \\ 4/3 \end{pmatrix}$$
- 类内离差阵 $\mathbf{S}_1$（各点减 $\boldsymbol{\mu}_1$ 为 $(-1,-2/3)^T,\ (0,1/3)^T,\ (1,1/3)^T$）：
  $$\mathbf{S}_1 = \begin{pmatrix} 1 & 2/3 \\ 2/3 & 4/9 \end{pmatrix} + \begin{pmatrix} 0 & 0 \\ 0 & 1/9 \end{pmatrix} + \begin{pmatrix} 1 & 1/3 \\ 1/3 & 1/9 \end{pmatrix} = \begin{pmatrix} 2 & 1 \\ 1 & 2/3 \end{pmatrix}$$
- 类内离差阵 $\mathbf{S}_{-1}$（各点减 $\boldsymbol{\mu}_{-1}$ 为 $(-1,-1/3)^T,\ (0,-1/3)^T,\ (1,2/3)^T$）：
  $$\mathbf{S}_{-1} = \begin{pmatrix} 1 & 1/3 \\ 1/3 & 1/9 \end{pmatrix} + \begin{pmatrix} 0 & 0 \\ 0 & 1/9 \end{pmatrix} + \begin{pmatrix} 1 & 2/3 \\ 2/3 & 4/9 \end{pmatrix} = \begin{pmatrix} 2 & 1 \\ 1 & 2/3 \end{pmatrix}$$
- 类内总离差阵与逆矩阵：
  $$\mathbf{S}_w = \mathbf{S}_1 + \mathbf{S}_{-1} = \begin{pmatrix} 4 & 2 \\ 2 & 4/3 \end{pmatrix}, \qquad \det(\mathbf{S}_w) = \frac{16}{3} - 4 = \frac{4}{3}$$
  $$\mathbf{S}_w^{-1} = \frac{3}{4}\begin{pmatrix} 4/3 & -2 \\ -2 & 4 \end{pmatrix} = \begin{pmatrix} 1 & -3/2 \\ -3/2 & 3 \end{pmatrix}$$
- 最优投影方向：
  $$\mathbf{w}^* = \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1 - \boldsymbol{\mu}_{-1}) = \begin{pmatrix} 1 & -3/2 \\ -3/2 & 3 \end{pmatrix}\begin{pmatrix} 0 \\ 4/3 \end{pmatrix} = \begin{pmatrix} -2 \\ 4 \end{pmatrix}$$
  （可见它并不是竖直的均值连线 $(0, 4/3)^T$，而是向左上方倾斜以避开两类正相关的延伸方向！）
- 判别门限：
  $$s' = \frac{1}{2}\mathbf{w}^{*T}(\boldsymbol{\mu}_1 + \boldsymbol{\mu}_{-1}) = \frac{1}{2}\begin{pmatrix} -2 & 4 \end{pmatrix}\begin{pmatrix} 4 \\ 4 \end{pmatrix} = \frac{1}{2}(-8 + 16) = 4$$
- 测试点 $\mathbf{x} = (2, 2.5)^T$：$s = \mathbf{w}^{*T}\mathbf{x} = -2(2) + 4(2.5) = 6 > 4 = s'$，故判为 **$y = +1$**。

**Q4. 在二分类中，如果特征维度 $d$ 远大于训练样本总数 $N$（如人脸图像 $d=30000,\ N=100$），直接计算 $\mathbf{w}^* = \mathbf{S}_w^{-1}(\boldsymbol{\mu}_1-\boldsymbol{\mu}_{-1})$ 会遇到什么问题？**  
**参考解答**：由于 $\text{rank}(\mathbf{S}_w) \le N - 2 < d$，$\mathbf{S}_w$ 必然是**奇异矩阵（不可逆）**，无法直接求逆。常见工程解法包括：先做 PCA 降维至 $N - 2$ 维以下再做 Fisher LDA（如 Fisherfaces），或对 $\mathbf{S}_w$ 加正则项 $\mathbf{S}_w + \lambda \mathbf{I}$ 使其可逆，或使用伪逆 $\mathbf{S}_w^\dagger$。
