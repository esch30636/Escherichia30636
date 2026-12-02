# -*- coding: utf-8 -*-
import os
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = r"D:\Escherichia30636\自动控制原理\现代控制\模拟试卷A"
FIG_DIR = os.path.join(BASE_DIR, "figures")

COMMON_CSS = r"""
@page {
  size: A4;
  margin: 15mm 17mm 17mm 17mm;
  @bottom-center {
    content: "第 " counter(page) " 页 / 共 " counter(pages) " 页";
    font-family: "SimSun", "Songti SC", "Microsoft YaHei", serif;
    font-size: 9.5pt;
  }
}
* { box-sizing: border-box; }
body {
  font-family: "Times New Roman", "SimSun", "NSimSun", "Microsoft YaHei", serif;
  font-size: 11pt;
  line-height: 1.55;
  color: #000;
  margin: 0;
  padding: 0;
}
.header {
  text-align: center;
  margin-bottom: 10px;
}
.header .sub {
  font-size: 14pt;
  font-weight: bold;
  letter-spacing: 1px;
}
.header .title {
  font-size: 17pt;
  font-weight: bold;
  margin-top: 4px;
}
.meta-table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 12px 0;
  font-size: 11pt;
}
.meta-table td {
  padding: 3px 4px;
}
.line-fill {
  display: inline-block;
  border-bottom: 1px solid #000;
  min-width: 130px;
  height: 1em;
}
.score-grid {
  width: 100%;
  border-collapse: collapse;
  margin: 8px 0 14px 0;
  text-align: center;
  font-size: 10.5pt;
}
.score-grid th, .score-grid td {
  border: 1px solid #000;
  padding: 5px 8px;
  height: 28px;
}
.z-table-wrap {
  text-align: center;
  margin: 8px 0 16px 0;
}
.z-table-title {
  font-weight: bold;
  margin-bottom: 4px;
  font-size: 10.5pt;
}
.z-table {
  width: 92%;
  margin: 0 auto;
  border-collapse: collapse;
  text-align: center;
  font-size: 10pt;
}
.z-table th, .z-table td {
  border: 1px solid #000;
  padding: 6px 6px;
}
.q-block {
  margin-bottom: 18px;
  page-break-inside: avoid;
}
.q-head {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 6px;
}
.q-scorebox {
  border-collapse: collapse;
  font-size: 9.5pt;
  text-align: center;
  flex-shrink: 0;
}
.q-scorebox td {
  border: 1px solid #000;
  padding: 2px 8px;
}
.q-scorebox tr:nth-child(2) td {
  height: 22px;
}
.q-text {
  flex: 1;
}
.fig-box {
  text-align: center;
  margin: 6px 0 2px 0;
}
.fig-box img {
  max-width: 72%;
  height: auto;
}
.page-break {
  page-break-before: always;
}
ol.subq {
  margin: 4px 0 4px 0;
  padding-left: 24px;
}
ol.subq li {
  margin-bottom: 3px;
}
.ans-sec {
  margin-bottom: 14px;
  padding-bottom: 8px;
  border-bottom: 1px dashed #bbb;
  page-break-inside: avoid;
}
.ans-sec h3 {
  font-size: 12.5pt;
  margin: 0 0 6px 0;
  border-left: 3.5px solid #000;
  padding-left: 8px;
}
.katex-display {
  margin: 0.45em 0 !important;
}
"""

KATEX_HEAD = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>
"""

def scorebox_html(title_html):
    return f"""
    <table class="q-scorebox">
      <tr><td>得分</td><td>评卷人</td></tr>
      <tr><td></td><td></td></tr>
    </table>
    <div class="q-text">{title_html}</div>
    """

EXAM_BODY = r"""
<div class="header">
  <div class="sub">2026 年 —— 2027 学年度第 二 学期</div>
  <div class="title">本科生课程考试模拟试卷（A 卷）</div>
</div>

<table class="meta-table">
  <tr>
    <td>课程名称：<u><b>&nbsp;自动控制原理（二）&nbsp;</b></u></td>
    <td>考试形式：&#9632;开卷 &nbsp;&nbsp; &#9633;闭卷</td>
  </tr>
  <tr>
    <td>专业及班级：<span class="line-fill"></span></td>
    <td>学号：<span class="line-fill"></span></td>
  </tr>
  <tr>
    <td>姓名：<span class="line-fill"></span></td>
    <td>考试时间：120 分钟</td>
  </tr>
</table>

<table class="score-grid">
  <tr><th>题号</th><th>一</th><th>二</th><th>三</th><th>四</th><th>五</th><th>六</th><th>七</th><th>总分</th></tr>
  <tr><td>分数</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
</table>

<div class="z-table-wrap">
  <div class="z-table-title">Table of Z-transform</div>
  <table class="z-table">
    <tr>
      <td>$E(s)$</td><td>$1$</td><td>$\dfrac{1}{s}$</td><td>$\dfrac{1}{s^2}$</td>
      <td>$\dfrac{1}{s+a}$</td><td>$\dfrac{1}{(s+a)^2}$</td>
    </tr>
    <tr>
      <td>$e(t)$</td><td>$\delta(t)$</td><td>$1(t)$</td><td>$t$</td>
      <td>$e^{-at}$</td><td>$te^{-at}$</td>
    </tr>
    <tr>
      <td>$E(z)$</td><td>$1$</td><td>$\dfrac{z}{z-1}$</td><td>$\dfrac{Tz}{(z-1)^2}$</td>
      <td>$\dfrac{z}{z-e^{-aT}}$</td><td>$\dfrac{Tze^{-aT}}{(z-e^{-aT})^2}$</td>
    </tr>
  </table>
</div>

<div class="q-block">
  <div class="q-head">
    __SCOREBOX_1__
  </div>
  <ol class="subq" style="list-style-type: none; padding-left: 16px;">
    <li>(1) Obtain the closed-loop pulse transfer function $\Phi(z) = \dfrac{C(z)}{R(z)}$.</li>
    <li>(2) Determine the stable range of $k$.</li>
    <li>(3) If $k = 2$, obtain the steady-state error $e(\infty)$ for $r(t) = 1(t) + 2t$.</li>
  </ol>
  <div class="fig-box"><img src="figures/fig_q1_block.png"></div>
</div>

<div class="q-block">
  <div class="q-head">
    __SCOREBOX_2__
  </div>
  <div class="fig-box"><img src="figures/fig_q2_block.png"></div>
</div>

<div class="page-break"></div>

<div class="q-block">
  <div class="q-head">
    __SCOREBOX_3__
  </div>
  <div class="fig-box"><img src="figures/fig_q3_block.png"></div>
</div>

<div class="q-block" style="margin-top: 24px;">
  <div class="q-head">
    __SCOREBOX_4__
  </div>
  <div class="fig-box"><img src="figures/fig_q4_block.png"></div>
</div>

<div class="page-break"></div>

<div class="q-block">
  <div class="q-head">
    __SCOREBOX_5__
  </div>
  <ol class="subq" style="list-style-type: none; padding-left: 16px;">
    <li>(1) Obtain the state equation (状态方程) of the system.</li>
    <li>(2) Solve this state equation (求解状态方程) for $x(t)$.</li>
  </ol>
</div>

<div class="q-block" style="margin-top: 22px;">
  <div class="q-head">
    __SCOREBOX_6__
  </div>
  <ol class="subq" style="list-style-type: none; padding-left: 16px;">
    <li>(1) Find the state transition matrix (状态转移矩阵) $\Phi(t) = e^{At}$.</li>
    <li>(2) Determine the range of $a$ that ensures complete observability (完全能观性) of the system.</li>
  </ol>
</div>

<div class="q-block" style="margin-top: 22px;">
  <div class="q-head">
    __SCOREBOX_7__
  </div>
  <ol class="subq" style="list-style-type: none; padding-left: 16px;">
    <li>(1) Establish its corresponding state-space representation in controllable canonical form (能控标准型).</li>
    <li>(2) Design a state feedback control law $u = -Kx + v$ (状态反馈) so that the closed-loop transfer function satisfies
    $$\Phi(s) = \frac{s-2}{(s+1)(s+4)}.$$
    (P.S.: State feedback does not change the zeros of the original system —— 状态反馈不改变原系统的零点)</li>
    <li>(3) Draw the state variable diagram (状态变量图) of the closed-loop system with state feedback.</li>
  </ol>
</div>
"""

EXAM_BODY = (
    EXAM_BODY
    .replace("__SCOREBOX_1__", scorebox_html(r'''<b>1.（20 分）</b> The discrete-time system is shown in the following figure, where the plant transfer function is
    $$G(s) = \frac{k}{s(0.2s+1)}, \qquad T = 0.2\,\text{s}.$$
    (Note: $e^{-1} \approx 0.368$)'''))
    .replace("__SCOREBOX_2__", scorebox_html(r'''<b>2.（10 分）</b> The structure of a discrete-time control system is shown in the following figure, where
    $$G(z) = \frac{0.4 z^{-1}(1 + 0.25 z^{-1})(1 + 1.2 z^{-1})}{(1 - z^{-1})(1 - 0.5 z^{-1})(1 - 0.1 z^{-1})}.$$
    Design a deadbeat controller $D(z)$ (最少拍控制器) for unit step input $r(t) = 1(t)$ that satisfies physical realizability and internal stability requirements.'''))
    .replace("__SCOREBOX_3__", scorebox_html(r'''<b>3.（10 分）</b> The nonlinear system is shown in the following figure, with $r(t) = 0$, $k > 0$, and $T > 0$. The nonlinear element is a saturation characteristic (linear slope $1$, breakpoint $a = 1$, saturation level $M = 3$). Design parameters $k$ and $T$ such that the system exhibits self-oscillation (自激振荡) with amplitude $A = 2$ and frequency $\omega = 2\,\text{rad/s}$.<br>
    <i>Hint</i>: For $A > a$, the describing function of the saturation element is $N(A) = \dfrac{2M}{\pi a}\left(\arcsin\dfrac{a}{A} + \dfrac{a}{A}\sqrt{1 - \left(\dfrac{a}{A}\right)^2}\right)$.'''))
    .replace("__SCOREBOX_4__", scorebox_html(r'''<b>4.（15 分）</b> Consider the nonlinear system shown in the following figure, where the ideal relay parameter is $M = 0.5$. The initial conditions are $c(0) = 0$ and $\dot{c}(0) = 0$, and the input is $r(t) = 2.5 \times 1(t)$. Draw the phase trajectory (相轨迹) in the $c\text{--}\dot{c}$ plane, indicating key coordinates and direction of motion.'''))
    .replace("__SCOREBOX_5__", scorebox_html(r'''<b>5.（15 分）</b> If the state transition matrix (状态转移矩阵) $\Phi(t)$ of a state-space system $(A, B, C)$ is
    $$\Phi(t) = \begin{bmatrix} 3e^{-2t} - 2e^{-3t} & e^{-2t} - e^{-3t} \\[4pt] -6e^{-2t} + 6e^{-3t} & -2e^{-2t} + 3e^{-3t} \end{bmatrix},$$
    the input vector is $B = \begin{bmatrix} 0 \\ 1 \end{bmatrix}$, the system's initial states are $x_1(0) = 1$, $x_2(0) = 0$, and the input is $u(t) = 1(t)$.'''))
    .replace("__SCOREBOX_6__", scorebox_html(r'''<b>6.（10 分）</b> Consider the following state-space representation:
    $$\begin{cases} \dot{x} = \begin{bmatrix} -2 & 1 \\ 3 & 0 \end{bmatrix} x + \begin{bmatrix} 1 \\ 0 \end{bmatrix} u \\[10pt] y = \begin{bmatrix} 1 & a \end{bmatrix} x \end{cases}$$'''))
    .replace("__SCOREBOX_7__", scorebox_html(r'''<b>7.（20 分）</b> Assume the transfer function (传递函数) of a system is
    $$G(s) = \frac{(s-2)(s+1)}{(s+2)(s-1)(s+3)}.$$'''))
)

ANS_BODY = r"""
<div class="header">
  <div class="title">自动控制原理（二）模拟试卷（A 卷）参考答案与解析</div>
</div>

<div class="ans-sec">
  <h3>第 1 题（20 分）</h3>
  <p><b>(1) 闭环脉冲传递函数</b></p>
  <p>带零阶保持器（ZOH）的开环脉冲传递函数为 $G_0(z) = (1 - z^{-1})\mathcal{Z}\!\left[\dfrac{G(s)}{s}\right]$。将 $\dfrac{G(s)}{s}$ 展开为部分分式：</p>
  $$\frac{G(s)}{s} = \frac{k}{s^2(0.2s+1)} = \frac{5k}{s^2(s+5)} = k\left(\frac{1}{s^2} - \frac{1}{5s} + \frac{1}{5(s+5)}\right)$$
  <p>查 Z 变换表并代入 $T = 0.2$、$e^{-5T} = e^{-1} \approx 0.368$，乘以 $1 - z^{-1} = \dfrac{z-1}{z}$ 得：</p>
  $$G_0(z) = k\left[\frac{0.2}{z-1} - \frac{1}{5} + \frac{z-1}{5(z-0.368)}\right] = \frac{k(0.0736z + 0.0528)}{(z-1)(z-0.368)}$$
  <p>故闭环脉冲传递函数为：</p>
  $$\Phi(z) = \frac{G_0(z)}{1+G_0(z)} = \frac{k(0.0736z + 0.0528)}{z^2 + (0.0736k - 1.368)z + (0.368 + 0.0528k)}$$

  <p><b>(2) 稳定范围</b></p>
  <p>特征方程 $D(z) = z^2 + (0.0736k - 1.368)z + (0.368 + 0.0528k) = 0$。由二阶 Jury 判据：</p>
  <ol>
    <li>$D(1) = 0.1264k > 0 \implies k > 0$；</li>
    <li>$D(-1) = 2.736 - 0.0208k > 0 \implies k < 131.54$；</li>
    <li>$|a_0| < 1 \implies 0.368 + 0.0528k < 1 \implies k < \dfrac{0.632}{0.0528} \approx 11.97$。</li>
  </ol>
  <p>取交集得系统稳定的参数范围为 $\boxed{0 < k < 11.97}$。</p>

  <p><b>(3) 稳态误差</b></p>
  <p>当 $k = 2$ 时，系统为 I 型系统，$K_p = \infty \implies e_{ss,\text{step}} = 0$；速度误差系数为：</p>
  $$K_v = \frac{1}{T}\lim_{z \to 1}(z-1)G_0(z) = \frac{1}{0.2} \cdot \frac{2(0.0736 + 0.0528)}{1 - 0.368} = 2.0$$
  <p>对于斜坡分量 $2t$，稳态误差 $e_{ss,\text{ramp}} = \dfrac{2}{K_v} = 1$，故总稳态误差 $\boxed{e(\infty) = 1}$。</p>
</div>

<div class="ans-sec">
  <h3>第 2 题（10 分）</h3>
  <p>被控对象 $G(z)$ 含一拍延迟 $z^{-1}$、单位圆外零点 $z_1 = -1.2$（因子 $1 + 1.2z^{-1}$）以及单位圆上极点 $p_1 = 1$（因子 $1 - z^{-1}$）。对单位阶跃输入 $R(z) = \dfrac{1}{1-z^{-1}}$，取最低阶次闭环函数：</p>
  $$\Phi(z) = b z^{-1}(1 + 1.2 z^{-1}), \qquad \Phi_e(z) = (1 - z^{-1})(1 + c z^{-1})$$
  <p>由 $\Phi(z) + \Phi_e(z) = 1$ 比较系数得 $b + c - 1 = 0$ 且 $1.2b - c = 0$，解得 $b = \dfrac{5}{11}$，$c = \dfrac{6}{11}$。</p>
  <p>代入 $D(z) = \dfrac{\Phi(z)}{\Phi_e(z)G(z)}$ 约去公因子得：</p>
  $$D(z) = \frac{12.5(1 - 0.5z^{-1})(1 - 0.1z^{-1})}{11(1 + 0.25z^{-1})\left(1 + \frac{6}{11}z^{-1}\right)} = \frac{12.5 - 7.5z^{-1} + 0.625z^{-2}}{11 + 8.75z^{-1} + 1.5z^{-2}}$$
  <p>系统在第 2 拍达到无差稳态。</p>
</div>

<div class="ans-sec">
  <h3>第 3 题（10 分）</h3>
  <p>当 $a = 1,\, M = 3,\, A = 2$ 时，$\dfrac{a}{A} = \dfrac{1}{2}$，代入饱和特性描述函数：</p>
  $$N(2) = \frac{2 \times 3}{\pi \times 1}\left(\frac{\pi}{6} + \frac{1}{2}\cdot\frac{\sqrt{3}}{2}\right) = 1 + \frac{3\sqrt{3}}{2\pi} \approx 1.8270$$
  <p>线性部分 $G(j\omega) = \dfrac{k}{-\omega^2(1 + 2T) + j\omega(2 - \omega^2 T)}$。由 $\mathrm{Im}[G(j\omega)] = 0$ 且 $\omega = 2$ 得：</p>
  $$2 - 4T = 0 \implies \boxed{T = 0.5}$$
  <p>此时 $\mathrm{Re}[G(j2)] = -\dfrac{k}{8} = -\dfrac{1}{N(2)}$，解得：</p>
  $$\boxed{k = \frac{16\pi}{2\pi + 3\sqrt{3}} \approx 4.3788}$$
</div>

<div class="page-break"></div>

<div class="ans-sec">
  <h3>第 4 题（15 分）</h3>
  <p>系统运动方程为 $\ddot{c} = r - c - M\,\mathrm{sgn}(\dot{c}) = 2.5 - c - 0.5\,\mathrm{sgn}(\dot{c})$：</p>
  <ol>
    <li>当 $\dot{c} > 0$ 时，$\ddot{c} = 2 - c$，积分得圆方程 $(c - 2)^2 + \dot{c}^2 = R_1^2$。由初值 $(0, 0)$ 得 $R_1 = 2$，相轨迹沿上半圆顺时针运动至切换点 $(4, 0)$。</li>
    <li>在 $(4, 0)$ 处 $\ddot{c} = 2.5 - 4 = -1.5 < 0$，轨迹进入下半平面（$\dot{c} < 0$）。此时 $\ddot{c} = 3 - c$，积分得 $(c - 3)^2 + \dot{c}^2 = R_2^2$。代入 $(4, 0)$ 得 $R_2 = 1$，相轨迹沿下半圆顺时针到达 $(2, 0)$。</li>
    <li>在 $(2, 0)$ 处 $|r - c| = |2.5 - 2| = 0.5 \le M$，静摩擦将系统锁死在平衡位置 $(2, 0)$，运动停止。</li>
  </ol>
  <div class="fig-box"><img src="figures/fig_q4_ans_phase.png" style="max-width: 68%;"></div>
</div>

<div class="ans-sec">
  <h3>第 5 题（15 分）</h3>
  <p><b>(1) 状态方程</b>：由 $A = \dot{\Phi}(0)$ 求导并代入 $t=0$ 得 $A = \begin{bmatrix} 0 & 1 \\ -6 & -5 \end{bmatrix}$，故 $\dot{x} = \begin{bmatrix} 0 & 1 \\ -6 & -5 \end{bmatrix} x + \begin{bmatrix} 0 \\ 1 \end{bmatrix} u$。</p>
  <p><b>(2) 状态响应</b>：零输入响应 $x_{zi}(t) = \Phi(t)x(0) = \begin{bmatrix} 3e^{-2t} - 2e^{-3t} \\ -6e^{-2t} + 6e^{-3t} \end{bmatrix}$；零状态响应：</p>
  $$x_{zs}(t) = \int_0^t \begin{bmatrix} e^{-2\sigma} - e^{-3\sigma} \\ -2e^{-2\sigma} + 3e^{-3\sigma} \end{bmatrix} d\sigma = \begin{bmatrix} \frac{1}{6} - \frac{1}{2}e^{-2t} + \frac{1}{3}e^{-3t} \\[4pt] e^{-2t} - e^{-3t} \end{bmatrix}$$
  <p>总响应：$x(t) = \begin{bmatrix} \frac{1}{6} + \frac{5}{2}e^{-2t} - \frac{5}{3}e^{-3t} \\[4pt] -5e^{-2t} + 5e^{-3t} \end{bmatrix}$。</p>
</div>

<div class="ans-sec">
  <h3>第 6 题（10 分）</h3>
  <p><b>(1) 状态转移矩阵</b>：$\det(sI - A) = (s-1)(s+3)$，部分分式展开并取拉氏反变换得：</p>
  $$\Phi(t) = \begin{bmatrix} \frac{1}{4}e^t + \frac{3}{4}e^{-3t} & \frac{1}{4}e^t - \frac{1}{4}e^{-3t} \\[6pt] \frac{3}{4}e^t - \frac{3}{4}e^{-3t} & \frac{3}{4}e^t + \frac{1}{4}e^{-3t} \end{bmatrix}$$
  <p><b>(2) 能观性条件</b>：$\mathcal{O} = \begin{bmatrix} 1 & a \\ 3a-2 & 1 \end{bmatrix}$，$\det(\mathcal{O}) = -(a-1)(3a+1) \ne 0 \implies \boxed{a \ne 1 \text{ 且 } a \ne -\dfrac{1}{3}}$。</p>
</div>

<div class="ans-sec" style="border-bottom: none;">
  <h3>第 7 题（20 分）</h3>
  <p><b>(1) 能控标准型</b>：$G(s) = \dfrac{s^2 - s - 2}{s^3 + 4s^2 + s - 6}$，故</p>
  $$A = \begin{bmatrix} 0 & 1 & 0 \\ 0 & 0 & 1 \\ 6 & -1 & -4 \end{bmatrix}, \quad B = \begin{bmatrix} 0 \\ 0 \\ 1 \end{bmatrix}, \quad C = \begin{bmatrix} -2 & -1 & 1 \end{bmatrix}$$
  <p><b>(2) 状态反馈设计</b>：期望闭环特征多项式为 $p_*(s) = (s+1)^2(s+4) = s^3 + 6s^2 + 9s + 4$。比较 $\det(sI - A + BK) = s^3 + (4 + k_3)s^2 + (1 + k_2)s + (-6 + k_1)$ 的系数得 $\boxed{K = [10,\ 8,\ 2]}$。</p>
  <p><b>(3) 闭环状态变量图</b>：$\dot{x}_3 = -4x_1 - 9x_2 - 6x_3 + v$，$y = -2x_1 - x_2 + x_3$。</p>
  <div class="fig-box"><img src="figures/fig_q7_ans_sv.png" style="max-width: 82%;"></div>
</div>
"""

def build_html(title, body):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{title}</title>
{KATEX_HEAD}
<style>{COMMON_CSS}</style>
</head>
<body>
{body}
</body>
</html>"""

def render_pdf(html_path, pdf_path):
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page()
        page.goto(f"file:///{html_path.replace(os.sep, '/')}", wait_until="networkidle")
        page.evaluate("""() => {
            renderMathInElement(document.body, {
                delimiters: [
                    {left: '$$', right: '$$', display: true},
                    {left: '$', right: '$', display: false},
                    {left: '\\\\[', right: '\\\\]', display: true},
                    {left: '\\\\(', right: '\\\\)', display: false}
                ],
                throwOnError: false
            });
        }""")
        page.wait_for_function("() => document.fonts.ready.then(() => document.querySelectorAll('.katex').length > 5)")
        page.wait_for_timeout(800)
        page.pdf(path=pdf_path, format="A4", print_background=True, prefer_css_page_size=True)
        browser.close()

if __name__ == "__main__":
    exam_html = os.path.join(BASE_DIR, "_tmp_exam.html")
    ans_html = os.path.join(BASE_DIR, "_tmp_ans.html")
    exam_pdf = os.path.join(BASE_DIR, "模拟试卷A_试题.pdf")
    ans_pdf = os.path.join(BASE_DIR, "模拟试卷A_参考答案.pdf")

    with open(exam_html, "w", encoding="utf-8") as f:
        f.write(build_html("自动控制原理（二）模拟试卷（A 卷）", EXAM_BODY))
    with open(ans_html, "w", encoding="utf-8") as f:
        f.write(build_html("自动控制原理（二）模拟试卷（A 卷）参考答案", ANS_BODY))

    render_pdf(exam_html, exam_pdf)
    render_pdf(ans_html, ans_pdf)
    os.remove(exam_html)
    os.remove(ans_html)
    print("PDFs exported successfully:", exam_pdf, ans_pdf)
