# 17 特征提取：特征变换、PCA 与 K-L 变换

> **对应课件**：`zlm 17 特征提取（特征变换PCA+KL)（宽屏）zlm.pdf` / `.pptx`（共 49 页）
>
> **章节脉络**：引言（P1–P3）→ 17.1 基于类别可分离性判据的特征提取（P4–P16）→ 17.2 主成分分析 PCA（P17–P22）→ 17.3 K-L 变换方法（P23–P32）→ 17.4 实例分析：DKLT 数值例题与 Eigenfaces 人脸识别（P33–P49）
>
> **学习目标**：掌握特征提取与特征选择的本质区别；理解基于散度矩阵的类别可分性准则 $J_1 \sim J_5$ 的统一最优解 $S_W^{-1}S_B$；精通 PCA 与 K-L 变换的原理、最小均方误差最优性证明及去相关/能量集中性质；能够手算二维 PCA 与基于 $S_W, S_B$ 的 DKLT 例题，并理解 Eigenfaces 中“小矩阵求特征向量”的高维加速技巧。

---

## 目录

1. [引言：特征选择 vs 特征提取（P1–P3）](#引言特征选择-vs-特征提取p1p3)
2. [17.1 基于类别可分离性判据的特征提取（P4–P16）](#171-基于类别可分离性判据的特征提取p4p16)
   - [线性特征提取与散度矩阵变换](#线性特征提取与散度矩阵变换p4p7)
   - [五种常见类别可分离性准则](#五种常见类别可分离性准则p8)
   - [矩阵迹判据 $J_2$ 与行列式判据 $J_5$ 的求解](#矩阵迹判据-j_2-与行列式判据-j_5-的求解p9p13)
   - [基于拉格朗日乘子法的 $J_1$ 严格证明与矩阵求导附录](#基于拉格朗日乘子法的-j_1-严格证明与矩阵求导附录p14p16)
3. [17.2 主成分分析 PCA（P17–P22）](#172-主成分分析-pcap17p22)
   - [基本思想与几何意义](#基本思想与几何意义p17p19)
   - [数学推导与标准算法流程](#数学推导与标准算法流程p20p22)
   - [课件数值例题 1：二维两类样本的 PCA 降维完整手算](#课件数值例题-1二维两类样本的-pca-降维完整手算p21)
4. [17.3 K-L 变换方法（P23–P32）](#173-k-l-变换方法p23p32)
   - [最优描述的 K-L 变换与最小均方误差证明](#最优描述的-k-l-变换与最小均方误差证明p23p25)
   - [运用 DKLT 消除两类问题的特征相关性（自习）](#运用-dklt-消除两类问题的特征相关性自习p26p29)
   - [基于总类内离差矩阵 $S_W$ 的特征提取](#基于总类内离差矩阵-s_w-的特征提取p30)
   - [依据 $S_W, S_B$ 作 DKLT 的最优压缩方法（自习）](#依据-s_w-s_b-作-dklt-的最优压缩方法自习p31p32)
5. [17.4 实例分析（P33–P49）](#174-实例分析p33p49)
   - [课件数值例题 2：基于总类内离差矩阵 $S_W$ 的特征提取](#课件数值例题-2基于总类内离差矩阵-s_w-的特征提取p33)
   - [课件数值例题 3：依据 $S_W, S_B$ 作 DKLT 最优压缩](#课件数值例题-3依据-s_w-s_b-作-dklt-最优压缩p34)
   - [Eigenfaces 特征脸人脸识别与高维加速技巧](#eigenfaces-特征脸人脸识别与高维加速技巧p35p49)
6. [核心方法横向对比：PCA vs K-L 变换 vs LDA/Fisher](#核心方法横向对比pca-vs-k-l-变换-vs-ldafisher)
7. [本章复习要点与自测](#本章复习要点与自测)

---

## 引言：特征选择 vs 特征提取（P1–P3）

在实际模式识别任务中，原始特征维数 $D$ 往往很高（例如一幅 $200\times 200$ 灰度人脸图像高达 $40{,}000$ 维），同时特征之间常存在冗余和相关性。降维主要有两条途径：

| 对比维度 | 特征选择（Feature Selection） | 特征提取 / 特征变换（Feature Extraction） |
|---|---|---|
| **操作方式** | 从 $D$ 个原始特征中**挑选**一个子集（$d$ 个） | 通过函数映射把 $D$ 个原始特征**组合变换**成 $d$ 个新特征 |
| **数学形式** | 坐标轴子集选取（相当于每列为 one-hot 的选择阵） | 一般变换 $\vec{y} = W(\vec{x})$；本章只讨论**线性变换** $\vec{y} = W^T \vec{x}$ |
| **维数关系** | $d < D$ | 通常 $d < D$，称**特征压缩**（Dimension Reduction） |
| **新特征物理意义** | 保留原特征物理意义 | 原始特征的线性组合，物理意义常不直观，但可去相关 |
| **信息利用** | 丢弃未选中的原始特征 | 综合利用全部 $D$ 个原始特征的信息 |
| **共同目的** | 更好分类 和/或 减少计算量、缓解维数灾难 | 更好分类 和/或 减少计算量、消除相关性 |

> [!NOTE] 维度约定（P3–P4）
> 本章记原始特征列向量 $\vec{x} = (x_1, x_2, \dots, x_D)^T \in \mathbb{R}^D$，变换矩阵 $W \in \mathbb{R}^{D \times d}$，提取后的二次特征列向量为：
> $$
> \vec{y} = W^T \vec{x} \in \mathbb{R}^d \qquad (d < D)
> $$
> 课件（P2）目录标题虽写作“第十六章 特征提取/特征变换”，但小节编号均为 `17.1`–`17.4`（对应第 17 讲）。

---

## 17.1 基于类别可分离性判据的特征提取（P4–P16）

### 线性特征提取与散度矩阵变换（P4–P7）

特征提取的目的包括：
1. 降低特征空间维数，便于分类器设计；
2. 消除特征之间的相关性，减少与分类无关的信息，保留类别间的鉴别信息，使新特征更有利于分类。

设共有 $c$ 个类别 $\omega_1, \dots, \omega_c$，先验概率为 $P_i = P(\omega_i)$，第 $i$ 类含 $N_i$ 个样本 $\vec{x}_k^{(i)}$，类均值 $\vec{m}^{(i)}$，总体均值 $\vec{m} = \sum_{i=1}^c P_i \vec{m}^{(i)}$。原始空间中的**类内离差矩阵**（Within-class Scatter Matrix）$S_W$ 和**类间离差矩阵**（Between-class Scatter Matrix）$S_B$（均为 $D \times D$ 对称阵）定义为：

$$
S_W = \sum_{i=1}^{c} P_i \frac{1}{N_i} \sum_{k=1}^{N_i} \left(\vec{x}_k^{(i)} - \vec{m}^{(i)}\right)\left(\vec{x}_k^{(i)} - \vec{m}^{(i)}\right)^T
$$

$$
S_B = \sum_{i=1}^{c} P_i \left(\vec{m}^{(i)} - \vec{m}\right)\left(\vec{m}^{(i)} - \vec{m}\right)^T
$$

作线性变换 $\vec{y} = W^T \vec{x}$ 后，新空间中的类均值为 $\vec{m}_{\vec{y}}^{(i)} = W^T \vec{m}^{(i)}$、总体均值为 $\vec{m}_{\vec{y}} = W^T \vec{m}$。因此变换后的类内、类间离差矩阵（均为 $d \times d$ 对称阵）满足（P5–P6）：

$$
\begin{aligned}
S_W^* &= \sum_{i=1}^{c} P_i \frac{1}{N_i} \sum_{k=1}^{N_i} \left(\vec{y}_k^{(i)} - \vec{m}_{\vec{y}}^{(i)}\right)\left(\vec{y}_k^{(i)} - \vec{m}_{\vec{y}}^{(i)}\right)^T \\
      &= \sum_{i=1}^{c} P_i \frac{1}{N_i} \sum_{k=1}^{N_i} \left[\left(W^T \vec{x}_k^{(i)} - W^T \vec{m}^{(i)}\right)\left(\vec{x}_k^{(i)T} W - \vec{m}^{(i)T} W\right)\right] \\
      &= W^T S_W W
\end{aligned}
$$

同理可得：

$$
S_B^* = W^T S_B W, \qquad \Sigma^* = S_W^* + S_B^* = W^T (S_W + S_B) W = W^T \Sigma W
$$

其中 $\Sigma = S_W + S_B$ 为总离差矩阵（混合协方差矩阵）。

### 五种常见类别可分离性准则（P8）

目标是求解 $W^* = \arg\max_W J(W)$，使变换后空间中的类别可分性最大化。课件列出了五种典型准则（记 $\Sigma = S_W + S_B$）：

| 编号 | 准则函数表达式 | 数学形式特点 |
|---|---|---|
| $J_1(W)$ | $\mathrm{tr}\left[W^T (S_W + S_B) W\right]$（配约束 $W^T S_W W = I$） | 矩阵迹形式（总散度最大） |
| $J_2(W)$ | $\mathrm{tr}\left[(W^T S_W W)^{-1}(W^T S_B W)\right]$ | 矩阵迹形式（多类 Fisher / Hotelling 准则） |
| $J_3(W)$ | $\ln \dfrac{\lvert W^T S_B W \rvert}{\lvert W^T S_W W \rvert}$ | 行列式比对数形式 |
| $J_4(W)$ | $\dfrac{\mathrm{tr}(W^T S_B W)}{\mathrm{tr}(W^T S_W W)}$ | 迹之比形式（Rayleigh 商推广） |
| $J_5(W)$ | $\dfrac{\lvert W^T \Sigma W \rvert}{\lvert W^T S_W W \rvert} = \dfrac{\lvert W^T (S_W + S_B) W \rvert}{\lvert W^T S_W W \rvert}$ | 行列式比形式（Wilks' $\Lambda$ 倒数） |

> [!IMPORTANT] 统一核心结论（P8、P13–P14）
> 虽然 $J_1, J_2, J_3, J_5$ 的准则形式各不相同，但它们导出的**最优变换矩阵 $W$ 是相同的**（仅差列向量的尺度缩放或内部可逆线性混合，不改变张成的判别子空间）：
> 设 $S_W^{-1} S_B$ 的特征值为 $\lambda_1 \ge \lambda_2 \ge \dots \ge \lambda_D$，对应的特征向量为 $\vec{u}_1, \vec{u}_2, \dots, \vec{u}_D$，则取前 $d$ 个最大特征值对应的特征向量组成变换矩阵：
> $$
> W = \begin{bmatrix} \vec{u}_1 & \vec{u}_2 & \cdots & \vec{u}_d \end{bmatrix} \in \mathbb{R}^{D \times d}
> $$
> （注：因 $\mathrm{rank}(S_B) \le c - 1$，故 $S_W^{-1} S_B$ 最多只有 $c - 1$ 个非零特征值，即有效判别维数 $d \le c - 1$。）

> [!WARNING] 课件 P8、P14 小笔误勘误
> - 在 $J_1(W) = \mathrm{tr}[W^T(S_W + S_B)W]$ 中，若不加约束，将 $W$ 任意放大 $J_1$ 会趋于 $+\infty$；必须施加尺度约束 $W^T S_W W = I$（如 P14 推导中引入的拉格朗日约束）。
> - P8 对 $J_4(W)$ 也泛泛标了一句“准则形式虽不同，但得到的最优变换矩阵 $W$ 是相同的”——严格来说，$J_4(W) = \frac{\mathrm{tr}(W^T S_B W)}{\mathrm{tr}(W^T S_W W)}$ 在 $d = 1$ 时等价于广义瑞利商（即 $S_W^{-1}S_B$ 最大特征向量），但在 $d > 1$ 时对 $W$ 各列加权平均，一般需配合正交约束且最优解通常与 $J_2, J_5$ 不完全相同。

### 矩阵迹判据 $J_2$ 与行列式判据 $J_5$ 的求解（P9–P13）

#### 1. 矩阵迹判据 $J_2$（P9–P10）

变换域中的 $J_2$ 准则为：

$$
J_2^*(W) = \mathrm{tr}\left[(S_W^*)^{-1} S_B^*\right] = \mathrm{tr}\left[(W^T S_W W)^{-1}(W^T S_B W)\right]
$$

当 $W$ 为可逆 $D \times D$ 方阵时，$(W^T S_W W)^{-1}(W^T S_B W) = W^{-1}(S_W^{-1}S_B)W$，与原矩阵 $S_W^{-1}S_B$ **相似**，相似变换不改变迹：

$$
J_2 = \mathrm{tr}\left[S_W^{-1} S_B\right] = \mathrm{tr}\left[W_e^{-1} S_W^{-1} S_B W_e\right] = \sum_{i=1}^{D} \lambda_i
$$

其中 $W_e = [\vec{w}_1, \dots, \vec{w}_D]$ 是以 $S_W^{-1} S_B$ 的特征向量为列的可逆矩阵，使 $W_e^{-1} S_W^{-1} S_B W_e = \mathrm{diag}(\lambda_1, \lambda_2, \dots, \lambda_D)$。

将特征值按降序排列 $\lambda_1 \ge \lambda_2 \ge \dots \ge \lambda_d \ge \dots \ge \lambda_D$，取前 $d$ 个特征向量组成 $W = [\vec{w}_1, \dots, \vec{w}_d]$ 作变换 $\vec{y} = W^T \vec{x}$，此时 $J_2^*(W)$ 达到最大值：

$$
J_2^*(W) = \sum_{i=1}^{d} \lambda_i
$$

> [!WARNING] 课件 P9 严重概念笔误勘误
> 课件 P9 写有“设 $W_e$ 为正交阵，用 $W_e$ 对对称阵 $S_W^{-1}S_B$ 作相似变换使其成为对角阵”，并写出 $W_e^{-1} S_W^{-1} S_B W_e = W_e^T S_W^{-1} S_B W_e$。
> **勘误**：即使 $S_W$ 和 $S_B$ 均为实对称阵，两个对称阵的乘积 $S_W^{-1} S_B$ **一般不是对称阵**（除非二者可交换），因此其特征向量矩阵 $W_e$ **一般不是正交阵**（即 $W_e^{-1} \ne W_e^T$）！不过，因 $S_W$ 对称正定，有 $S_W^{-1}S_B = S_W^{-1/2}(S_W^{-1/2} S_B S_W^{-1/2}) S_W^{1/2}$，它相似于实对称阵，故依然**可对角化且特征值全为非负实数**，且不同特征值的特征向量满足 **$S_W$-正交**（$\vec{w}_i^T S_W \vec{w}_j = 0, i \ne j$）。应始终写 $W_e^{-1} S_W^{-1} S_B W_e = \Lambda$。

#### 2. 行列式判据 $J_5$（P11–P13）

采用同时对角化（Simultaneous Diagonalization）技巧：
1. 因 $S_W$ 对称正定，存在非奇异矩阵 $A$ 使其合同于单位阵：$A^T S_W A = I$。
2. 矩阵 $A^T \Sigma A$ 为实对称阵，故存在正交阵 $V$（$V^{-1} = V^T$）使其对角化：$V^T A^T \Sigma A V = \tilde{\Lambda} = \mathrm{diag}(\tilde{\lambda}_1, \dots, \tilde{\lambda}_D)$。
3. 令可逆矩阵 $U = AV$，同时满足：
   $$
   U^T \Sigma U = \tilde{\Lambda} \quad (1), \qquad U^T S_W U = I \implies U^{-1} S_W^{-1} (U^T)^{-1} = I \quad (2)
   $$
4. 用 (2) 左乘 (1) 再左乘 $U$，得到：
   $$
   S_W^{-1} \Sigma U = U \tilde{\Lambda}
   $$
   可见 $U$ 与 $\tilde{\Lambda}$ 恰好是 $S_W^{-1}\Sigma$ 的特征向量阵与特征值对角阵。
5. 由 $\Sigma = S_W + S_B$，代入得 $S_W^{-1}(S_W + S_B)U = (I + S_W^{-1}S_B)U = U\tilde{\Lambda}$，即：
   $$
   S_W^{-1} S_B U = U(\tilde{\Lambda} - I) \implies U^{-1} S_W^{-1} S_B U = \tilde{\Lambda} - I = \Lambda
   $$
   所以 $\tilde{\lambda}_i = 1 + \lambda_i$，且 $U$ 就是 $J_2$ 推导中的特征向量阵 $W_e$！
6. 于是 $J_5$ 可化简为：
   $$
   J_5 = \frac{\lvert \Sigma \rvert}{\lvert S_W \rvert} = \lvert S_W^{-1} \Sigma \rvert = \lvert U^{-1} S_W^{-1} \Sigma U \rvert = \prod_{i=1}^{D} \tilde{\lambda}_i = \prod_{i=1}^{D} (1 + \lambda_i)
   $$

调整 $U$ 的列顺序使 $\lambda_1 \ge \lambda_2 \ge \dots \ge \lambda_D$，取前 $d$ 列构造 $W = [\vec{u}_1, \dots, \vec{u}_d]$，此时 $J_5^*(W)$ 取得最大值：

$$
J_5^*(W) = \prod_{i=1}^{d} (1 + \lambda_i)
$$

> [!TIP] 为什么 $J_2, J_5$ 的变换后结果仍能取到最大？
> 对任意 $D \times d$ 矩阵 $W$，由广义特征值/Poincaré 分离定理可知，当 $W$ 的列张成 $S_W^{-1}S_B$ 最大 $d$ 个特征值对应的特征子空间时，$\mathrm{tr}[(W^T S_W W)^{-1}(W^T S_B W)] = \sum_{i=1}^d \lambda_i$ 和 $\frac{\lvert W^T \Sigma W\rvert}{\lvert W^T S_W W\rvert} = \prod_{i=1}^d (1 + \lambda_i)$ 同时达到全局最大值。

### 基于拉格朗日乘子法的 $J_1$ 严格证明与矩阵求导附录（P14–P16）

以 $J_1(W) = \mathrm{tr}[W^T (S_W + S_B) W]$ 为例，构造有约束优化问题（消除尺度任意性，设常数 $c=1$ 对应矩阵约束 $W^T S_W W = I$）：

$$
\max_W \ J_1(W) = \mathrm{tr}\left[W^T (S_W + S_B) W\right], \qquad \text{s.t.}\quad W^T S_W W = I
$$

构造拉格朗日函数（其中 $\Lambda = \mathrm{diag}(\tilde{\lambda}_1, \dots, \tilde{\lambda}_d)$ 为对称/对角拉格朗日乘子阵）：

$$
g(W) = J_1(W) - \mathrm{tr}\left[\Lambda\left(W^T S_W W - I\right)\right]
$$

对 $W$ 求导并令其为零（运用 P15–P16 的矩阵迹求导公式 $\frac{\partial\,\mathrm{tr}(ABA^T C)}{\partial A} = CAB + C^T AB^T$）：

- 第一项（P15）：
  $$
  \frac{\partial\,\mathrm{tr}\left(W^T(S_W+S_B)W\right)}{\partial W} = \frac{\partial\,\mathrm{tr}\left(WW^T(S_W+S_B)\right)}{\partial W} = (S_W+S_B)W + (S_W+S_B)^T W = 2(S_W+S_B)W
  $$
- 第二项（P16）：
  $$
  \frac{\partial\,\mathrm{tr}\left[\Lambda(W^T S_W W - I)\right]}{\partial W} = \frac{\partial\,\mathrm{tr}\left(W \Lambda^T W^T S_W^T\right)}{\partial W} = S_W^T W \Lambda^T + S_W W \Lambda = 2 S_W W \Lambda
  $$

令 $\frac{\partial g(W)}{\partial W} = 0$，约去因子 $2$ 得：

$$
(S_W + S_B)W - S_W W \Lambda = 0 \implies S_W^{-1}(S_W + S_B)W = W\Lambda \implies S_W^{-1}S_B W = W(\Lambda - I)
$$

可见 $W$ 的列为 $S_W^{-1}S_B$ 的特征向量，对角阵 $\Lambda$ 的元素为 $\tilde{\lambda}_i = 1 + \lambda_i$（$\lambda_i$ 为 $S_W^{-1}S_B$ 的特征值）。将 $(S_W+S_B)W = S_W W\Lambda$ 和 $W^T S_W W = I$ 代回目标函数：

$$
J_1(W) = \mathrm{tr}\left[W^T S_W W \Lambda\right] = \mathrm{tr}(\Lambda) = \sum_{i=1}^{d} (1 + \lambda_i)
$$

因此选择 $S_W^{-1}S_B$ 前 $d$ 个最大特征值对应的特征向量组成 $W$，即可最大化 $J_1(W)$。

#### 常用矩阵求导与迹公式速查（P15–P16）

| 公式 | 表达式 | 适用备注 |
|---|---|---|
| 线性型求导 | $\dfrac{\partial (\beta^T x)}{\partial x} = \beta$ | $\beta, x$ 为同维列向量 |
| 二次型求导（一般） | $\dfrac{\partial (x^T A x)}{\partial x} = (A + A^T)x$ | 若 $A$ 对称，则为 $2Ax$ |
| 范数平方求导 | $\dfrac{\partial (x^T x)}{\partial x} = 2x$ | **勘误**：课件 P15 误印为 $x$ |
| 迹的循环不变性 | $\mathrm{tr}(ABC) = \mathrm{tr}(CAB) = \mathrm{tr}(BCA)$ | 标量满足 $\mathrm{tr}(a) = a$ |
| 迹的转置不变性 | $\mathrm{tr}(A) = \mathrm{tr}(A^T)$ | — |
| 矩阵迹求导（一阶） | $\dfrac{\partial\,\mathrm{tr}(AB)}{\partial A} = B^T$ | — |
| 矩阵迹求导（二阶） | $\dfrac{\partial\,\mathrm{tr}(ABA^T C)}{\partial A} = CAB + C^T AB^T$ | 推导 $J_1$ 关键公式 |

> [!WARNING] 课件 P14、P15 细节笔误汇总
> 1. **P14**：约束应为矩阵约束 $W^T S_W W = I$（仅写标量约束 $\mathrm{tr}(W^T S_W W)=c$ 无法得到对角阵 $\Lambda$，只得到单个标量 $\lambda$）；另外 P14 式中 $\frac{\partial g}{\partial W} = (S_W+S_B)W - S_W W\Lambda = 0$ 略去了公因子 $2$，P15–P16 补回了完整系数 $2$。
> 2. **P14**：式 (1) 里的 $\Lambda$ 对应 $\tilde{\lambda}_i = 1+\lambda_i$，而最后一行写 $\sum_{i=1}^d (1+\lambda_i)$ 中的 $\lambda_i$ 指的是 $S_W^{-1}S_B$ 的特征值，符号略有混用，阅读时注意区分 $\tilde{\lambda}_i$ 与 $\lambda_i$。
> 3. **P15**：左侧公式栏 $\frac{\partial X^T X}{\partial X} = X$ 漏掉了系数 $2$，正确结果是 $2X$。

---

## 17.2 主成分分析 PCA（P17–P22）

### 基本思想与几何意义（P17–P19）

**主成分分析**（Principal Component Analysis, PCA，Pearson 1901）是一种**无监督**线性特征提取方法：从一组原有特征中计算出一组**按重要性（方差）从大到小排列**的新特征，它们是原有特征的线性组合，且**彼此互不相关（正交）**。

设变换后各分量为（系数向量构成正交归一矩阵 $U$）：

$$
\begin{aligned}
y_1 &= u_{11} x_1 + u_{12} x_2 + \dots + u_{1D} x_D \\
y_2 &= u_{21} x_1 + u_{22} x_2 + \dots + u_{2D} x_D \\
    &\ \vdots \\
y_D &= u_{D1} x_1 + u_{D2} x_2 + \dots + u_{DD} x_D
\end{aligned}
$$

满足正交归一化条件：

$$
\sum_{k=1}^D u_{ik}^2 = 1 \quad (\forall i), \qquad \sum_{k=1}^D u_{ik} u_{jk} = 0 \quad (\forall i \ne j)
$$

- **第一主成分 $y_1$**：诠释数据中的**最大方差**（Variance）；
- **第二主成分 $y_2$**：在与 $y_1$ 正交的方向上，诠释数据中**剩余的最大方差**；以此类推。
- **几何意义（P19）**：PCA 等价于对原坐标系做一次**刚体旋转**。若二维样本呈椭圆状分布，旋转后的新坐标轴 $\vec{t}_1, \vec{t}_2$ 必然分别指向椭圆的**长轴**（方差/信息量最大）和**短轴**方向。通常前几个主成分就集中了绝大部分方差（如 80% 以上），后排分量信息量几乎为零，因此可舍弃次要分量实现降维。

**自相关矩阵与协方差矩阵（P18、P20）**：

- **自相关矩阵（二阶原点矩）**：
  - 单类自相关阵：$R_i = E[\vec{x}_i \vec{x}_i^T]$
  - 混合分布自相关阵：$R = \sum_{i=1}^{c} P(\omega_i) R_i = \sum_{i=1}^{c} P(\omega_i) E[\vec{x}_i \vec{x}_i^T]$
- **协方差矩阵（二阶中心矩）**：
  $$
  C_X = E\left[(\vec{X} - \bar{\vec{X}})(\vec{X} - \bar{\vec{X}})^T\right]
  $$
- **两者关系**：**当且仅当 $\vec{X}$ 为零均值随机向量（$E[\vec{X}] = \mathbf{0}$，或先做了去均值/中心化预处理）时，自相关矩阵与协方差矩阵相等**：$R_X = C_X$。标准 PCA 一般使用**协方差矩阵 $C_X$**（即先中心化）。

### 数学推导与标准算法流程（P20–P22）

#### 1. 最大方差推导（P20）

考虑单个投影方向 $\vec{u} \in \mathbb{R}^D$，投影变量 $y = \vec{u}^T \vec{x}$。对于已中心化的数据，其方差为：

$$
\mathrm{Var}(y) = E\left[(\vec{u}^T \vec{x})(\vec{u}^T \vec{x})^T\right] = \vec{u}^T C_X \vec{u}
$$

（若未中心化且用自相关阵，则二阶矩 $E[y^2] = \vec{u}^T R_X \vec{u}$。）求解受约束优化问题：

$$
\max_{\vec{u}} \ \vec{u}^T C_X \vec{u}, \qquad \text{s.t.}\quad \vec{u}^T \vec{u} = 1
$$

构造拉格朗日函数 $L(\vec{u}, \lambda) = \vec{u}^T C_X \vec{u} - \lambda(\vec{u}^T \vec{u} - 1)$，求偏导并令为零：

$$
\frac{\partial L}{\partial \vec{u}} = 2 C_X \vec{u} - 2 \lambda \vec{u} = 0 \implies C_X \vec{u} = \lambda \vec{u}
$$

即 $\vec{u}$ 是协方差矩阵 $C_X$（或零均值时的 $R_X$）的**特征向量**，$\lambda$ 是对应的**特征值**，且此时投影方差恰好为 $\mathrm{Var}(y) = \vec{u}^T (\lambda \vec{u}) = \lambda$。

#### 2. 变换后分量不相关证明（P20）

取 $C_X$（或 $R_X$）的 $D$ 个标准正交特征向量按特征值降序排列成矩阵 $U = [\vec{u}_1, \vec{u}_2, \dots, \vec{u}_D]$，令 $\vec{y} = U^T \vec{x}$，则 $\vec{y}$ 的协方差矩阵（或自相关阵）为对角矩阵：

$$
C_Y = U^T C_X U = U^T [\lambda_1 \vec{u}_1, \dots, \lambda_D \vec{u}_D] = \begin{pmatrix} \lambda_1 & & 0 \\ & \ddots & \\ 0 & & \lambda_D \end{pmatrix}
$$

非对角元素全为 $0$，故变换后的各主成分分量 $y_i$ **两两不相关**，且第 $i$ 个主成分的方差恰为 $\lambda_i$。

> [!WARNING] 课件 P20 记号不一致勘误
> P20 左栏最上方误写作 $Y = UX$，紧接着下一行却写 $\mathrm{var}(Y) \propto U^T C_X U$（该式要求 $Y = U^T X$）；右栏正确写作 $Y = U^T X$ 和 $R_Y = U^T R_X U$。统一标准记法：若 $U = [\vec{u}_1, \dots, \vec{u}_d]$ **按列**存放特征向量，则投影必为 $\vec{y} = U^T \vec{x}$，重建为 $\hat{\vec{x}} = U \vec{y} + \bar{\vec{x}}$。

#### 3. 标准 PCA 算法流程（综合 P20–P22、P36–P39、P48）

```mermaid
flowchart LR
    A["输入 N 个 D 维样本 {x_i}"] --> B["1. 中心化：计算均值 μ，令 x̃_i = x_i - μ"]
    B --> C["2. 计算协方差矩阵：C = (1/N) Σ x̃_i x̃_i^T"]
    C --> D["3. 特征值分解：C u_j = λ_j u_j，按 λ_1≥...≥λ_D 排序"]
    D --> E["4. 选维：按累计贡献率 Σ_{j=1}^d λ_j / Σ_{j=1}^D λ_j ≥ α 确定 d"]
    E --> F["5. 构造 U=[u_1,...,u_d]，投影 y = U^T(x-μ)"]
    F --> G["(可选) 6. 重构 x̂ = U y + μ"]
```

- **累计方差贡献率选维**：通常取 $\alpha = 85\% \sim 99\%$（课件 P48 例中取 $\alpha = 99\%$），选取满足下式的最小 $d$：
  $$
  \frac{\sum_{j=1}^{d} \lambda_j}{\sum_{j=1}^{D} \lambda_j} \ge \alpha
  $$
- **低维投影与近似重构（P22、P39）**：
  - 投影：$y = U^T(x - \bar{x}) \in \mathbb{R}^d$
  - 重构：$\hat{x} = U y + \bar{x} \in \mathbb{R}^D$

### 课件数值例题 1：二维两类样本的 PCA 降维完整手算（P21）

**题目**：已知两类二维样本：
- $\omega_1 = \{(-5,-5)^T,\ (-5,-4)^T,\ (-4,-5)^T,\ (-5,-6)^T,\ (-6,-5)^T\}$
- $\omega_2 = \{(5,5)^T,\ (5,6)^T,\ (6,5)^T,\ (5,4)^T,\ (4,5)^T\}$

试用 PCA 变换做一维特征提取（$D=2 \to d=1$）。

**完整手算步骤**：

1. **计算先验概率与自相关矩阵 $R$**（顺带验证总体均值 $\bar{x} = \mathbf{0}$，故此时 $R = C_X$）：
   $$
   \hat{P}(\omega_1) = \hat{P}(\omega_2) = \frac{5}{10} = \frac{1}{2}
   $$
   先计算第 1 类样本外积之和：
   - $(-5,-5)^T(-5,-5) = \begin{pmatrix}25 & 25\\25 & 25\end{pmatrix}$
   - $(-5,-4)^T(-5,-4) = \begin{pmatrix}25 & 20\\20 & 16\end{pmatrix}$
   - $(-4,-5)^T(-4,-5) = \begin{pmatrix}16 & 20\\20 & 25\end{pmatrix}$
   - $(-5,-6)^T(-5,-6) = \begin{pmatrix}25 & 30\\30 & 36\end{pmatrix}$
   - $(-6,-5)^T(-6,-5) = \begin{pmatrix}36 & 30\\30 & 25\end{pmatrix}$

   求和得 $\begin{pmatrix}127 & 125\\125 & 127\end{pmatrix}$，除以 $5$ 得 $R_1 = \begin{pmatrix}25.4 & 25\\25 & 25.4\end{pmatrix}$。由中心对称性知 $R_2 = R_1$，故混合自相关矩阵：
   $$
   R = \frac{1}{2} R_1 + \frac{1}{2} R_2 = \begin{pmatrix} 25.4 & 25 \\ 25 & 25.4 \end{pmatrix}
   $$

2. **求 $R$ 的特征值与单位特征向量**：
   $$
   \lvert R - \lambda I \rvert = (25.4 - \lambda)^2 - 25^2 = (25.4 - \lambda - 25)(25.4 - \lambda + 25) = (0.4 - \lambda)(50.4 - \lambda) = 0
   $$
   解得：
   $$
   \lambda_1 = 50.4, \qquad \lambda_2 = 0.4
   $$
   （第一主成分贡献率高达 $\frac{50.4}{50.4+0.4} = \frac{50.4}{50.8} \approx 99.21\%$！）

   - 当 $\lambda_1 = 50.4$：$(R - 50.4 I)\vec{t}_1 = \begin{pmatrix}-25 & 25\\25 & -25\end{pmatrix}\vec{t}_1 = \mathbf{0} \implies t_{11} = t_{12}$，归一化得：
     $$
     \vec{t}_1 = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 \\ 1 \end{pmatrix}
     $$
   - 当 $\lambda_2 = 0.4$：$(R - 0.4 I)\vec{t}_2 = \begin{pmatrix}25 & 25\\25 & 25\end{pmatrix}\vec{t}_2 = \mathbf{0} \implies t_{21} = -t_{22}$，归一化得：
     $$
     \vec{t}_2 = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 \\ -1 \end{pmatrix}
     $$

3. **选取最大特征值 $\lambda_1$ 对应的 $\vec{t}_1$ 构造变换矩阵并投影**：
   $$
   U = [\vec{t}_1] = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 \\ 1 \end{pmatrix}, \qquad y = U^T \vec{x} = \frac{1}{\sqrt{2}}(x_1 + x_2)
   $$
   逐个样本代入计算：
   - $\omega_1$ 类：
     $$
     \left\{-\frac{10}{\sqrt{2}},\ -\frac{9}{\sqrt{2}},\ -\frac{9}{\sqrt{2}},\ -\frac{11}{\sqrt{2}},\ -\frac{11}{\sqrt{2}}\right\}
     $$
   - $\omega_2$ 类：
     $$
     \left\{\frac{10}{\sqrt{2}},\ \frac{11}{\sqrt{2}},\ \frac{11}{\sqrt{2}},\ \frac{9}{\sqrt{2}},\ \frac{9}{\sqrt{2}}\right\}
     $$
   两类在一维主成分轴 $y$ 上完全线性可分（$\omega_1$ 全在 $[-11/\sqrt{2}, -9/\sqrt{2}]$，$\omega_2$ 全在 $[9/\sqrt{2}, 11/\sqrt{2}]$，原点 $y=0$ 即可完美分隔）。

> [!WARNING] 课件 P21 排版检查
> 原课件 P21 左侧列出 $\vec{y}_1^{(1)} = -10/\sqrt{2}, \vec{y}_5^{(1)} = -11/\sqrt{2}$ 均带负号，但下方集合 $\omega_1$ 的印刷体负号极淡（易误看成正号）。经手算核验，$\omega_1$ 五个一维投影值**全部为负**。

---

## 17.3 K-L 变换方法（P23–P32）

### 最优描述的 K-L 变换与最小均方误差证明（P23–P25）

**K-L 变换**（Karhunen-Loève Transform）源自随机向量的正交级数展开（K-L 展开）。

设 $D$ 维随机向量 $\vec{x} \in \mathbb{R}^D$ 用完备正交归一向量系 $\{\vec{u}_1, \vec{u}_2, \dots, \vec{u}_D\}$（满足 $\vec{u}_i^T \vec{u}_j = \delta_{ij}$）展开：

$$
\vec{x} = \sum_{j=1}^{D} c_j \vec{u}_j, \qquad c_j = \vec{u}_j^T \vec{x}
$$

（课件 P23–P24 以无限维形式写作 $\sum_{j=1}^{\infty}$，对有限 $D$ 维向量求和上限即 $D$。）

若仅保留前 $d$ 项（$d < D$）近似表示 $\vec{x}$：

$$
\hat{\vec{x}} = \sum_{j=1}^{d} c_j \vec{u}_j
$$

#### 最小均方误差（MSE）最优性严格证明（P23–P24）

截断误差向量为 $\vec{x} - \hat{\vec{x}} = \sum_{j=d+1}^{D} c_j \vec{u}_j$。利用正交归一性 $\vec{u}_i^T \vec{u}_j = \delta_{ij}$，均方误差为：

$$
\begin{aligned}
e &= E\left[(\vec{x} - \hat{\vec{x}})^T (\vec{x} - \hat{\vec{x}})\right] \\
  &= E\left[\left(\sum_{j=d+1}^{D} c_j \vec{u}_j\right)^T \left(\sum_{k=d+1}^{D} c_k \vec{u}_k\right)\right] \\
  &= E\left[\sum_{j=d+1}^{D} c_j^2\right] = E\left[\sum_{j=d+1}^{D} \vec{u}_j^T \vec{x}\vec{x}^T \vec{u}_j\right] \\
  &= \sum_{j=d+1}^{D} \vec{u}_j^T E[\vec{x}\vec{x}^T] \vec{u}_j = \sum_{j=d+1}^{D} \vec{u}_j^T R \vec{u}_j
\end{aligned}
$$

其中 $R = E[\vec{x}\vec{x}^T]$ 称为 K-L 变换的**产生矩阵**（Generating Matrix）。

> [!WARNING] 课件 P23 笔误勘误
> 课件 P23 右上首行写成 $e = E[(\vec{x}-\hat{\vec{x}})(\vec{x}-\hat{\vec{x}})^T]$（外积为矩阵而非标量），但紧接着下一行即正确使用内积 $(\sum c_j \vec{u}_j)^T (\sum c_j \vec{u}_j)$。正确定义应为标量内积 $e = E[(\vec{x}-\hat{\vec{x}})^T(\vec{x}-\hat{\vec{x}})]$。

要在正交归一约束下最小化 $e$：

$$
\min \ e = \sum_{j=d+1}^{D} \vec{u}_j^T R \vec{u}_j, \qquad \text{s.t.}\quad \vec{u}_j^T \vec{u}_j = 1 \quad (\forall j)
$$

构造拉格朗日函数：

$$
g(\vec{u}) = \sum_{j=d+1}^{D} \vec{u}_j^T R \vec{u}_j - \sum_{j=d+1}^{D} \lambda_j (\vec{u}_j^T \vec{u}_j - 1)
$$

对各 $\vec{u}_j$ 求偏导并令为零：

$$
\frac{\partial g(\vec{u})}{\partial \vec{u}_j} = 2(R - \lambda_j I)\vec{u}_j = \mathbf{0} \implies R \vec{u}_j = \lambda_j \vec{u}_j \quad (j = d+1, \dots, D)
$$

代回均方误差表达式：

$$
e = \sum_{j=d+1}^{D} \vec{u}_j^T (\lambda_j \vec{u}_j) = \sum_{j=d+1}^{D} \lambda_j
$$

> [!IMPORTANT] 结论
> 为使截断均方误差 $e = \sum_{j=d+1}^{D} \lambda_j$ 最小，应将产生矩阵 $R$ 的特征值按从大到小排序 $\lambda_1 \ge \lambda_2 \ge \dots \ge \lambda_d \ge \dots \ge \lambda_D$，**丢弃最小的 $D-d$ 个特征值对应的特征向量，保留前 $d$ 个最大特征值对应的特征向量**构成新空间基底 $U = [\vec{u}_1, \dots, \vec{u}_d]$，新特征为 $c_j = \vec{u}_j^T \vec{x}\ (j=1,\dots,d)$。

**K-L 变换的四大性质（P24）**：
1. **最佳压缩表示（能量最集中 / 均方误差最小）**：在所有 $d$ 维正交线性投影中，K-L 变换的重构均方误差最小、保留能量（二阶矩/方差之和 $\sum_{j=1}^d \lambda_j$）最大；
2. **去相关性**：变换后的新特征分量互不相关（产生矩阵在对角化后为 $\Lambda$）；
3. **表示熵最小（熵压缩性）**：用 K-L 坐标系表示原数据，各分量方差分布最不均匀，对应熵最小；
4. **总体熵最小**：按特征值排序并选取对应 K-L 坐标来表示原数据时，总体表示熵最小。

> [!TIP] K-L 变换与分类的关系（P25 几何图要点）
> P25 给出了一个极其关键的警示：如图所示，若两类 $\omega_1, \omega_2$ 呈平行椭圆分布（$P(\omega_1)=P(\omega_2)=0.5$），按**总体方差/自相关阵**方向 $P_{K\text{-}L}$ 投影，两类未必能取得最大分离；沿类别垂线方向投影（$\Phi_2$）甚至完全重叠不可分。
> - 当原特征已零均值（或只用混合协方差阵 $C_X$）时，**最优描述 K-L 变换与 PCA 完全等价**；
> - 但 K-L 变换可以通过**更换产生矩阵 $R$**（如用 $S_W$、$S_B$ 或按先验加权的 $R = \sum_{i=1}^c P(\omega_i) E[\vec{x}_i \vec{x}_i^T]$）来引入类别信息，实现**有监督特征提取**！

### 运用 DKLT 消除两类问题的特征相关性（自习，P26–P29）

对于两类问题（协方差阵分别为 $S_{\omega_1}$ 和 $S_{\omega_2}$），**离散 K-L 变换（DKLT）** 可构造一个联合变换矩阵 $W$，同时将两类特征分量**去相关**（同时对角化两个协方差阵）：

```mermaid
flowchart LR
    A["原始样本 x<br/>(ω1: S_ω1, ω2: S_ω2)"] -->|"Step 1: U^T S_ω1 U = Λ1<br/>y^(1) = U^T x"| B["对 ω1 去相关<br/>(椭圆旋转对齐坐标轴)"]
    B -->|"Step 2: 白化 B = U Λ1^{-1/2}<br/>ỹ^(1) = Λ1^{-1/2} U^T x"| C["ω1 协方差变单位阵 I<br/>ω2 协方差变 S̃_ω2 = B^T S_ω2 B"]
    C -->|"Step 3: 求 S̃_ω2 特征阵 V<br/>z = V^T ỹ = W^T x"| D["ω1 协方差仍为 V^T I V = I<br/>ω2 协方差变对角阵 Λ2"]
```

逐步推导：
- **Step 1（消除 $\omega_1$ 相关性，P26）**：对 $S_{\omega_1}$ 特征分解得正交特征向量阵 $U$ 和特征值对角阵 $\Lambda_1$，满足 $U^T S_{\omega_1} U = \Lambda_1 = \mathrm{diag}(\lambda_1^{(1)}, \dots, \lambda_D^{(1)})$。作变换 $\vec{y}^{(1)} = U^T \vec{x}$，则 $\omega_1$ 分量互不相关。
- **Step 2（白化变换 Whitening，P27）**：令 $\tilde{\vec{y}}^{(1)} = \Lambda_1^{-1/2} \vec{y}^{(1)} = \Lambda_1^{-1/2} U^T \vec{x} = B^T \vec{x}$，其中**白化变换矩阵** $B = U \Lambda_1^{-1/2}$。几何上相当于按各轴标准差的倒数缩放坐标，**将 $\omega_1$ 的椭圆等密度线整形成圆**：
  $$
  B^T S_{\omega_1} B = \Lambda_1^{-1/2} (U^T S_{\omega_1} U) \Lambda_1^{-1/2} = \Lambda_1^{-1/2} \Lambda_1 \Lambda_1^{-1/2} = I
  $$
- **Step 3（消除 $\omega_2$ 相关性，P28–P29）**：计算白化后第 2 类的协方差阵 $\tilde{S}_{\omega_2} = B^T S_{\omega_2} B$，求其正交特征向量阵 $V$（$V^T \tilde{S}_{\omega_2} V = \Lambda_2$）。构造最终变换矩阵：
  $$
  W = B V = U \Lambda_1^{-1/2} V \implies \vec{z} = W^T \vec{x} = V^T \Lambda_1^{-1/2} U^T \vec{x}
  $$
  检验两类在新空间 $\vec{z}$ 中的协方差：
  - 对 $\omega_1$：$W^T S_{\omega_1} W = V^T (B^T S_{\omega_1} B) V = V^T I V = I$（单位阵，各分量不相关且方差全为 $1$）；
  - 对 $\omega_2$：$W^T S_{\omega_2} W = V^T \tilde{S}_{\omega_2} V = \Lambda_2$（对角阵，各分量不相关！）。

  随后可根据 $\Lambda_2$ 的对角元素偏离 $1$ 的程度（即两类在各轴上的方差差异 / 鉴别力）选取最有利的 $d$ 个分量降维。

> [!WARNING] 课件 P28 推导小笔误勘误
> P28 底部推导写出 $z^T z = x^T U \Lambda_1^{-1} U^T x = x\,\mathrm{diag}(1/\lambda_1^{(1)}, \dots, 1/\lambda_D^{(1)})\,x$，漏掉了正交矩阵 $U, U^T$（仅在已旋转坐标系 $y^{(1)} = U^T x$ 下才有 $(y^{(1)})^T \Lambda_1^{-1} y^{(1)} = \sum_j (y_j^{(1)})^2 / \lambda_j^{(1)}$）。

### 基于总类内离差矩阵 $S_W$ 的特征提取（P30）

若希望**从类均值中提取判别信息**（类间离散度尽量大、类内离散度尽量小），可采取两步法：
1. 以**总类内离差矩阵** $S_W = \sum_{i=1}^c P_i \Sigma_i$ 为产生矩阵做 K-L 变换，得到特征值与正交特征向量：$S_W \vec{u}_i = \lambda_i \vec{u}_i$（注意 $\lambda_i = \vec{u}_i^T S_W \vec{u}_i$），由此消除整体类内相关性。
2. 在新坐标轴 $\vec{u}_i$ 上，用类间离散度 $S_B = \sum_{i=1}^c P(\omega_i)(\vec{\mu}_i - \vec{\mu})(\vec{\mu}_i - \vec{\mu})^T$ 与类内离散度之比构造判据函数：
   $$
   J(y_i) = \frac{\vec{u}_i^T S_B \vec{u}_i}{\vec{u}_i^T S_W \vec{u}_i} = \frac{\vec{u}_i^T S_B \vec{u}_i}{\lambda_i}, \qquad y_i = \vec{u}_i^T \vec{x}
   $$
3. 按 $J(y_1) \ge J(y_2) \ge \dots \ge J(y_D)$ 排序，取前 $d$ 个最大 $J(\cdot)$ 对应的 $\vec{u}_i$ 组成变换矩阵 $W$，得到 $\vec{y} = W^T \vec{x}$。

### 依据 $S_W, S_B$ 作 DKLT 的最优压缩方法（自习，P31–P32）

上述 P30 方法只在 $S_W$ 的特征轴中挑方向，未做旋转组合；更优的做法是对 $(S_W, S_B)$ 做**两次 K-L 变换（即白化 + 二次特征分解）**：

1. **步骤 1（对 $S_W$ 白化）**：求对称正定阵 $S_W$ 的特征值对角阵 $\Lambda$ 和正交特征向量阵 $U$，构造白化矩阵 $B = U \Lambda^{-1/2}$，使：
   $$
   B^T S_W B = \Lambda^{-1/2} U^T S_W U \Lambda^{-1/2} = I
   $$
2. **步骤 2（对白化后的类间阵 $\tilde{S}_B$ 作第二次 K-L 变换）**：计算：
   $$
   \tilde{S}_B = B^T S_B B = \Lambda^{-1/2} U^T S_B U \Lambda^{-1/2}
   $$
   对实对称阵 $\tilde{S}_B$ 特征分解得正交阵 $V$ 使 $V^T \tilde{S}_B V = \tilde{\Lambda}$。
   因 $S_B$ 是 $c$ 个外积的加权和且 $\sum_{i=1}^c P_i (\vec{\mu}_i - \vec{\mu}) = \mathbf{0}$，故 **$\mathrm{rank}(S_B) \le c - 1$**，$\tilde{S}_B$ 最多只有 $d \le c - 1$ 个非零特征值。
3. 取这 $d$ 个非零特征值对应的特征向量组成 $V_d = [\vec{v}_1, \dots, \vec{v}_d]$，得到**不损失类均值判别信息而又达到最小维数**的最优变换矩阵：
   $$
   W = B V_d = U \Lambda^{-1/2} V_d \qquad \left(\text{即 } W^T = V_d^T \Lambda^{-1/2} U^T\right)
   $$

> [!IMPORTANT] 与 Fisher 线性判别的等价性（P32）
> - 当 $c = 2$（两类问题）时，$\mathrm{rank}(\tilde{S}_B) = 1$，只能压缩到 $d = 1$ 维；**该方法求得的投影方向与 Fisher 线性判别 $W_F = S_W^{-1}(\vec{\mu}_1 - \vec{\mu}_2)$ 完全一致**（仅差一个正标量倍数）！
> - 当 $c > 2$（多类问题）时，它恰好等价于 **多类 LDA（线性判别分析）**！

> [!NOTE] 课件 P31 符号笔误提示
> 课件 P31 说明文字中两次将 $\Lambda^{-1/2}$ 误印为 $\Lambda^{1/2}$（写成 $V^T \Lambda^{\frac{1}{2}} U^T S_B U \Lambda^{\frac{1}{2}} V = \tilde{\Lambda}$），但主公式与 P32 小结均正确印为 $\Lambda^{-\frac{1}{2}}$。

---

## 17.4 实例分析（P33–P49）

### 课件数值例题 2：基于总类内离差矩阵 $S_W$ 的特征提取（P33）

**题目**：两类问题，先验概率相等 $P(\omega_1) = P(\omega_2) = 0.5$，类均值向量 $\vec{\mu}_1 = [4, 2]^T,\ \vec{\mu}_2 = [-4, -2]^T$，类协方差阵：
$$
\Sigma_1 = \begin{pmatrix} 3 & 1 \\ 1 & 3 \end{pmatrix}, \qquad \Sigma_2 = \begin{pmatrix} 4 & 2 \\ 2 & 4 \end{pmatrix}
$$
要求用 P30 方法将特征从 2 维压缩到 1 维。

**完整手算**：

1. **求总类内离差矩阵 $S_W$**：
   $$
   S_W = \frac{1}{2}\Sigma_1 + \frac{1}{2}\Sigma_2 = \frac{1}{2}\begin{pmatrix} 7 & 3 \\ 3 & 7 \end{pmatrix} = \begin{pmatrix} 3.5 & 1.5 \\ 1.5 & 3.5 \end{pmatrix}
   $$
2. **对 $S_W$ 特征值分解**：
   $$
   \lvert S_W - \lambda I \rvert = (3.5 - \lambda)^2 - 1.5^2 = (2 - \lambda)(5 - \lambda) = 0 \implies \lambda_1 = 5,\quad \lambda_2 = 2
   $$
   对应单位特征向量：
   $$
   \vec{u}_1 = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 \\ 1 \end{pmatrix} \approx \begin{pmatrix} 0.7071 \\ 0.7071 \end{pmatrix}, \qquad
   \vec{u}_2 = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 \\ -1 \end{pmatrix} \approx \begin{pmatrix} 0.7071 \\ -0.7071 \end{pmatrix}
   $$
   即 $\Lambda = \begin{pmatrix} 5 & 0 \\ 0 & 2 \end{pmatrix}$，$U = \begin{pmatrix} 0.7071 & 0.7071 \\ 0.7071 & -0.7071 \end{pmatrix}$。
3. **求类间离差矩阵 $S_B$**：
   总体均值 $\vec{\mu} = \frac{1}{2}\vec{\mu}_1 + \frac{1}{2}\vec{\mu}_2 = [0, 0]^T$，故：
   $$
   S_B = \frac{1}{2}\begin{pmatrix} 4 \\ 2 \end{pmatrix}\begin{pmatrix} 4 & 2 \end{pmatrix} + \frac{1}{2}\begin{pmatrix} -4 \\ -2 \end{pmatrix}\begin{pmatrix} -4 & -2 \end{pmatrix} = \begin{pmatrix} 16 & 8 \\ 8 & 4 \end{pmatrix}
   $$
4. **计算各轴的判据函数 $J(y_i) = \dfrac{\vec{u}_i^T S_B \vec{u}_i}{\lambda_i}$**：
   - 对 $\vec{u}_1$：$\vec{u}_1^T S_B \vec{u}_1 = \frac{1}{2}(1,1)\begin{pmatrix}16 & 8\\8 & 4\end{pmatrix}\begin{pmatrix}1\\1\end{pmatrix} = \frac{1}{2}(24+12) = 18 \implies J(y_1) = \dfrac{18}{5} = \mathbf{3.6}$
   - 对 $\vec{u}_2$：$\vec{u}_2^T S_B \vec{u}_2 = \frac{1}{2}(1,-1)\begin{pmatrix}16 & 8\\8 & 4\end{pmatrix}\begin{pmatrix}1\\-1\end{pmatrix} = \frac{1}{2}(8-4) = 2 \implies J(y_2) = \dfrac{2}{2} = \mathbf{1.0}$
5. **决策**：因 $J(y_1) = 3.6 > J(y_2) = 1.0$，选取 $\vec{u}_1 = [0.707, 0.707]^T$ 作为一维特征空间的坐标轴。

### 课件数值例题 3：依据 $S_W, S_B$ 作 DKLT 最优压缩（P34）

**题目**：数据同例题 2，求依据 $S_W, S_B$ 作两次 DKLT 最优压缩的结果。

**完整手算**：

1. **计算白化变换矩阵 $B = U \Lambda^{-1/2}$**：
   $\Lambda^{-1/2} = \begin{pmatrix} 1/\sqrt{5} & 0 \\ 0 & 1/\sqrt{2} \end{pmatrix} \approx \begin{pmatrix} 0.4472 & 0 \\ 0 & 0.7071 \end{pmatrix}$，故：
   $$
   B = U \Lambda^{-1/2} = \begin{pmatrix} 1/\sqrt{10} & 1/2 \\ 1/\sqrt{10} & -1/2 \end{pmatrix} \approx \begin{pmatrix} 0.3162 & 0.5 \\ 0.3162 & -0.5 \end{pmatrix}
   $$
2. **计算白化后的类间离差阵 $\tilde{S}_B = B^T S_B B$**：
   先算 $S_B B = \begin{pmatrix} 16 & 8 \\ 8 & 4 \end{pmatrix}\begin{pmatrix} 1/\sqrt{10} & 1/2 \\ 1/\sqrt{10} & -1/2 \end{pmatrix} = \begin{pmatrix} 24/\sqrt{10} & 4 \\ 12/\sqrt{10} & 2 \end{pmatrix}$，再左乘 $B^T$：
   $$
   \tilde{S}_B = B^T S_B B = \begin{pmatrix} 36/10 & 6/\sqrt{10} \\ 6/\sqrt{10} & 1 \end{pmatrix} = \begin{pmatrix} 3.6 & 1.8974 \\ 1.8974 & 1 \end{pmatrix}
   $$
   （验证：$\mathrm{tr}(\tilde{S}_B) = 4.6$，$\det(\tilde{S}_B) = 3.6 \times 1 - 3.6 = 0$，秩为 $1$！）
3. **对 $\tilde{S}_B$ 特征分解**：
   特征值方程 $\lambda(\lambda - 4.6) = 0 \implies \tilde{\lambda}_1 = 4.6,\ \tilde{\lambda}_2 = 0$，即 $\tilde{\Lambda} = \begin{pmatrix} 4.6 & 0 \\ 0 & 0 \end{pmatrix}$。
   对非零特征值 $\tilde{\lambda}_1 = 4.6$，由 $(\tilde{S}_B - 4.6 I)\vec{v} = \mathbf{0}$ 得 $-v_1 + \frac{6}{\sqrt{10}} v_2 = 0 \implies \vec{v} \propto \begin{pmatrix} 6/\sqrt{10} \\ 1 \end{pmatrix} = \begin{pmatrix} 1.8974 \\ 1 \end{pmatrix}$。归一化（模长 $\sqrt{3.6+1} = \sqrt{4.6} \approx 2.1448$）：
   $$
   \vec{v} = \begin{pmatrix} \sqrt{3.6/4.6} \\ \sqrt{1/4.6} \end{pmatrix} \approx \begin{pmatrix} \mathbf{0.8847} \\ \mathbf{0.4663} \end{pmatrix}
   $$
4. **合成最终压缩变换矩阵 $W = B \vec{v}$**：
   $$
   W = B \vec{v} = \begin{pmatrix} 0.3162 & 0.5 \\ 0.3162 & -0.5 \end{pmatrix} \begin{pmatrix} 0.8847 \\ 0.4663 \end{pmatrix} = \begin{pmatrix} 0.2798 + 0.2331 \\ 0.2798 - 0.2331 \end{pmatrix} = \begin{pmatrix} \mathbf{0.5129} \\ \mathbf{0.0466} \end{pmatrix}
   $$
5. **验算与 Fisher 线性判别完全等价**：
   $$
   W_F = S_W^{-1}(\vec{\mu}_1 - \vec{\mu}_2) = \frac{1}{3.5^2 - 1.5^2}\begin{pmatrix} 3.5 & -1.5 \\ -1.5 & 3.5 \end{pmatrix}\begin{pmatrix} 8 \\ 4 \end{pmatrix} = \frac{1}{10}\begin{pmatrix} 22 \\ 2 \end{pmatrix} = \begin{pmatrix} 2.2 \\ 0.2 \end{pmatrix}
   $$
   比值 $\frac{0.5129}{2.2} = \frac{0.0466}{0.2} = 0.2331$，两方向**完全重合**！且新判据值 $J(W) = \tilde{\lambda}_1 = 4.6 > 3.6$（显著优于例题 2 仅在 $S_W$ 主轴中挑选的结果）。

> [!WARNING] 课件 P34 数值笔误勘误
> 课件 P34 将特征向量印作 $\vec{v} = \begin{bmatrix} 0.884 \\ 0.446 \end{bmatrix}$（验证模长平方 $0.884^2 + 0.446^2 = 0.9804 \ne 1$），正确值应为 $\begin{bmatrix} 0.8847 \\ 0.4663 \end{bmatrix}$（系 `0.466` 误排为 `0.446`）。有趣的是，课件紧接着算出的 $W = \begin{bmatrix} 0.512 \\ 0.046 \end{bmatrix}$ 反而是用正确值 `0.466` 截断三位小数得到的（若真用 `0.446` 会算出 `[0.503, 0.057]^T`）。

### Eigenfaces 特征脸人脸识别与高维加速技巧（P35–P49）

PCA 最著名的经典应用是 **Turk & Pentland (1991)** 提出的 **Eigenfaces（特征脸 / 本征脸）** 人脸识别算法。

#### 1. 基本流程（P35–P43）

设共有 $N$ 幅训练人脸图像，每幅 $W_{\text{img}} \times H_{\text{img}}$ 图像拉直为 $M = W_{\text{img}} \cdot H_{\text{img}}$ 维列向量 $\{X_1, X_2, \dots, X_N\}$（如 $200\times 200 \implies M = 40{,}000$）：
1. **求平均脸（Mean Face）**：$\bar{X} = \frac{1}{N} \sum_{i=1}^{N} X_i$；
2. **中心化与协方差矩阵**：$C_X = \frac{1}{N} \sum_{i=1}^{N} (X_i - \bar{X})(X_i - \bar{X})^T \in \mathbb{R}^{M \times M}$（本质即对零均值偏差 $X - \bar{X}$ 计算自相关阵 $R$，见 P38“注意 1”）；
3. **特征分解与特征脸子空间**：求 $C_X$ 的特征值 $\lambda_1 \ge \lambda_2 \ge \dots$ 与特征向量 $\vec{u}_i$（还原回图像尺寸即呈人脸轮廓，称“特征脸”），取前 $d$ 个组成 $U = (\vec{u}_1, \dots, \vec{u}_d) \in \mathbb{R}^{M \times d}$；
4. **测试投影（P39“注意 2”）**：对新图像 $x$，先减平均脸再投影得 $d$ 维 **KL 分解系数**：
   $$
   \vec{y} = U^T (x - \bar{x}) \in \mathbb{R}^d
   $$
   例如从 $40{,}000$ 维压缩到 $200$ 维即可用于最近邻分类；
5. **图像重构**：$\hat{x} = U \vec{y} + \bar{x} = \bar{x} + \sum_{j=1}^d y_j \vec{u}_j$。保留特征向量越多，细节恢复越好（P40、P48）。

#### 2. 核心工程技巧：SVD / Gram 小矩阵加速特征分解（P44–P46）

记图像分辨率为 $N \times N$（向量维数 $N^2$），样本数为 $M$（通常 $M \ll N^2$，例如 $M=400$ 张 $200\times 200$ 人脸，$N^2 = 40{,}000$）。令中心化样本矩阵为：

$$
X = \begin{bmatrix} \vec{x}_1 - \vec{\mu} & \vec{x}_2 - \vec{\mu} & \cdots & \vec{x}_M - \vec{\mu} \end{bmatrix} \in \mathbb{R}^{N^2 \times M}
$$

总体散布/协方差矩阵 $\Sigma = \frac{1}{M} X X^T$ 维度高达 $N^2 \times N^2$（如 $40000 \times 40000$），直接特征分解计算量爆炸（$O(N^6)$）！

**解决之道**：改求维度极小的 $M \times M$ 矩阵 $R = X^T X$ 的特征值与单位特征向量（满足 $X^T X \vec{v}_i = \lambda_i \vec{v}_i$，$\|\vec{v}_i\| = 1$）：

1. 两边同时左乘 $X$：
   $$
   X(X^T X \vec{v}_i) = \lambda_i X \vec{v}_i \implies (X X^T)(X \vec{v}_i) = \lambda_i (X \vec{v}_i)
   $$
2. 令 $\vec{u}_i = \frac{1}{\sqrt{\lambda_i}} X \vec{v}_i$（验证单位范数：$\vec{u}_i^T \vec{u}_i = \frac{1}{\lambda_i} \vec{v}_i^T (X^T X \vec{v}_i) = \frac{\lambda_i}{\lambda_i} \vec{v}_i^T \vec{v}_i = 1$！），则 $\vec{u}_i$ 正是 $X X^T$（以及 $\Sigma = \frac{1}{M} X X^T$）对应非零特征值的**归一化本征脸**！
3. 因为 $\mathrm{rank}(\Sigma) = \mathrm{rank}(X X^T) \le \min(N^2, M - 1)$，所以最多只有 $M-1$（课件上界写 $M$）个非零特征值；计算复杂度从 $O(N^6)$ 骤降至 $O(M^3)$。
4. 按特征值降序选前 $k$ 个本征脸，满足累计方差贡献率（P48）：
   $$
   \frac{\sum_{i=1}^{k} \lambda_i}{\sum_{i=1}^{M} \lambda_i} \ge \alpha \qquad (\text{如 } \alpha = 99\%)
   $$

> [!WARNING] 课件 P45 因子 $\frac{1}{M}$ 遗漏勘误
> P44 定义 $\Sigma = \frac{1}{M} X X^T$，但 P45 令 $R = X^T X$（未除 $M$），却把 $X X^T X \vec{v}_i = \lambda_i X \vec{v}_i$ 直接改写成 $\Sigma X \vec{v}_i = \lambda_i X \vec{v}_i$。
> **勘误**：若 $R = X^T X$，则 $\Sigma (X\vec{v}_i) = \frac{\lambda_i}{M} (X\vec{v}_i)$（特征值相差常数因子 $\frac{1}{M}$，但特征向量方向与累计贡献率比值完全不变！）；若令 $R = \frac{1}{M} X^T X$，两者特征值才严格相等。

---

## 核心方法横向对比：PCA vs K-L 变换 vs LDA/Fisher

| 对比维度 | PCA（主成分分析） | K-L 变换（一般意义） | LDA / Fisher 判别（及基于 $S_W,S_B$ 的 DKLT） |
|---|---|---|---|
| **监督性** | **无监督**（不使用类别标签） | 可无监督，也可通过选取产生矩阵引入监督信息 | **有监督**（显式利用类别标签构造 $S_W, S_B$） |
| **优化目标** | 最大化投影方差 / 最小化重构 MSE | 最小化正交展开截断 MSE（去相关、最小熵） | 最大化类间离差与类内离差之比（如 $\frac{\lvert W^T S_B W\rvert}{\lvert W^T S_W W\rvert}$） |
| **分解矩阵** | 总体协方差矩阵 $C_X$ | 产生矩阵 $R$（可取 $E[xx^T]$、$C_X$、$S_W$ 等） | $S_W^{-1} S_B$（或白化后的 $\tilde{S}_B = B^T S_B B$） |
| **与 PCA 等价条件** | — | 当 $E[\vec{x}] = \mathbf{0}$（或 $R = C_X$）时与 PCA 等价 | 一般**不等价**；只有类均值方向恰好与主方差方向一致时才重合 |
| **基向量正交性** | 欧氏空间标准正交（$U^T U = I$） | 欧氏空间标准正交（对对称产生阵） | 一般**非欧氏正交**，但满足 **$S_W$-正交**（$W^T S_W W = I$） |
| **最大降维维数 $d$** | $d \le \min(D, N-1)$ | 取决于产生矩阵秩 | **$d \le \min(D, c-1)$**（受限于类别数 $c$） |
| **典型缺陷** | 主方差方向未必有利于分类（如类别平行窄带分布） | 若选错产生矩阵，可能丢掉判别性弱方差方向 | 依赖类内协方差相同假设；非高斯/多峰分布效果变差；小样本时 $S_W$ 奇异（常先 PCA 再 LDA，即 Fisherfaces） |

---

## 本章复习要点与自测

### 复习清单
- 特征提取 vs 特征选择；线性变换 $\vec{y} = W^T \vec{x}$ 及维数关系。
- 散度矩阵变换公式 $S_W^* = W^T S_W W,\ S_B^* = W^T S_B W$，以及 $J_1, J_2, J_3, J_5$ 的统一最优解 $S_W^{-1}S_B$（注意 $S_W^{-1}S_B$ 一般不对称）。
- PCA 的最大方差推导、去相关性质、累计贡献率选维、中心化投影与重构公式。
- K-L 变换的最小均方误差最优性证明与四大性质；与 PCA 的关系。
- 二维两类 PCA 例题（P21）、基于 $S_W$ 的特征提取（P33）、基于 $S_W,S_B$ 的 DKLT（P34，与 Fisher 等价）。
- Eigenfaces 高维加速推导（$XX^T$ 与 $X^T X$ 特征值关系及 $\vec{u}_i = \frac{1}{\sqrt{\lambda_i}} X \vec{v}_i$）。

### 自测题（附详答）

**1. （概念辨析）PCA 与 K-L 变换在什么情况下完全等价？它们与 LDA/Fisher 判别最本质的区别是什么？**

<details>
<summary>展开参考解答</summary>

- **PCA 与 K-L 变换等价条件**：K-L 变换使用产生矩阵 $R = E[\vec{x}\vec{x}^T]$（自相关阵），PCA 使用协方差矩阵 $C_X = E[(\vec{x}-\bar{\vec{x}})(\vec{x}-\bar{\vec{x}})^T]$。当原始随机向量**零均值**（或经过**中心化/去均值预处理**），或直接取 $R = C_X$ 时，两者数学形式、特征分解与降维结果完全等价。此外，K-L 变换还可以通过改取其他产生矩阵（如 $S_W$）实现有监督提取。
- **与 LDA/Fisher 的本质区别**：PCA 是**无监督**的，追求全局数据**方差最大化/重构均方误差最小**，可能丢弃方差虽小但判别力强的方向；LDA/Fisher 是**有监督**的，追求**类间散度大、类内散度小**（分解 $S_W^{-1}S_B$），但最多只能降到 $c-1$ 维，且特征向量满足 $S_W$-正交而非欧氏正交。

</details>

**2. （证明题）设 $D$ 维零均值随机向量 $\vec{x}$ 用正交归一基 $\{\vec{u}_1, \dots, \vec{u}_D\}$ 展开，截断至前 $d$ 项 $\hat{\vec{x}} = \sum_{j=1}^d (\vec{u}_j^T \vec{x})\vec{u}_j$。请证明最小化均方误差 $E[\|\vec{x}-\hat{\vec{x}}\|^2]$ 的最优基由协方差阵 $C = E[\vec{x}\vec{x}^T]$ 的前 $d$ 个最大特征值对应的特征向量组成，并给出最小误差表达式。**

<details>
<summary>展开参考解答</summary>

误差为 $\vec{x} - \hat{\vec{x}} = \sum_{j=d+1}^D c_j \vec{u}_j$，其中 $c_j = \vec{u}_j^T \vec{x}$。由正交归一性 $\vec{u}_i^T \vec{u}_j = \delta_{ij}$：
$$
e = E\left[\|\vec{x}-\hat{\vec{x}}\|^2\right] = E\left[\sum_{j=d+1}^D c_j^2\right] = \sum_{j=d+1}^D \vec{u}_j^T E[\vec{x}\vec{x}^T] \vec{u}_j = \sum_{j=d+1}^D \vec{u}_j^T C \vec{u}_j
$$
在约束 $\vec{u}_j^T \vec{u}_j = 1$ 下构造拉格朗日函数 $L = \sum_{j=d+1}^D \vec{u}_j^T C \vec{u}_j - \sum_{j=d+1}^D \lambda_j (\vec{u}_j^T \vec{u}_j - 1)$。令 $\frac{\partial L}{\partial \vec{u}_j} = 2(C - \lambda_j I)\vec{u}_j = \mathbf{0}$，得 $C\vec{u}_j = \lambda_j \vec{u}_j$。代入得 $e = \sum_{j=d+1}^D \lambda_j$。将特征值降序排列 $\lambda_1 \ge \dots \ge \lambda_D$，舍弃最小 $D-d$ 个特征向量（保留前 $d$ 个最大特征值对应的特征向量），可使误差取最小值 $e_{\min} = \sum_{j=d+1}^D \lambda_j$。

</details>

**3. （计算题）已知 4 个已中心化的二维样本 $\vec{x}_1=(2,1)^T, \vec{x}_2=(-2,-1)^T, \vec{x}_3=(1,2)^T, \vec{x}_4=(-1,-2)^T$。求协方差阵 $C = \frac{1}{4}\sum x_i x_i^T$，提取第一主成分并计算第一主成分的方差贡献率与样本投影值。**

<details>
<summary>展开参考解答</summary>

1. 协方差阵：
   $$
   C = \frac{1}{4}\left[\begin{pmatrix}4&2\\2&1\end{pmatrix} + \begin{pmatrix}4&2\\2&1\end{pmatrix} + \begin{pmatrix}1&2\\2&4\end{pmatrix} + \begin{pmatrix}1&2\\2&4\end{pmatrix}\right] = \frac{1}{4}\begin{pmatrix}10&8\\8&10\end{pmatrix} = \begin{pmatrix}2.5&2\\2&2.5\end{pmatrix}
   $$
2. 特征值：$(2.5-\lambda)^2 - 4 = 0 \implies \lambda_1 = 4.5,\ \lambda_2 = 0.5$。
3. 第一主成分方向：$\vec{u}_1 = \frac{1}{\sqrt{2}}(1, 1)^T$；方差贡献率：$\frac{4.5}{4.5+0.5} = 90\%$。
4. 投影值 $y_i = \vec{u}_1^T \vec{x}_i$：依次为 $\frac{3}{\sqrt{2}},\ -\frac{3}{\sqrt{2}},\ \frac{3}{\sqrt{2}},\ -\frac{3}{\sqrt{2}}$。

</details>

**4. （辨析题）在 3 类分类问题中，原始特征维数为 $D = 50$，共有 $N = 100$ 个样本。若分别使用 PCA 和多类 LDA（基于 $S_W, S_B$ 的 DKLT）降维，各自最多能得到多少个非零特征值对应的有效维度？**

<details>
<summary>展开参考解答</summary>

- **PCA**：协方差矩阵 $C_X$ 的秩最多为 $\min(D, N-1) = \min(50, 99) = 50$（因中心化引入 1 个线性约束 $\sum (x_i - \bar{x}) = 0$），故最多有 **50** 个非零特征值。
- **LDA / 基于 $S_W, S_B$ 的 DKLT**：因为 $S_B = \sum_{i=1}^c P_i (\mu_i - \mu)(\mu_i - \mu)^T$ 满足 $\sum_{i=1}^c P_i(\mu_i - \mu) = \mathbf{0}$，其秩最多为 $c - 1 = 3 - 1 = \mathbf{2}$，故最多只能提取 **2** 个有效判别维度。

</details>

**5. （工程题）有 $M = 100$ 张尺寸为 $100 \times 100$ 的灰度人脸图像做 Eigenfaces 训练。写出中心化矩阵 $X$ 的尺寸、直接分解 $\Sigma = \frac{1}{M}XX^T$ 的矩阵大小、改用 Gram 矩阵加速时的矩阵大小，以及如何由小矩阵的单位特征向量 $\vec{v}_i$ 还原归一化的特征脸 $\vec{u}_i$。**

<details>
<summary>展开参考解答</summary>

- 每幅图拉直为 $100 \times 100 = 10{,}000$ 维，故 $X \in \mathbb{R}^{10000 \times 100}$；
- 直接分解 $\Sigma = \frac{1}{M}XX^T$ 需分解 **$10{,}000 \times 10{,}000$** 矩阵；
- 改用 $R = \frac{1}{M}X^T X$（或 $X^T X$）只需分解 **$100 \times 100$** 矩阵；
- 求得 $X^T X \vec{v}_i = \lambda_i \vec{v}_i$（$\|\vec{v}_i\|=1, \lambda_i > 0$）后，归一化的特征脸为：
  $$
  \vec{u}_i = \frac{1}{\sqrt{\lambda_i}} X \vec{v}_i
  $$
  （若使用的是 $R = \frac{1}{M} X^T X$ 的特征值 $\mu_i = \lambda_i/M$，则相应写 $\vec{u}_i = \frac{1}{\sqrt{M \mu_i}} X \vec{v}_i$。）验证 $\|\vec{u}_i\|^2 = \frac{1}{\lambda_i} \vec{v}_i^T X^T X \vec{v}_i = 1$。

</details>
