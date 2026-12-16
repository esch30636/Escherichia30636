# -*- coding: utf-8 -*-
"""实验11 状态反馈及极点配置：设计计算 + 数值复核 + 曲线
被控对象（单位负反馈的Ⅰ型二阶闭环）：phi0(s)=1/(Ti*T*s^2 + Ti*s + 1) = b0/(s^2+a1 s+a0)
期望：phi*(s)=wn^2/(s^2+2*zeta*wn*s+wn^2)
K1 = Ti*(1/T - 2*zeta*wn);  K2 = K1 + Ti*T*wn^2;  L = K2-K1 = Ti*T*wn^2
R4 = 200/K1 - 10 (kΩ, 与外串 10k 相加);  R5 = 200/K2 (kΩ);  E3 增益 = L
能控标准型: A=[[0,1],[-a0,-a1]], B=[0;1], C=[b0,0]
全维观测器极点: mu = -1.8 ± j2.4
"""
import numpy as np
from scipy import signal
from scipy.signal import place_poles
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

T = 0.05
TP_MAX = 0.5
cases = [
    ("Ti=1.0, Mp<20%", 1.0, 0.20),
    ("Ti=1.0, Mp<5%", 1.0, 0.05),
    ("Ti=0.4, Mp<20%", 0.4, 0.20),
    ("Ti=0.4, Mp<5%", 0.4, 0.05),
]
MU = [-1.8 + 2.4j, -1.8 - 2.4j]


def zeta_of(Mp):
    return abs(np.log(Mp)) / np.sqrt(np.pi**2 + np.log(Mp)**2)


def design(Ti, Mp_req):
    zeta = zeta_of(Mp_req)
    wn_req = np.pi / (TP_MAX * np.sqrt(1 - zeta**2))
    wn = 10.0 if wn_req <= 10 else np.ceil(wn_req)
    a1, a0 = 2 * zeta * wn, wn**2
    K1 = Ti * (1 / T - a1)
    K2 = K1 + Ti * T * a0
    L = K2 - K1
    return dict(Ti=Ti, Mp_req=Mp_req, zeta=zeta, wn_req=wn_req, wn=wn, a1=a1, a0=a0,
                K1=K1, K2=K2, L=L,
                R4=200 / K1 - 10, R5=200 / K2, Rf=20 * L,
                a0_plant=1 / (Ti * T), a1_plant=1 / T, b0=1 / (Ti * T))


print(f"{'工况':16s}{'ζ':>7s}{'ωn':>6s}{'K1':>8s}{'K2':>8s}{'L':>5s}"
      f"{'R4/kΩ':>9s}{'R5/kΩ':>9s}{'Rf/kΩ':>8s}")
rows = []
for name, Ti, Mp in cases:
    r = design(Ti, Mp)
    r["name"] = name
    r["K"] = place_poles(np.array([[0., 1.], [-r["a0_plant"], -r["a1_plant"]]]),
                         np.array([[0.], [1.]]),
                         [-r["zeta"] * r["wn"] + 1j * r["wn"] * np.sqrt(1 - r["zeta"]**2),
                          -r["zeta"] * r["wn"] - 1j * r["wn"] * np.sqrt(1 - r["zeta"]**2)]).gain_matrix
    A = np.array([[0., 1.], [-r["a0_plant"], -r["a1_plant"]]])
    C = np.array([[r["b0"], 0.]])
    r["Ke"] = place_poles(A.T, C.T, MU).gain_matrix.T
    r["Ke_phys"] = np.array([[-16.4], [-0.55]]) if Ti == 1.0 else np.array([[-16.4], [-2.05]])
    rows.append(r)
    print(f"{name:16s}{r['zeta']:7.4f}{r['wn']:6.1f}{r['K1']:8.3f}{r['K2']:8.3f}{r['L']:5.1f}"
          f"{r['R4']:9.2f}{r['R5']:9.2f}{r['Rf']:8.0f}")

print("\n--- 复核 ---")
for r in rows:
    A = np.array([[0., 1.], [-r["a0_plant"], -r["a1_plant"]]])
    B = np.array([[0.], [1.]])
    C = np.array([[r["b0"], 0.]])
    K = r["K"]
    cl = np.linalg.eigvals(A - B @ K)
    dc = float((C @ np.linalg.inv(-(A - B @ K)) @ B).ravel()[0]) * r["L"]
    print(f"{r['name']:16s} K={np.round(K.ravel(),3)} 闭环极点={np.round(np.sort_complex(cl),3)} "
          f"L*DC增益={dc:.4f}  Ke={np.round(r['Ke'].ravel(),4)} "
          f"观测极点={np.round(np.linalg.eigvals(A - r['Ke'] @ C),4)}")

# ---------- 校正前/后阶跃响应 ----------
fig, axes = plt.subplots(2, 2, figsize=(11, 7.2))
t = np.linspace(0, 3, 3000)
for ax, r in zip(axes.ravel(), rows):
    num0, den0 = [r["b0"]], [1, r["a1_plant"], r["a0_plant"]]
    _, y0 = signal.step(signal.TransferFunction(num0, den0), T=t)
    num1, den1 = [r["b0"] * r["L"]], [1, r["a1"], r["a0"]]
    _, y1 = signal.step(signal.TransferFunction(num1, den1), T=t)
    ax.plot(t, y0, "k--", lw=1.8, label="校正前")
    ax.plot(t, y1, "r", lw=2.0, label="状态反馈后（含 L）")
    ax.axhline(1.0, color="0.6", lw=0.8)
    mp = 100 * np.exp(-np.pi * r["zeta"] / np.sqrt(1 - r["zeta"] ** 2))
    tp = np.pi / (r["wn"] * np.sqrt(1 - r["zeta"] ** 2))
    ax.annotate(f"Mp={mp:.1f}%  tp={tp:.3f}s", xy=(0.33, 0.12), xycoords="axes fraction",
                color="r", fontsize=9)
    ax.set_title(r["name"], fontsize=10)
    ax.set_xlabel("t / s"); ax.set_ylabel("y(t)")
    ax.grid(alpha=0.3); ax.legend(fontsize=8, loc="lower right"); ax.set_ylim(-0.05, 1.45)
fig.suptitle("状态反馈前后阶跃响应（数值仿真，T=0.05 s）", fontsize=12)
fig.tight_layout()
fig.savefig(r"D:\Escherichia30636\自动控制原理实验\source11\lab11_step_compare.png", dpi=160)

# ---------- 全维观测器：初始误差收敛 + 阶跃响应 ----------
r = rows[0]
A = np.array([[0., 1.], [-r["a0_plant"], -r["a1_plant"]]])
B = np.array([[0.], [1.]])
C = np.array([[r["b0"], 0.]])
K, Ke, L = r["K"], r["Ke"], r["L"]
Acl = np.block([[A, -B @ K], [Ke @ C, A - B @ K - Ke @ C]])
Bcl = np.vstack([B * L, B * L])
t = np.linspace(0, 4, 8000)
_, y0 = signal.step((Acl, Bcl, np.hstack([C, np.zeros_like(C)]), 0), T=t)
# 带初始估计误差
x0 = np.array([0., 0., 0.5, -0.5])
_, xall = signal.step(signal.StateSpace(Acl, Bcl, np.eye(4), np.zeros((4, 1))), T=t, X0=x0)
y_err = xall[:, 0]
fig, axs = plt.subplots(1, 2, figsize=(11, 3.9))
axs[0].plot(t, y0.ravel(), "b", lw=2)
axs[0].axhline(1, color="0.6", lw=0.8)
axs[0].set_title("观测-状态反馈阶跃响应（x̂(0)=0）")
axs[0].set_xlabel("t/s"); axs[0].grid(alpha=0.3); axs[0].set_ylim(-0.05, 1.45)
axs[1].plot(t, xall[:, 0], "b", lw=2, label="x1 真值")
axs[1].plot(t, xall[:, 2], "b--", lw=1.5, label="x̂1 估计")
axs[1].plot(t, xall[:, 1], "g", lw=2, label="x2 真值")
axs[1].plot(t, xall[:, 3], "g--", lw=1.5, label="x̂2 估计")
axs[1].set_title("x̂(0)≠x(0) 时的估计收敛")
axs[1].legend(fontsize=8); axs[1].grid(alpha=0.3); axs[1].set_xlabel("t/s")
fig.tight_layout()
fig.savefig(r"D:\Escherichia30636\自动控制原理实验\source11\lab11_observer.png", dpi=160)
print("\n观测器（Ti=1）Ke=", Ke.ravel(), " y(4s)=", y0.ravel()[-1],
      " 最大初始误差衰减到 5% 用时约",
      t[np.argmax(np.abs(xall[:, 0] - xall[:, 2]) < 0.05 * 0.5)])
