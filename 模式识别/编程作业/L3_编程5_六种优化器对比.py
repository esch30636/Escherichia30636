"""从 x=-4 出发，用六种优化器最小化 x*cos(pi*x/4)。SGD 用零均值噪声模拟梯度波动。"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

EPS = 1e-6


def f(x):
    return x * np.cos(0.25 * np.pi * x)


def df(x):
    return np.cos(0.25 * np.pi * x) - 0.25 * np.pi * x * np.sin(0.25 * np.pi * x)


def run_optim(name, n_iter, lr=0.4, rms_alpha=0.9, mom_lam=0.9,
              beta1=0.9, beta2=0.999, x0=-4.0, seed=3):
    rng = np.random.default_rng(seed)
    x = x0
    g_sum = v = m = 0.0
    xs, fs = [x], [f(x)]
    for t in range(1, n_iter + 1):
        g = df(x)
        if name == "GD":
            x = x - lr * g
        elif name == "SGD":
            g = g + rng.normal(0.0, 0.1 * abs(g))          # 模拟随机梯度
            x = x - lr * g
        elif name == "Adagrad":
            g_sum += g * g
            x = x - lr * g / np.sqrt(g_sum + EPS)
        elif name == "RMSProp":
            v = rms_alpha * v + (1 - rms_alpha) * g * g
            x = x - lr * g / np.sqrt(v + EPS)
        elif name == "Momentum":
            m = mom_lam * m + g
            x = x - lr * m
        elif name == "Adam":
            m = beta1 * m + (1 - beta1) * g
            v = beta2 * v + (1 - beta2) * g * g
            mh = m / (1 - beta1 ** t)
            vh = v / (1 - beta2 ** t)
            x = x - lr * mh / (np.sqrt(vh) + EPS)
        xs.append(x)
        fs.append(f(x))
    return np.array(xs), np.array(fs)


NAMES = ["GD", "SGD", "Adagrad", "RMSProp", "Momentum", "Adam"]
COLORS = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple", "tab:brown"]


def report(n_iter, title, adam_beta1=0.9, fname=None):
    print()
    print(title, "跑", n_iter, "步，lr=0.4，Adam beta1 =", adam_beta1)
    traj = {}
    for name in NAMES:
        kw = dict(beta1=adam_beta1) if name == "Adam" else {}
        traj[name] = run_optim(name, n_iter, **kw)
    for name, (xs, fs) in traj.items():
        print(name, "每步的 x", np.round(xs, 5))
        print("最后的 f(x)", round(fs[-1], 5))

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.4))
    xc = np.linspace(-6, 6, 400)
    axes[0].plot(xc, f(xc), "k-", lw=1, label="f(x)")
    for name, c in zip(NAMES, COLORS):
        xs, fs = traj[name]
        axes[0].plot(xs, fs, "-o", ms=3, lw=1, color=c, label=name)
    axes[0].set_title("%s：优化轨迹" % title)
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=.3)
    for name, c in zip(NAMES, COLORS):
        axes[1].plot(traj[name][0], "-o", ms=3, lw=1, color=c, label=name)
    axes[1].set_xlabel("迭代次数")
    axes[1].set_ylabel("x")
    axes[1].set_title("x 的每次变化")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=.3)
    for name, c in zip(NAMES, COLORS):
        axes[2].plot(traj[name][1], "-o", ms=3, lw=1, color=c, label=name)
    axes[2].set_xlabel("迭代次数")
    axes[2].set_ylabel("f(x)")
    axes[2].set_title("f(x) 的每次变化")
    axes[2].legend(fontsize=8)
    axes[2].grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, fname), dpi=150)
    plt.close(fig)
    print("图在 results/" + fname)


if __name__ == "__main__":
    report(10, "第一种情形", adam_beta1=0.9, fname="L3_编程5_迭代10次.png")
    report(50, "第二种情形", adam_beta1=0.99, fname="L3_编程5_迭代50次_Adam_beta1_0.99.png")
    print()
    print("GD 和模拟 SGD 都走到了 -1.095 左右。RMSProp 前面也很快走到附近，50 步时又偏开了。")
    print("Adagrad 越走越慢，10 步到 -1.84，50 步才到 -1.11。")
    print("Momentum 跳过了附近那个低点，第 50 步的 x 大约是 4.16。")
    print("Adam 第一组到 -0.39，改成 beta1=0.99 跑 50 步后到了 5.50。")
