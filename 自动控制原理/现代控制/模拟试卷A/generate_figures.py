# -*- coding: utf-8 -*-
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch, Circle
import numpy as np

# 字体配置：优先使用系统中文字体，确保数学与中文混排清晰
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'stix'

OUT_DIR = r'D:\Escherichia30636\自动控制原理\现代控制\模拟试卷A\figures'
os.makedirs(OUT_DIR, exist_ok=True)


def draw_box(ax, cx, cy, w, h, text, fontsize=11, lw=1.2, fc='white'):
    rect = patches.Rectangle((cx - w/2, cy - h/2), w, h, linewidth=lw, edgecolor='black', facecolor=fc, zorder=3)
    ax.add_patch(rect)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fontsize, zorder=4)


def draw_sum(ax, cx, cy, r=0.28, signs=('+', '-'), lw=1.2):
    circ = Circle((cx, cy), r, linewidth=lw, edgecolor='black', facecolor='white', zorder=3)
    ax.add_patch(circ)
    d = r / np.sqrt(2)
    ax.plot([cx - d, cx + d], [cy - d, cy + d], 'k-', lw=0.9, zorder=4)
    ax.plot([cx - d, cx + d], [cy + d, cy - d], 'k-', lw=0.9, zorder=4)
    if signs[0]:
        ax.text(cx - r - 0.16, cy + 0.14, signs[0], ha='center', va='center', fontsize=10)
    if signs[1]:
        ax.text(cx + 0.16, cy - r - 0.18, signs[1], ha='center', va='center', fontsize=11)


def draw_arrow(ax, x1, y1, x2, y2, lw=1.2):
    arr = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=11,
                          linewidth=lw, color='black', shrinkA=0, shrinkB=0, zorder=2)
    ax.add_patch(arr)


def draw_line(ax, xs, ys, lw=1.2):
    ax.plot(xs, ys, 'k-', lw=lw, zorder=2)


def draw_sampler(ax, x_left, y, gap=0.45, T_label='T', lw=1.2):
    # 采样开关符号：左侧触点 + 斜向上开关臂
    ax.plot(x_left, y, 'ko', ms=3, zorder=4)
    ax.plot([x_left, x_left + gap * 0.85], [y, y + 0.25], 'k-', lw=lw, zorder=4)
    if T_label:
        ax.text(x_left + gap * 0.45, y - 0.24, T_label, ha='center', va='center', fontsize=10, style='italic')


def setup_ax(xlim, ylim, figsize):
    fig, ax = plt.subplots(figsize=figsize, dpi=300)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.axis('off')
    return fig, ax


# ==================== 图1：第1题 离散时间系统框图 ====================
def make_q1_fig():
    fig, ax = setup_ax((0, 9.2), (0.3, 3.0), (6.4, 2.0))
    y0 = 2.0
    # 输入与求和点
    draw_arrow(ax, 0.3, y0, 1.22, y0)
    ax.text(0.7, y0 + 0.25, r'$r(t)$', fontsize=11, ha='center')
    draw_sum(ax, 1.5, y0, r=0.28, signs=('', '$-$'))
    # 求和点 -> 采样器
    draw_line(ax, [1.78, 2.55], [y0, y0])
    ax.text(2.15, y0 + 0.22, r'$e(t)$', fontsize=10, ha='center')
    draw_sampler(ax, 2.55, y0, gap=0.5, T_label=r'$T$')
    # 采样器 -> ZOH
    draw_arrow(ax, 3.05, y0, 3.7, y0)
    ax.text(3.35, y0 + 0.24, r'$e^*(t)$', fontsize=10, ha='center')
    draw_box(ax, 4.55, y0, 1.7, 0.9, r'$\dfrac{1 - e^{-Ts}}{s}$', fontsize=11)
    # ZOH -> G(s)
    draw_arrow(ax, 5.4, y0, 6.2, y0)
    draw_box(ax, 6.9, y0, 1.4, 0.8, r'$G(s)$', fontsize=11)
    # 输出
    draw_arrow(ax, 7.6, y0, 8.8, y0)
    ax.text(8.35, y0 + 0.25, r'$c(t)$', fontsize=11, ha='center')
    # 单位负反馈
    draw_line(ax, [8.0, 8.0, 1.5], [y0, 0.75, 0.75])
    draw_arrow(ax, 1.5, 0.75, 1.5, y0 - 0.28)
    ax.plot(8.0, y0, 'ko', ms=3.5, zorder=5)

    fig.savefig(os.path.join(OUT_DIR, 'fig_q1_block.png'), bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)


# ==================== 图2：第2题 最少拍离散系统框图 ====================
def make_q2_fig():
    fig, ax = setup_ax((0, 9.0), (0.3, 2.9), (6.2, 1.9))
    y0 = 1.9
    draw_arrow(ax, 0.3, y0, 1.22, y0)
    ax.text(0.7, y0 + 0.25, r'$R(z)$', fontsize=11, ha='center')
    draw_sum(ax, 1.5, y0, r=0.28, signs=('', '$-$'))
    draw_line(ax, [1.78, 2.45], [y0, y0])
    draw_sampler(ax, 2.45, y0, gap=0.45, T_label=r'$T$')
    draw_arrow(ax, 2.9, y0, 3.45, y0)
    draw_box(ax, 4.05, y0, 1.2, 0.75, r'$D(z)$', fontsize=11)
    draw_line(ax, [4.65, 5.15], [y0, y0])
    draw_sampler(ax, 5.15, y0, gap=0.45, T_label=r'$T$')
    draw_arrow(ax, 5.6, y0, 6.15, y0)
    draw_box(ax, 6.75, y0, 1.2, 0.75, r'$G(z)$', fontsize=11)
    draw_arrow(ax, 7.35, y0, 8.6, y0)
    ax.text(8.15, y0 + 0.25, r'$C(z)$', fontsize=11, ha='center')
    # 反馈
    draw_line(ax, [7.85, 7.85, 1.5], [y0, 0.75, 0.75])
    draw_arrow(ax, 1.5, 0.75, 1.5, y0 - 0.28)
    ax.plot(7.85, y0, 'ko', ms=3.5, zorder=5)

    fig.savefig(os.path.join(OUT_DIR, 'fig_q2_block.png'), bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)


# ==================== 图3：第3题 非线性系统框图（带死区特性） ====================
def make_q3_fig():
    fig, ax = setup_ax((0, 9.6), (0.2, 3.1), (6.5, 2.1))
    y0 = 1.95
    draw_arrow(ax, 0.3, y0, 1.12, y0)
    ax.text(0.68, y0 + 0.25, r'$r(t)$', fontsize=11, ha='center')
    draw_sum(ax, 1.4, y0, r=0.26, signs=('', '$-$'))
    draw_arrow(ax, 1.66, y0, 2.2, y0)
    draw_box(ax, 2.85, y0, 1.3, 0.85, r'$\dfrac{1}{Ts+1}$', fontsize=11)
    draw_arrow(ax, 3.5, y0, 4.15, y0)

    # 饱和非线性方框：中心 (5.05, y0), 宽 1.8, 高 1.3
    bx, by, bw, bh = 5.05, y0, 1.8, 1.3
    rect = patches.Rectangle((bx - bw/2, by - bh/2), bw, bh, linewidth=1.2, edgecolor='black', facecolor='white', zorder=3)
    ax.add_patch(rect)
    # 坐标轴
    ax.plot([bx - 0.72, bx + 0.72], [by, by], 'k-', lw=0.7, zorder=4)
    ax.plot([bx, bx], [by - 0.52, by + 0.52], 'k-', lw=0.7, zorder=4)
    # 饱和特性折线：斜率 k0=1 到 (±a, ±M)，然后水平
    ax.plot([bx - 0.65, bx - 0.3, bx + 0.3, bx + 0.65],
            [by - 0.38, by - 0.38, by + 0.38, by + 0.38], 'k-', lw=1.4, zorder=5)
    # 虚线标注 a, M
    ax.plot([bx + 0.3, bx + 0.3], [by, by + 0.38], 'k--', lw=0.7, zorder=4)
    ax.plot([bx, bx + 0.3], [by + 0.38, by + 0.38], 'k--', lw=0.7, zorder=4)
    ax.text(bx + 0.32, by - 0.16, r'$a$', fontsize=9, ha='center')
    ax.text(bx - 0.14, by + 0.38, r'$M$', fontsize=9, va='center', ha='right')
    ax.text(bx - 0.38, by + 0.15, r'$-a$', fontsize=8, ha='center')
    ax.text(bx + 0.16, by - 0.38, r'$-M$', fontsize=8, va='center', ha='left')

    draw_arrow(ax, 5.95, y0, 6.55, y0)
    draw_box(ax, 7.3, y0, 1.5, 0.9, r'$\dfrac{k}{s(s+2)}$', fontsize=11)
    draw_arrow(ax, 8.05, y0, 9.2, y0)
    ax.text(8.8, y0 + 0.25, r'$c(t)$', fontsize=11, ha='center')

    # 反馈
    draw_line(ax, [8.45, 8.45, 1.4], [y0, 0.65, 0.65])
    draw_arrow(ax, 1.4, 0.65, 1.4, y0 - 0.26)
    ax.plot(8.45, y0, 'ko', ms=3.5, zorder=5)

    fig.savefig(os.path.join(OUT_DIR, 'fig_q3_block.png'), bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)


# ==================== 图4：第4题 相轨迹系统框图 ====================
def make_q4_fig():
    fig, ax = setup_ax((0, 9.6), (0.0, 3.7), (6.5, 2.4))
    y0 = 2.9
    draw_arrow(ax, 0.3, y0, 1.15, y0)
    ax.text(0.7, y0 + 0.22, r'$r$', fontsize=11, ha='center')
    draw_sum(ax, 1.4, y0, r=0.25, signs=('', '$-$'))
    draw_arrow(ax, 1.65, y0, 2.35, y0)
    ax.text(2.0, y0 + 0.22, r'$e$', fontsize=11, ha='center')
    draw_sum(ax, 2.6, y0, r=0.25, signs=('', '$-$'))
    draw_arrow(ax, 2.85, y0, 3.6, y0)
    draw_box(ax, 4.15, y0, 1.1, 0.8, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 4.7, y0, 6.3, y0)
    ax.text(5.5, y0 + 0.24, r'$\dot{c}$', fontsize=11, ha='center')
    draw_box(ax, 6.85, y0, 1.1, 0.8, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 7.4, y0, 9.1, y0)
    ax.text(8.55, y0 + 0.22, r'$c$', fontsize=11, ha='center')

    # 内环：速度反馈经过理想继电器
    bx, by, bw, bh = 5.0, 1.45, 1.8, 1.25
    rect = patches.Rectangle((bx - bw/2, by - bh/2), bw, bh, linewidth=1.2, edgecolor='black', facecolor='white', zorder=3)
    ax.add_patch(rect)
    # 继电器符号
    ax.plot([bx - 0.7, bx + 0.7], [by, by], 'k-', lw=0.7, zorder=4)
    ax.plot([bx, bx], [by - 0.48, by + 0.48], 'k-', lw=0.7, zorder=4)
    ax.plot([bx - 0.6, bx, bx, bx + 0.6], [by - 0.32, by - 0.32, by + 0.32, by + 0.32], 'k-', lw=1.4, zorder=5)
    ax.text(bx - 0.16, by + 0.34, r'$M$', fontsize=9, ha='right', va='center')
    ax.text(bx + 0.16, by - 0.34, r'$-M$', fontsize=9, ha='left', va='center')

    # 从 c_dot 引出到继电器右端，再从继电器左端回到第二个求和点
    ax.plot(5.5, y0, 'ko', ms=3.5, zorder=5)
    draw_line(ax, [5.5, 5.5], [y0, by])
    draw_arrow(ax, 5.5, by, bx + bw/2, by) #Wait: draw from right! Wait: box is at 5.0, bw=1.8 -> right edge is 5.9!
    # 修正：让 c_dot 在 x=5.5 向下，但方框放 x=4.4 (3.6..5.2)? 还是把方框放中间 x=4.5, 右边到5.5
    plt.close(fig)

    # 重新绘制坐标干净的 Q4 框图
    fig, ax = setup_ax((0, 9.6), (0.0, 3.7), (6.5, 2.4))
    y0 = 2.95
    draw_arrow(ax, 0.3, y0, 1.15, y0)
    ax.text(0.7, y0 + 0.22, r'$r$', fontsize=11, ha='center')
    draw_sum(ax, 1.4, y0, r=0.25, signs=('', '$-$'))
    draw_arrow(ax, 1.65, y0, 2.35, y0)
    ax.text(2.0, y0 + 0.22, r'$e$', fontsize=11, ha='center')
    draw_sum(ax, 2.6, y0, r=0.25, signs=('', '$-$'))
    draw_arrow(ax, 2.85, y0, 3.6, y0)
    draw_box(ax, 4.15, y0, 1.1, 0.8, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 4.7, y0, 6.5, y0)
    ax.text(5.85, y0 + 0.24, r'$\dot{c}$', fontsize=11, ha='center')
    draw_box(ax, 7.05, y0, 1.1, 0.8, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 7.6, y0, 9.2, y0)
    ax.text(8.7, y0 + 0.22, r'$c$', fontsize=11, ha='center')

    bx, by, bw, bh = 4.45, 1.5, 1.6, 1.2
    rect = patches.Rectangle((bx - bw/2, by - bh/2), bw, bh, linewidth=1.2, edgecolor='black', facecolor='white', zorder=3)
    ax.add_patch(rect)
    ax.plot([bx - 0.65, bx + 0.65], [by, by], 'k-', lw=0.7, zorder=4)
    ax.plot([bx, bx], [by - 0.45, by + 0.45], 'k-', lw=0.7, zorder=4)
    ax.plot([bx - 0.55, bx, bx, bx + 0.55], [by - 0.3, by - 0.3, by + 0.3, by + 0.3], 'k-', lw=1.4, zorder=5)
    ax.text(bx - 0.14, by + 0.32, r'$M$', fontsize=9, ha='right', va='center')
    ax.text(bx + 0.14, by - 0.32, r'$-M$', fontsize=9, ha='left', va='center')

    ax.plot(5.85, y0, 'ko', ms=3.5, zorder=5)
    draw_line(ax, [5.85, 5.85], [y0, by])
    draw_arrow(ax, 5.85, by, bx + bw/2, by)
    draw_line(ax, [bx - bw/2, 2.6], [by, by])
    draw_arrow(ax, 2.6, by, 2.6, y0 - 0.25)
    ax.text(3.1, by + 0.2, r'$b$', fontsize=10, ha='center')

    # 外环单位负反馈
    ax.plot(8.25, y0, 'ko', ms=3.5, zorder=5)
    draw_line(ax, [8.25, 8.25, 1.4], [y0, 0.45, 0.45])
    draw_arrow(ax, 1.4, 0.45, 1.4, y0 - 0.25)

    fig.savefig(os.path.join(OUT_DIR, 'fig_q4_block.png'), bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)


# ==================== 图5：第4题参考答案 相轨迹图 ====================
def make_q4_ans_fig():
    fig, ax = plt.subplots(figsize=(5.5, 4.2), dpi=300)
    theta1 = np.linspace(np.pi, 0, 200)
    c1 = 2.0 + 2.0 * np.cos(theta1)
    cd1 = 2.0 * np.sin(theta1)

    theta2 = np.linspace(0, -np.pi, 200)
    c2 = 3.0 + 1.0 * np.cos(theta2)
    cd2 = 1.0 * np.sin(theta2)

    ax.plot(c1, cd1, 'b-', lw=2.0, label=r'第一段 ($\dot{c}>0$): $(c-2)^2+\dot{c}^2=2^2$')
    ax.plot(c2, cd2, 'r-', lw=2.0, label=r'第二段 ($\dot{c}<0$): $(c-3)^2+\dot{c}^2=1^2$')

    # 方向箭头
    ax.annotate('', xy=(2.0 + 2.0*np.cos(np.pi/2 - 0.08), 2.0*np.sin(np.pi/2 - 0.08)),
                xytext=(2.0 + 2.0*np.cos(np.pi/2 + 0.08), 2.0*np.sin(np.pi/2 + 0.08)),
                arrowprops=dict(arrowstyle='->', color='b', lw=2.0))
    ax.annotate('', xy=(3.0 + 1.0*np.cos(-np.pi/2 - 0.12), 1.0*np.sin(-np.pi/2 - 0.12)),
                xytext=(3.0 + 1.0*np.cos(-np.pi/2 + 0.12), 1.0*np.sin(-np.pi/2 + 0.12)),
                arrowprops=dict(arrowstyle='->', color='r', lw=2.0))

    # 关键点
    pts = [(0, 0, r'$(0,0)$ 起点', (0.05, -0.32)),
           (2, 0, r'$(2,0)$ 圆心1/终点', (1.95, -0.32)),
           (4, 0, r'$(4,0)$ 切换点', (4.35, 0.20)),
           (3, 0, r'$(3,0)$ 圆心2', (3.05, 0.25))]
    for x, y, lbl, pos in pts:
        ax.plot(x, y, 'ko', ms=5, zorder=5)
        ax.text(pos[0], pos[1], lbl, fontsize=8.5, ha='center')

    ax.axhline(0, color='k', lw=0.9)
    ax.axvline(0, color='k', lw=0.9)
    ax.set_xlim(-0.6, 4.9)
    ax.set_ylim(-1.35, 2.85)
    ax.set_aspect('equal')
    ax.grid(True, linestyle='--', alpha=0.45)
    ax.set_xlabel(r'$c$', fontsize=11)
    ax.set_ylabel(r'$\dot{c}$', fontsize=11)
    ax.set_title(r'第 4 题参考相轨迹（$c-\dot{c}$ 平面）', fontsize=11)
    ax.legend(loc='upper right', fontsize=8.5)
    fig.savefig(os.path.join(OUT_DIR, 'fig_q4_ans_phase.png'), bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)


# ==================== 图6：第7题参考答案 闭环状态变量图 ====================
def make_q7_ans_fig():
    fig, ax = setup_ax((0.0, 11.5), (0.2, 4.4), (7.6, 2.8))
    y0 = 3.2
    # v -> sum_in -> 1/s -> x3 -> 1/s -> x2 -> 1/s -> x1 -> c1 -> sum_out -> y
    draw_arrow(ax, 0.2, y0, 1.0, y0)
    ax.text(0.55, y0 + 0.2, r'$v$', fontsize=11, ha='center')
    draw_sum(ax, 1.25, y0, r=0.24, signs=('', '$-$'))

    # 三个积分器
    draw_arrow(ax, 1.49, y0, 2.1, y0)
    draw_box(ax, 2.6, y0, 1.0, 0.7, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 3.1, y0, 4.2, y0)
    ax.text(3.65, y0 + 0.22, r'$x_3$', fontsize=11, ha='center')

    draw_box(ax, 4.7, y0, 1.0, 0.7, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 5.2, y0, 6.3, y0)
    ax.text(5.75, y0 + 0.22, r'$x_2$', fontsize=11, ha='center')

    draw_box(ax, 6.8, y0, 1.0, 0.7, r'$\dfrac{1}{s}$', fontsize=11)
    draw_line(ax, [7.3, 8.2], [y0, y0])
    ax.text(7.8, y0 + 0.22, r'$x_1$', fontsize=11, ha='center')

    # 输出 C = [6, -1, 1] -> y = 6*x1 - x2 + x3
    draw_box(ax, 8.7, y0, 0.85, 0.6, r'$6$', fontsize=10)
    draw_arrow(ax, 7.8, y0, 8.275, y0)
    draw_arrow(ax, 9.125, y0, 9.75, y0)
    draw_sum(ax, 10.0, y0, r=0.24, signs=('', ''))
    draw_arrow(ax, 10.24, y0, 11.1, y0)
    ax.text(10.75, y0 + 0.22, r'$y$', fontsize=11, ha='center')

    # x2 -> (-1) -> sum_out
    ax.plot(5.75, y0, 'ko', ms=3.2, zorder=5)
    draw_line(ax, [5.75, 5.75, 8.275], [y0, 4.0, 4.0])
    draw_box(ax, 8.7, 4.0, 0.85, 0.55, r'$-1$', fontsize=10)
    draw_line(ax, [9.125, 10.0], [4.0, 4.0])
    draw_arrow(ax, 10.0, 4.0, 10.0, y0 + 0.24)

    # x3 -> (1) -> sum_out (从上方绕过或下方绕? 这里从 y=4.0 的 x3? 不, x3 在 y0=3.2 上方太挤, 放 y=3.95? 那 x2 在 y=4.0, x3放 y=2.55 吧!)
    # 重新调整：y0=3.0, 输出求和在右侧, x2 走 y=3.9 (+(-1)), x3 走 y=2.3 (+1) 右侧上去? 状态反馈在下方 y=1.8, 1.2, 0.6!
    plt.close(fig)

    fig, ax = setup_ax((0.0, 11.6), (0.1, 4.7), (7.6, 3.0))
    y0 = 3.1
    draw_arrow(ax, 0.2, y0, 1.01, y0)
    ax.text(0.55, y0 + 0.2, r'$v$', fontsize=11, ha='center')
    draw_sum(ax, 1.25, y0, r=0.24, signs=('+', '$-$'))

    draw_arrow(ax, 1.49, y0, 2.1, y0)
    draw_box(ax, 2.6, y0, 1.0, 0.7, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 3.1, y0, 4.2, y0)
    ax.text(3.43, y0 + 0.24, r'$x_3$', fontsize=11, ha='center')

    draw_box(ax, 4.7, y0, 1.0, 0.7, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 5.2, y0, 6.3, y0)
    ax.text(5.53, y0 + 0.24, r'$x_2$', fontsize=11, ha='center')

    draw_box(ax, 6.8, y0, 1.0, 0.7, r'$\dfrac{1}{s}$', fontsize=11)
    draw_arrow(ax, 7.3, y0, 8.35, y0)
    ax.text(7.58, y0 + 0.24, r'$x_1$', fontsize=11, ha='center')

    draw_box(ax, 8.75, y0, 0.8, 0.55, r'$-2$', fontsize=10)
    draw_arrow(ax, 9.15, y0, 9.86, y0)
    draw_sum(ax, 10.1, y0, r=0.24, signs=('', ''))
    draw_arrow(ax, 10.34, y0, 11.3, y0)
    ax.text(10.9, y0 + 0.22, r'$y$', fontsize=11, ha='center')

    # 输出支路 x2 -> (-1), x3 -> (1)
    ax.plot(5.53, y0, 'ko', ms=3.2, zorder=5)
    draw_line(ax, [5.53, 5.53, 8.35], [y0, 3.9, 3.9])
    draw_box(ax, 8.75, 3.9, 0.8, 0.5, r'$-1$', fontsize=10)
    draw_line(ax, [9.15, 10.1], [3.9, 3.9])
    draw_arrow(ax, 10.1, 3.9, 10.1, y0 + 0.24)

    ax.plot(3.43, y0, 'ko', ms=3.2, zorder=5)
    draw_line(ax, [3.43, 3.43, 8.35], [y0, 4.45, 4.45])
    draw_box(ax, 8.75, 4.45, 0.8, 0.5, r'$1$', fontsize=10)
    draw_line(ax, [9.15, 10.1], [4.45, 4.45])
    draw_line(ax, [10.1, 10.1], [4.45, 3.9])

    # 反馈支路 (闭环: x3*6, x2*9, x1*4 回到负输入端)
    fb_specs = [
        (3.43, 2.05, r'$6$'),
        (5.53, 1.35, r'$9$'),
        (7.58, 0.65, r'$4$'),
    ]
    for x_tap, y_fb, gain in fb_specs:
        ax.plot(x_tap, y0, 'ko', ms=3.2, zorder=5)
        draw_line(ax, [x_tap, x_tap], [y0, y_fb])
        draw_arrow(ax, x_tap, y_fb, 3.05, y_fb)
        draw_box(ax, 2.65, y_fb, 0.8, 0.5, gain, fontsize=10)
        draw_line(ax, [2.25, 1.25], [y_fb, y_fb])
    draw_arrow(ax, 1.25, 0.65, 1.25, y0 - 0.24)

    fig.savefig(os.path.join(OUT_DIR, 'fig_q7_ans_sv.png'), bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)


if __name__ == '__main__':
    make_q1_fig()
    make_q2_fig()
    make_q3_fig()
    make_q4_fig()
    make_q4_ans_fig()
    make_q7_ans_fig()
    print('All figures generated successfully in:', OUT_DIR)
