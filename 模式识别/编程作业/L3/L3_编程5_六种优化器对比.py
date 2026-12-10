"""L3 编程5：六种优化器最小化 f(x)=x*cos(0.25*pi*x)，从 x=-4 出发比较轨迹。"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

EPS = 1e-6


def f(x):
    return x * np.cos(0.25 * np.pi * x)


def df(x):
    return np.cos(0.25 * np.pi * x) - 0.25 * np.pi * x * np.sin(0.25 * np.pi * x)


def run(name, n_iter, lr=0.4, rms_alpha=0.9, mom_lambda=0.9,
        beta1=0.9, beta2=0.999, x0=-4.0, seed=3):
    rng = np.random.default_rng(seed)
    x = x0
    G = 0.0
    v = 0.0
    m = 0.0
    xs, fs = [x], [f(x)]
    for t in range(1, n_iter + 1):
        g = df(x)
        if name == "GD":
            x = x - lr * g
        elif name == "SGD":
            g = g + rng.normal(0.0, 0.1 * abs(g))
            x = x - lr * g
        elif name == "Adagrad":
            G = G + g * g
            x = x - lr * g / np.sqrt(G + EPS)
        elif name == "RMSProp":
            v = rms_alpha * v + (1 - rms_alpha) * g * g
            x = x - lr * g / np.sqrt(v + EPS)
        elif name == "Momentum":
            m = mom_lambda * m - lr * g
            x = x + m
        elif name == "Adam":
            m = beta1 * m + (1 - beta1) * g
            v = beta2 * v + (1 - beta2) * g * g
            m_hat = m / (1 - beta1 ** t)
            v_hat = v / (1 - beta2 ** t)
            x = x - lr * m_hat / (np.sqrt(v_hat) + EPS)
        xs.append(x)
        fs.append(f(x))
    return np.array(xs), np.array(fs)


NAMES = ["GD", "SGD", "Adagrad", "RMSProp", "Momentum", "Adam"]


def report(n_iter, title, adam_beta1=0.9, fname=None):
    print("\n===== %s（迭代 %d 次, lr=0.4, Adam beta1=%.3f）====="
          % (title, n_iter, adam_beta1))
    print("%-6s | %s" % ("步数", "  ".join("%-11s" % n for n in NAMES)))
    traj = {}
    for name in NAMES:
        kw = dict(beta1=adam_beta1) if name == "Adam" else {}
        traj[name] = run(name, n_iter, **kw)
    for t in range(n_iter + 1):
        print("%-6d | %s" % (t, "  ".join("%-11.5f" % traj[n][0][t] for n in NAMES)))
    print("%-6s | %s" % ("f(x)", "  ".join("%-11.5f" % traj[n][1][-1] for n in NAMES)))

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.4))
    xc = np.linspace(-6, 6, 400)
    axes[0].plot(xc, f(xc), "k-", lw=1, label="f(x)")
    for name in NAMES:
        xs, fs = traj[name]
        axes[0].plot(xs, fs, "-o", ms=3, lw=1, label=name)
    axes[0].set_title("%s：优化轨迹" % title); axes[0].legend(fontsize=8); axes[0].grid(alpha=.3)
    for name in NAMES:
        axes[1].plot(traj[name][0], "-o", ms=3, lw=1, label=name)
    axes[1].set_xlabel("迭代次数"); axes[1].set_ylabel("x")
    axes[1].set_title("x 的每次变化"); axes[1].legend(fontsize=8); axes[1].grid(alpha=.3)
    for name in NAMES:
        axes[2].plot(traj[name][1], "-o", ms=3, lw=1, label=name)
    axes[2].set_xlabel("迭代次数"); axes[2].set_ylabel("f(x)")
    axes[2].set_title("f(x) 的每次变化"); axes[2].legend(fontsize=8); axes[2].grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, fname), dpi=150)
    plt.close(fig)
    print("图已保存: results/%s" % fname)


if __name__ == "__main__":
    report(10, "第一种情形", adam_beta1=0.9, fname="L3_编程5_迭代10次.png")
    report(50, "第二种情形", adam_beta1=0.99, fname="L3_编程5_迭代50次_Adam_beta1_0.99.png")
    print("观察：GD/SGD 几步落到最近的局部极小 x≈-1.095；Adagrad 学习率衰减太快后期"
          "几乎不动；RMSProp 收敛最快最稳；动量法惯性大，冲出浅坑在 x≈0.6~6 震荡，"
          "50 步时落在更深的极小 x≈4.16 附近；Adam 每步约 0.4 匀速前进，lr=0.4 太大时"
          "一直在两个极小之间游移，beta1=0.99 让方向更新更慢、游移更久。")
