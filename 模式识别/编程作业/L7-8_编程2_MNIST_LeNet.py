"""用 LeNet 分类 MNIST。隐层用 Sigmoid，权重用 Xavier 初始化。"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch
import torch.nn as nn

from mnist_loader import load_mnist

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

BATCH, EPOCHS, LR, SEED = 256, 10, 3e-3, 0
MEAN, STD = 0.1307, 0.3081            # MNIST 全局均值/标准差，输入标准化
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


class LeNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 6, 5, stride=1, padding=2)     # 28 -> 28
        self.pool1 = nn.AvgPool2d(2, stride=2)                   # 28 -> 14
        self.conv2 = nn.Conv2d(6, 16, 5, stride=1, padding=0)    # 14 -> 10
        self.pool2 = nn.AvgPool2d(2, stride=2)                   # 10 -> 5
        self.fc1 = nn.Linear(16 * 5 * 5, 120)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, 10)
        self.sig = nn.Sigmoid()
        for m in (self.conv1, self.conv2, self.fc1, self.fc2, self.fc3):
            nn.init.xavier_normal_(m.weight)          # 缓解 Sigmoid 饱和
            nn.init.zeros_(m.bias)

    def forward(self, x):
        x = self.sig(self.conv1(x))
        x = self.pool1(x)
        x = self.sig(self.conv2(x))
        x = self.pool2(x)
        x = torch.flatten(x, 1)
        x = self.sig(self.fc1(x))
        x = self.sig(self.fc2(x))
        return self.fc3(x)


def accuracy(net, X, y, bs=2000):
    net.eval()
    correct = 0
    with torch.no_grad():
        for s in range(0, len(y), bs):
            correct += int((net(X[s:s + bs]).argmax(1) == y[s:s + bs]).sum())
    return correct / len(y)


def main():
    Xtr_raw, ytr, Xte_raw, yte = load_mnist()
    Xtr = (Xtr_raw - MEAN) / STD
    Xte = (Xte_raw - MEAN) / STD
    Xtr_t = torch.from_numpy(Xtr[:, None, :, :])
    ytr_t = torch.from_numpy(ytr)
    Xte_t = torch.from_numpy(Xte[:, None, :, :])
    yte_t = torch.from_numpy(yte)
    net = LeNet().to(DEVICE)
    optimizer = torch.optim.Adam(net.parameters(), lr=LR)
    cross_entropy = nn.CrossEntropyLoss()
    rng = np.random.default_rng(SEED)
    loss_c, tr_c, te_c = [], [], []
    print("LeNet 跑在", DEVICE, "上，参数量", sum(p.numel() for p in net.parameters()))
    for ep in range(1, EPOCHS + 1):
        net.train()
        perm = rng.permutation(len(ytr))
        tot, cnt = 0.0, 0
        for s in range(0, len(ytr), BATCH):
            idx = torch.from_numpy(perm[s:s + BATCH])
            xb, yb = Xtr_t[idx].to(DEVICE), ytr_t[idx].to(DEVICE)
            optimizer.zero_grad()
            logits = net(xb)
            loss = cross_entropy(logits, yb)
            loss.backward()
            optimizer.step()
            tot += float(loss) * len(idx)
            cnt += len(idx)
        atr = accuracy(net, Xtr_t.to(DEVICE), ytr_t.to(DEVICE))
        ate = accuracy(net, Xte_t.to(DEVICE), yte_t.to(DEVICE))
        loss_c.append(tot / cnt)
        tr_c.append(atr)
        te_c.append(ate)
        print(f"第 {ep} 轮，loss {loss_c[-1]:.4f}，训练 {atr:.2%}，测试 {ate:.2%}")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    axes[0].plot(range(1, EPOCHS + 1), loss_c, "o-")
    axes[0].set_title("训练损失")
    axes[0].set_xlabel("epoch")
    axes[0].grid(alpha=.3)
    axes[1].plot(range(1, EPOCHS + 1), np.array(tr_c) * 100, "o-", label="训练集")
    axes[1].plot(range(1, EPOCHS + 1), np.array(te_c) * 100, "s-", label="测试集")
    axes[1].set_title("分类精度")
    axes[1].set_xlabel("epoch")
    axes[1].set_ylabel("%")
    axes[1].legend()
    axes[1].grid(alpha=.3)
    rng2 = np.random.default_rng(1)
    pick = rng2.choice(len(yte), 10, replace=False)
    net.eval()
    with torch.no_grad():
        prob = torch.softmax(net(Xte_t[pick].to(DEVICE)), 1).cpu().numpy()
    yp = prob.argmax(1)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L7-8_编程2_曲线.png"), dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(2, 5, figsize=(12, 5.2))
    for k, (ax, i) in enumerate(zip(axes.ravel(), pick)):
        ax.imshow(Xte_raw[i], cmap="gray")
        ax.set_title("真 %d / 判 %d (p=%.2f)" % (yte[i], yp[k], prob[k, yp[k]]),
                     fontsize=9, color="k" if yp[k] == yte[i] else "r")
        ax.axis("off")
    fig.suptitle("L7-8 编程2：LeNet 在测试集随机 10 样本上的分类结果")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "L7-8_编程2_随机10样本.png"), dpi=150)
    plt.close(fig)
    print("曲线在 results/L7-8_编程2_曲线.png")
    print("抽到的图片在 results/L7-8_编程2_随机10样本.png")


if __name__ == "__main__":
    main()
