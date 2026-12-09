"""把第 2 题的均值换成 (1, 0) 和 (0, 1)，看两类重叠时的表现。"""

import os
import time

import numpy as np

import L2_编程2_高斯数据实验 as experiment


M1, M2 = [1., 0.], [0., 1.]
# 给 PLA 更多迭代，观察两类重叠时能否收敛。
MAX_ITER = 2000

if __name__ == "__main__":
    Xtr, ytr, Xte, yte = experiment.make_data(M1, M2)
    print("均值挪到", M1, "和", M2, "以后，两类有重叠")
    print("协方差还是 I，每类", experiment.N_PER, "个")
    print("训练", len(ytr), "个，测试", len(yte), "个")
    for name, fn in (("PLA", experiment.pla), ("Pocket", experiment.pocket)):
        t0 = time.perf_counter()
        w, it = fn(Xtr, ytr, max_iter=MAX_ITER)
        dt = time.perf_counter() - t0
        atr, ate = experiment.acc(w, Xtr, ytr), experiment.acc(w, Xte, yte)
        print(name, "迭代", it, "次，收敛", it < MAX_ITER, "用时", round(dt, 4), "秒")
        print(f"训练 {atr:.2%}，测试 {ate:.2%}，w =", np.round(w, 4))
        experiment.draw(w, Xtr, ytr, Xte, yte,
                  "L2 编程3：%s 分类面（m1=[1,0], m2=[0,1]）" % name,
                  os.path.join(experiment.OUT, "L2_编程3_%s_分类面.png" % name))
    print("这次的两张图在 results 下面，文件名以 L2_编程3 开头")
