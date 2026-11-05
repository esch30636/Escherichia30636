# -*- coding: utf-8 -*-
"""生成《传感技术》四张考场可照画的示意图（PNG + SVG）。

对应 2025 回忆版：
  q2-differential.png   Q2 差动结构抑制共模噪声
  q6-capacitor.png      Q6 单极板 vs 差动电容
  q7-bridge.png         Q7 单臂电桥 vs 双臂（半桥）电桥
  q8-charge-amp.png     Q8 电荷放大器原理电路与密勒等效电路

用法：D:/Applications/Anaconda3/python.exe make_figs.py
"""

import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle

plt.rcParams.update({
    'font.sans-serif': ['Microsoft YaHei'],
    'axes.unicode_minus': False,
    'mathtext.fontset': 'cm',
    'font.size': 12,
})

INK = '#1a1a1a'
ACC = '#1f5fa8'
GREY = '#666666'
LW = 1.8
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- 基础绘图
def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect('equal', adjustable='box')
    ax.axis('off')
    return fig, ax


def line(ax, x1, y1, x2, y2, lw=LW, color=INK, ls='-'):
    ax.add_line(Line2D([x1, x2], [y1, y2], lw=lw, color=color, ls=ls,
                       solid_capstyle='round'))


def arrow(ax, x1, y1, x2, y2, lw=LW, color=INK, ms=15):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>',
                                 mutation_scale=ms, lw=lw, color=color,
                                 shrinkA=0, shrinkB=0))


def dim(ax, x1, y1, x2, y2, color=GREY):
    """双向尺寸线"""
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='<|-|>',
                                 mutation_scale=9, lw=1.1, color=color,
                                 shrinkA=0, shrinkB=0))


def resistor(ax, x, y, orient='v', label='', w=0.22, h=0.75, color=INK, lw=LW,
             lab_dx=0.24):
    if orient == 'v':
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fill=False,
                               lw=lw, ec=color))
    else:
        ax.add_patch(Rectangle((x - h / 2, y - w / 2), h, w, fill=False,
                               lw=lw, ec=color))
    if label:
        ax.text(x + lab_dx, y, label, ha='left', va='center', fontsize=11)


def capacitor(ax, x, y, orient='v', label='', gap=0.16, plate=0.5, color=INK,
              lab_dx=0.28):
    if orient == 'v':
        line(ax, x - plate / 2, y + gap / 2, x + plate / 2, y + gap / 2,
             lw=2.4, color=color)
        line(ax, x - plate / 2, y - gap / 2, x + plate / 2, y - gap / 2,
             lw=2.4, color=color)
    else:
        line(ax, x + gap / 2, y - plate / 2, x + gap / 2, y + plate / 2,
             lw=2.4, color=color)
        line(ax, x - gap / 2, y - plate / 2, x - gap / 2, y + plate / 2,
             lw=2.4, color=color)
    if label:
        ax.text(x + lab_dx, y, label, ha='left', va='center', fontsize=11)


def isource(ax, x, y, label='', r=0.17):
    ax.add_patch(Circle((x, y), r, fill=False, lw=LW, ec=INK))
    ax.add_patch(FancyArrowPatch((x, y - 0.09), (x, y + 0.09),
                                 arrowstyle='-|>', mutation_scale=9,
                                 lw=1.3, color=INK))
    if label:
        ax.text(x - 0.26, y, label, ha='right', va='center', fontsize=11)


def battery(ax, x, y, label=''):
    """竖直导线上的电池符号"""
    line(ax, x - 0.28, y + 0.09, x + 0.28, y + 0.09, lw=2.8)
    line(ax, x - 0.15, y - 0.07, x + 0.15, y - 0.07, lw=2.8)
    if label:
        ax.text(x - 0.38, y, label, ha='right', va='center', fontsize=11)


def ground(ax, x, y):
    line(ax, x, y, x, y - 0.16, lw=1.5)
    for i, w in enumerate([0.32, 0.21, 0.10]):
        line(ax, x - w, y - 0.16 - 0.11 * i, x + w, y - 0.16 - 0.11 * i, lw=1.5)


def opamp(ax, x, y, h=1.9, w=1.45):
    ax.add_patch(Polygon([[x, y - h / 2], [x, y + h / 2], [x + w, y]],
                         closed=True, fill=False, lw=LW, ec=INK))
    ax.text(x + 0.30, y + 0.42, '−', ha='center', va='center', fontsize=14)
    ax.text(x + 0.30, y - 0.42, '+', ha='center', va='center', fontsize=14)
    ax.text(x + 0.62, y, '$-A_0$', ha='center', va='center', fontsize=10)


def save(fig, name):
    fig.tight_layout(pad=0.2)
    fig.savefig(os.path.join(HERE, name + '.png'), dpi=300,
                facecolor='white', bbox_inches='tight')
    fig.savefig(os.path.join(HERE, name + '.svg'),
                facecolor='white', bbox_inches='tight')
    plt.close(fig)


# ---------------------------------------------------------------- Q2
def fig_q2():
    fig, ax = canvas(10, 5.2)
    ax.text(5, 5.05, '差动结构抑制共模噪声', ha='center', va='top',
            fontsize=15, weight='bold')

    ax.text(0.15, 4.05, '$x_0+\\Delta x$', ha='left', va='center', fontsize=12)
    ax.text(0.15, 2.05, '$x_0-\\Delta x$', ha='left', va='center', fontsize=12)
    arrow(ax, 1.55, 4.0, 2.45, 4.0)
    arrow(ax, 1.55, 2.0, 2.45, 2.0)

    for y in (4.0, 2.0):
        ax.add_patch(Rectangle((2.45, y - 0.42), 1.35, 0.84, fill=True,
                               facecolor='#eef3fa', edgecolor=INK, lw=LW))
        ax.text(3.125, y, '$S$', ha='center', va='center', fontsize=13)

    ax.add_patch(Rectangle((2.12, 1.32), 2.05, 3.36, fill=False, ec=ACC,
                           lw=1.2, ls=(0, (4, 3))))
    ax.text(3.15, 4.76, '两路完全对称', ha='center', va='bottom', color=ACC,
            fontsize=9.5)

    line(ax, 3.80, 4.0, 6.38, 4.0)
    line(ax, 3.80, 2.0, 6.38, 2.0)

    # 噪声注入
    ax.add_patch(Circle((5.0, 4.0), 0.05, color=INK))
    ax.add_patch(Circle((5.0, 2.0), 0.05, color=INK))
    arrow(ax, 5.0, 3.0, 5.0, 3.92, lw=1.3, ms=10)
    arrow(ax, 5.0, 3.0, 5.0, 2.08, lw=1.3, ms=10)
    ax.text(5.22, 3.0, '$N_0$', ha='left', va='center', fontsize=12)
    ax.text(5.22, 2.72, '同相同量', ha='left', va='center', fontsize=9,
            color=GREY)

    # 相加器
    ax.add_patch(Circle((6.75, 3.0), 0.34, fill=True, facecolor='white',
                        edgecolor=INK, lw=LW))
    line(ax, 6.38, 4.0, 6.48, 3.24)
    line(ax, 6.38, 2.0, 6.48, 2.76)
    ax.text(6.55, 3.36, '+', ha='center', va='center', fontsize=13)
    ax.text(6.55, 2.64, '−', ha='center', va='center', fontsize=13)

    arrow(ax, 7.09, 3.0, 8.55, 3.0)
    ax.text(8.30, 3.16, '$y=2S\\Delta x$', ha='center', va='bottom',
            fontsize=12)

    ax.text(5, 0.92, '共模：$x_0$、温漂、电源波动、$N_0$ → 相减抵消',
            ha='center', va='center', fontsize=11)
    ax.text(5, 0.52, '差模：$\\Delta x$ → 加倍输出；'
                     '$y=S(x_1-x_2)+(N_1-N_2)=2S\\Delta x$',
            ha='center', va='center', fontsize=11)
    ax.text(5, 0.16, '前提：$S_1=S_2$；若两路不对称，共模抑制比下降',
            ha='center', va='center', fontsize=10, color=ACC)
    save(fig, 'q2-differential')


# ---------------------------------------------------------------- Q6
def fig_q6():
    fig, ax = canvas(12, 5.4)
    ax.text(6, 5.25, '单极板（单电容）与差动电容', ha='center', va='top',
            fontsize=15, weight='bold')

    # (a) 单极板
    ax.text(2.55, 4.95, '(a) 单极板', ha='center', va='top', fontsize=12)
    line(ax, 0.85, 4.15, 4.25, 4.15, lw=4.0)
    line(ax, 0.85, 2.65, 4.25, 2.65, lw=4.0, color=ACC)
    ax.text(4.38, 4.15, '定极板', ha='left', va='center', fontsize=11)
    ax.text(4.38, 2.65, '动极板', ha='left', va='center', fontsize=11, color=ACC)
    dim(ax, 2.55, 2.72, 2.55, 4.08)
    ax.text(2.55, 3.40, '$d_0-\\Delta d$', ha='center', va='center', fontsize=11,
            bbox=dict(fc='white', ec='none', pad=1.5))
    arrow(ax, 1.55, 2.55, 1.55, 3.05, lw=1.4, color=ACC, ms=11)
    ax.text(1.42, 2.80, '$\\Delta d$', ha='right', va='center', fontsize=10,
            color=ACC)
    ax.text(2.55, 1.85, '$C=\\dfrac{\\varepsilon A}{d_0-\\Delta d}$',
            ha='center', va='center', fontsize=12)

    # 分隔线
    line(ax, 5.85, 1.35, 5.85, 4.85, lw=0.9, color='#cccccc', ls=(0, (3, 3)))

    # (b) 差动
    ax.text(9.0, 4.95, '(b) 差动电容', ha='center', va='top', fontsize=12)
    x1, x2 = 7.0, 10.9
    ys = [4.35, 3.30, 2.25]      # 上定、中动、下定
    line(ax, x1, ys[0], x2, ys[0], lw=4.0)
    line(ax, x1, ys[1], x2, ys[1], lw=4.0, color=ACC)
    line(ax, x1, ys[2], x2, ys[2], lw=4.0)
    ax.text(x2 + 0.12, ys[0], '定极板', ha='left', va='center', fontsize=10)
    ax.text(x2 + 0.12, ys[1], '动极板', ha='left', va='center', fontsize=10,
            color=ACC)
    ax.text(x2 + 0.12, ys[2], '定极板', ha='left', va='center', fontsize=10)

    dim(ax, 8.05, ys[1] + 0.08, 8.05, ys[0] - 0.08)
    ax.text(8.05, (ys[0] + ys[1]) / 2, '$d_1=d_0-\\Delta d$', ha='center',
            va='center', fontsize=10,
            bbox=dict(fc='white', ec='none', pad=1.2))
    dim(ax, 8.05, ys[2] + 0.08, 8.05, ys[1] - 0.08)
    ax.text(8.05, (ys[1] + ys[2]) / 2, '$d_2=d_0+\\Delta d$', ha='center',
            va='center', fontsize=10,
            bbox=dict(fc='white', ec='none', pad=1.2))

    ax.text(11.55, (ys[0] + ys[1]) / 2, '$C_1$', ha='left', va='center', fontsize=12)
    ax.text(11.55, (ys[1] + ys[2]) / 2, '$C_2$', ha='left', va='center', fontsize=12)

    arrow(ax, 10.35, ys[1] + 0.02, 10.35, ys[1] + 0.55, lw=1.4, color=ACC, ms=11)
    ax.text(10.48, ys[1] + 0.30, '$\\Delta d$', ha='left', va='center',
            fontsize=10, color=ACC)

    # 结论
    ax.text(2.9, 0.95, '单极板：$K=\\dfrac{C_0}{d_0}$，'
                       '$\\delta=\\left|\\dfrac{\\Delta d}{d_0}\\right|$',
            ha='center', va='center', fontsize=12)
    ax.text(8.9, 0.95, '差动：$K=\\dfrac{2C_0}{d_0}$，'
                       '$\\delta=\\left(\\dfrac{\\Delta d}{d_0}\\right)^2$',
            ha='center', va='center', fontsize=12)
    ax.text(6, 0.38, '灵敏度 ×2；非线性由一次方降为二次方'
                     '（$\\Delta d/d_0=0.1$ 时 10% → 1%）',
            ha='center', va='center', fontsize=10.5, color=ACC)
    save(fig, 'q6-capacitor')


# ---------------------------------------------------------------- Q7
def draw_bridge(ax, cx, cy, working, title, formula):
    s = 1.30
    A = (cx, cy + s)
    B = (cx - s, cy)
    C = (cx, cy - s)
    D = (cx + s, cy)

    arms = [
        (A, B, 'R1', (-1.06, 0.58),
         '$R+\\Delta R$' if 'R1' in working else '$R$', 'right', 0.27),
        (B, C, 'R2', (-1.06, -0.58), '$R$', 'right', -0.27),
        (A, D, 'R3', (1.06, 0.58),
         '$R-\\Delta R$' if 'R3' in working else '$R$', 'left', 0.27),
        (D, C, 'R4', (1.06, -0.58), '$R$', 'left', -0.27),
    ]
    for (p, q, name, off, lab, ha, ndy) in arms:
        is_work = name in working
        line(ax, p[0], p[1], q[0], q[1], lw=3.0 if is_work else 1.8,
             color=ACC if is_work else INK)
        ax.text(cx + off[0], cy + off[1], lab, ha=ha, va='center',
                fontsize=10.5 if is_work else 10,
                color=ACC if is_work else INK)
        ax.text(cx + off[0], cy + off[1] + ndy, name, ha=ha, va='center',
                fontsize=8.5, color=GREY)

    # 节点
    for p in (A, B, C, D):
        ax.add_patch(Circle(p, 0.045, color=INK))
    ax.text(A[0] + 0.10, A[1] + 0.08, 'A', fontsize=10, ha='left', va='bottom')
    ax.text(C[0] + 0.10, C[1] - 0.08, 'C', fontsize=10, ha='left', va='top')
    ax.text(B[0] - 0.10, B[1] + 0.06, 'B', fontsize=10, ha='right', va='bottom')
    ax.text(D[0] + 0.10, D[1] + 0.06, 'D', fontsize=10, ha='left', va='bottom')

    # 电源 A—C（中心电池，占住 B—D 的中间缺口）
    line(ax, A[0], A[1], cx, cy + 0.10)
    line(ax, cx, cy - 0.10, C[0], C[1])
    line(ax, cx - 0.30, cy + 0.11, cx + 0.30, cy + 0.11, lw=3.0)
    line(ax, cx - 0.15, cy - 0.09, cx + 0.15, cy - 0.09, lw=3.0)
    ax.text(cx - 0.50, cy + 0.30, '$E$', ha='center', va='bottom', fontsize=11)

    # 输出 B—D（中心电压表，中间留缺口）
    line(ax, B[0], B[1], cx - 0.42, cy)
    line(ax, cx + 0.42, cy, cx + 0.55, cy)
    ax.add_patch(Circle((cx + 0.85, cy), 0.30, fill=True, facecolor='white',
                        edgecolor=INK, lw=LW))
    ax.text(cx + 0.85, cy, '$U_g$', ha='center', va='center', fontsize=9)
    line(ax, cx + 1.15, cy, D[0], D[1])

    ax.text(cx, cy + s + 0.55, title, ha='center', va='bottom',
            fontsize=11.5, weight='bold')
    ax.text(cx, cy - s - 0.95, formula, ha='center', va='top', fontsize=11)


def fig_q7():
    fig, ax = canvas(13, 7.0)
    ax.text(6.5, 6.90, '单臂电桥与双臂（半桥）电桥', ha='center', va='top',
            fontsize=15, weight='bold')
    draw_bridge(ax, 3.1, 4.25, {'R1'}, '(a) 单臂电桥',
                '$U_o=\\dfrac{E}{4}K\\varepsilon$，'
                '$\\delta=\\dfrac{K\\varepsilon}{2}$')
    draw_bridge(ax, 9.9, 4.25, {'R1', 'R3'}, '(b) 双臂电桥（半桥）',
                '$U_o=\\dfrac{E}{2}K\\varepsilon$，'
                '$\\delta=\\left(\\dfrac{K\\varepsilon}{2}\\right)^2$')
    ax.text(6.5, 0.28, '蓝色加粗 = 工作应变片；双臂 = 半桥，两相邻臂共用电源端、一增一减',
            ha='center', va='center', fontsize=10, color=ACC)
    save(fig, 'q7-bridge')


# ---------------------------------------------------------------- Q8
def draw_charge_amp(ax, x0, equiv=False):
    """x0 为面板左边界；equiv=True 画密勒等效电路"""
    ytop = 3.75
    yin = ytop + 0.42
    yplus = ytop - 0.42
    ygnd = 1.30

    if not equiv:
        branches = [(x0 + 0.60, 'q', '$q$'),
                    (x0 + 1.35, 'C', '$C_a$'),
                    (x0 + 2.15, 'R', '$R_a$')]
        node_x = x0 + 3.15
        cc_x = x0 + 3.62
        op_x = x0 + 4.05
        out_end = x0 + 6.30
    else:
        branches = [(x0 + 0.45, 'q', '$q$'),
                    (x0 + 1.15, 'C', '$C_a$'),
                    (x0 + 1.85, 'R', '$R_a$'),
                    (x0 + 2.55, 'C', "$C'$"),
                    (x0 + 3.25, 'R', "$R'$")]
        node_x = x0 + 3.60
        cc_x = x0 + 4.03
        op_x = x0 + 4.42
        out_end = x0 + 6.65

    # 输入节点与左侧并联支路
    line(ax, branches[0][0], yin, node_x, yin)
    ym = (yin + ygnd) / 2
    for xb, kind, lab in branches:
        line(ax, xb, yin, xb, ygnd)
        if kind == 'q':
            isource(ax, xb, ym, lab)
        elif kind == 'C':
            capacitor(ax, xb, ym, 'v', lab, lab_dx=0.18)
        else:
            resistor(ax, xb, ym, 'v', lab, lab_dx=0.18)

    # 电缆电容
    line(ax, node_x, yin, cc_x - 0.08, yin)
    capacitor(ax, cc_x, yin, 'h', plate=0.36)
    ax.text(cc_x, yin + 0.30, '$C_c$', ha='center', va='bottom', fontsize=10)
    line(ax, cc_x + 0.08, yin, op_x, yin)

    # 运放
    opamp(ax, op_x, ytop, h=1.9, w=1.45)
    line(ax, op_x, yplus, op_x, ygnd)
    ground(ax, op_x, ygnd)

    # 输出
    line(ax, op_x + 1.45, ytop, out_end - 0.15, ytop)
    arrow(ax, out_end - 0.25, ytop, out_end, ytop, ms=12)
    ax.text(out_end + 0.06, ytop, '$U_{SC}$', ha='left', va='center', fontsize=11)

    # 接地母线
    line(ax, branches[0][0], ygnd, op_x, ygnd)
    ground(ax, branches[1][0], ygnd)

    ax.text(op_x - 0.03, yin - 0.20, '$U_\\Sigma$', ha='right', va='top',
            fontsize=10)

    if not equiv:
        fb_out = x0 + 5.60
        fb_tap = op_x - 0.28
        y_rf = ytop + 1.80
        y_cf = ytop + 1.05
        line(ax, fb_tap, yin, fb_tap, y_rf)
        line(ax, fb_tap, y_rf, fb_out, y_rf)
        line(ax, fb_tap, y_cf, fb_out, y_cf)
        line(ax, fb_out, ytop, fb_out, y_rf)
        ax.add_patch(Circle((fb_tap, yin), 0.04, color=INK))
        resistor(ax, x0 + 4.45, y_rf, 'h', lab_dx=0.0)
        ax.text(x0 + 4.45, y_rf + 0.22, '$R_F$', ha='center', va='bottom',
                fontsize=10)
        capacitor(ax, x0 + 4.45, y_cf, 'h', plate=0.36)
        ax.text(x0 + 4.45, y_cf + 0.24, '$C_F$', ha='center', va='bottom',
                fontsize=10)
    else:
        ax.text(x0 + 3.05, 5.75, "$C'=(1+A_0)C_F$", ha='center', va='center',
                fontsize=10)
        ax.text(x0 + 3.05, 5.32, "$R'=R_F/(1+A_0)$", ha='center', va='center',
                fontsize=10)


def fig_q8():
    fig, ax = canvas(14, 7.2)
    ax.text(7, 7.05, '电荷放大器：原理电路与密勒等效电路', ha='center',
            va='top', fontsize=15, weight='bold')

    draw_charge_amp(ax, 0.15, equiv=False)
    draw_charge_amp(ax, 7.0, equiv=True)

    ax.text(3.6, 6.55, '(a) 原理电路', ha='center', va='center', fontsize=12,
            weight='bold')
    ax.text(10.6, 6.55, '(b) 密勒等效电路', ha='center', va='center',
            fontsize=12, weight='bold')

    line(ax, 6.95, 0.35, 6.95, 6.85, lw=0.9, color='#cccccc', ls=(0, (3, 3)))

    ax.text(3.6, 0.45, '反馈 $C_F\\parallel R_F$ 跨接在输入节点与输出端之间',
            ha='center', va='center', fontsize=9.5, color=GREY)
    ax.text(10.6, 0.45, '折算后 $U_{SC}\\approx -q/C_F$，与 $C_a$、$C_c$ 无关',
            ha='center', va='center', fontsize=9.5, color=GREY)
    save(fig, 'q8-charge-amp')


if __name__ == '__main__':
    fig_q2()
    fig_q6()
    fig_q7()
    fig_q8()
    print('figures written to', HERE)
