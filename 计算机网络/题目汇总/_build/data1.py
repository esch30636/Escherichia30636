# -*- coding: utf-8 -*-
ITEMS = []


def add(**kw):
    ITEMS.append(kw)


add(
    num=1,
    topic="电路交换 / TDM 时延",
    en="""How long does it take to send a file of 640,000 bits from host A to host B over a circuit-switched network? All links are 1.536 Mbps, each link uses TDM with 24 slots, 500 msec to establish end-to-end circuit.""",
    trans="""在电路交换网络中，把 640,000 bit 的文件从主机 A 送到主机 B 需要多长时间？所有链路速率均为 1.536 Mbps，每条链路使用 24 个时隙的 TDM，建立端到端电路需要 500 ms。""",
    ans="""10.5 s。""",
    ana="""<p><b>【考点】</b>电路交换的时延构成：建立时延 + 传输时延（+传播时延）。</p>
<p><b>【步骤】</b>① TDM 将 1.536 Mbps 划分为 24 个时隙，任一条连接只分到 1.536 Mbps ÷ 24 = 64 kbps；② 文件传输时间 = 640,000 bit ÷ 64,000 bps = 10 s；③ 加上建链时间 0.5 s，总时延 = 10 + 0.5 = 10.5 s。</p>
<p><b>【易错】</b>直接用 1.536 Mbps 计算得到约 0.417 s，忽略了 TDM 每条连接只占一个时隙；另外不要漏掉 0.5 s 的建链时间。题目未给传播距离，传播时延忽略。</p>""",
)

add(
    num=2,
    topic="发送时延与传播时延",
    en="""Assuming that the link length d between two hosts is 60 m, the link bandwidth R is 10 Mbps, and the signal propagation rate s is 2×10<sup>8</sup> m/s. Now host A sends a 1-bit packet to host B.<br>
1) How long does it take for host B to receive this packet? If host A starts transmitting the packet at time t = 0, how far does the front end of the signal of the packet spread at time t = d<sub>trans</sub>?<br>
2) What if the link length d is 20 meters?""",
    trans="""两主机间链路长度 d = 60 m，链路带宽 R = 10 Mbps，信号传播速率 s = 2×10<sup>8</sup> m/s。主机 A 向主机 B 发送 1 bit 的分组。<br>
1）主机 B 过多长时间收到该分组？若 A 在 t = 0 开始发送，则在 t = d<sub>trans</sub> 时信号前端传播了多远？<br>
2）若链路长度 d = 20 m，结果如何？""",
    ans="""1）总时延 4×10<sup>-7</sup> s；t = d<sub>trans</sub> 时信号前端在 20 m 处。<br>2）总时延 2×10<sup>-7</sup> s，t = d<sub>trans</sub> 时信号前端恰好到达 B。""",
    ana="""<p><b>【考点】</b>发送时延 d<sub>trans</sub> = L/R 与传播时延 d<sub>prop</sub> = d/s 的区别；两者是相加关系，不是相乘关系。</p>
<p><b>【步骤】</b>① d<sub>trans</sub> = 1 bit ÷ 10<sup>7</sup> bps = 10<sup>-7</sup> s；② d<sub>prop</sub> = 60 m ÷ 2×10<sup>8</sup> m/s = 3×10<sup>-7</sup> s；③ 总时延 = 10<sup>-7</sup> + 3×10<sup>-7</sup> = 4×10<sup>-7</sup> s；④ t = d<sub>trans</sub> 时，信号前端已传播 2×10<sup>8</sup> × 10<sup>-7</sup> = 20 m。</p>
<p><b>【步骤 2）</b>d = 20 m 时 d<sub>prop</sub> = 20 ÷ 2×10<sup>8</sup> = 10<sup>-7</sup> s，总时延 = 2×10<sup>-7</sup> s；此时信号前端刚好走完 20 m，到达 B。</p>
<p><b>【易错】</b>把 1 bit 的传播时延误算成"每比特都传播 3×10<sup>-7</sup> s"再乘比特数；t = d<sub>trans</sub> 时刻最后一个比特刚离开 A，位置在 A 的出口，不是在 B。</p>""",
)

add(
    num=3,
    topic="多比特分组的时延",
    en="""Assuming that the link length d between two hosts is 60 m, the link bandwidth R is 10 Mbps, and the signal propagation rate s is 2×10<sup>8</sup> m/s. Now host A sends an n-bit packet to host B, how long does it take for host B to receive the packet?""",
    trans="""两主机间链路长度 d = 60 m，链路带宽 R = 10 Mbps，信号传播速率 s = 2×10<sup>8</sup> m/s。主机 A 向主机 B 发送 n bit 的分组，B 过多长时间收到该分组？""",
    ans="""(n + 3)×10<sup>-7</sup> s。""",
    ana="""<p><b>【考点】</b>连续发送多个比特时，传播时延只算一次。</p>
<p><b>【步骤】</b>① 发送时延 d<sub>trans</sub> = n ÷ 10<sup>7</sup> = n×10<sup>-7</sup> s；② 传播时延 d<sub>prop</sub> = 60 ÷ 2×10<sup>8</sup> = 3×10<sup>-7</sup> s；③ 总时延 = (n + 3)×10<sup>-7</sup> s。</p>
<p><b>【说明】</b>比特是一个接一个向前传播的，n 个比特在链路上像一列火车：车头到达 B 的时刻 = 最后一个比特发送完毕的时刻 + 一个传播时延。增加 n 只增加发送时延，不增加传播时延的次数。</p>
<p><b>【易错】</b>错误算法是把单比特的 4×10<sup>-7</sup> s 乘以 n，等于把传播时延重复算了 n 次。结论：一段链路上连续发送分组，总时延 = 所有分组的发送时延之和 + 一个传播时延。</p>""",
)

add(
    num=4,
    topic="存储转发 / 多链路多分组",
    en="""Assuming that there are m links between two hosts, each link length is D, the link bandwidth is R, and the signal propagation rate is S. Now host A sends n packets to host B, each packet size is L, how long does it take for host B to receive the packet? (Ignore the processing delay of the router)""",
    trans="""两主机之间有 m 段链路，每段长度 D、带宽 R、信号传播速率 S。主机 A 向主机 B 发送 n 个分组，每个分组长度 L，B 过多长时间收到全部分组？（忽略路由器处理时延）""",
    ans="""(n + m − 1)L/R + mD/S。""",
    ana="""<p><b>【考点】</b>存储转发 + 流水线：总时延 = 发送时延 + 传播时延。</p>
<p><b>【思路】</b>画出时空图：第 1 个分组要经过 m 段链路的存储转发，第 1 段发送用 L/R，之后每段再各用 L/R，共 m·L/R；其余 n−1 个分组在源端依次排队发送，每个再增加 L/R。于是发送时延合计 = mL/R + (n−1)L/R = (n+m−1)L/R。传播时延 = m·D/S（最后一个分组也要走完 m 段）。</p>
<p><b>【易错】</b>写成 nL/R + mL/R + mD/S，多算了一段；或忘记最后一个分组也要传播 m 段。若 n = 1，公式退化为 mL/R + mD/S，可用来检查。</p>""",
)

add(
    num=5,
    topic="端到端时延（教材 P10、P11）",
    en="""<b>P10.</b> Consider a packet of length L that begins at end system A and travels over three links to a destination end system. These three links are connected by two packet switches. Let d<sub>i</sub>, s<sub>i</sub>, and R<sub>i</sub> denote the length, propagation speed, and the transmission rate of link i, for i = 1, 2, 3. The packet switch delays each packet by d<sub>proc</sub>. Assuming no queuing delays, in terms of d<sub>i</sub>, s<sub>i</sub>, R<sub>i</sub> (i = 1, 2, 3), and L, what is the total end-to-end delay for the packet? Suppose now the packet is 1,500 bytes, the propagation speed on all three links is 2.5×10<sup>8</sup> m/s, the transmission rates of all three links are 2 Mbps, the packet switch processing delay is 3 msec, the length of the first link is 5,000 km, the length of the second link is 4,000 km, and the length of the last link is 1,000 km. For these values, what is the end-to-end delay?<br><br>
<b>P11.</b> In the above problem, suppose R<sub>1</sub> = R<sub>2</sub> = R<sub>3</sub> = R and d<sub>proc</sub> = 0. Further suppose the packet switch does not store-and-forward packets but instead immediately transmits each bit it receives before waiting for the entire packet to arrive. What is the end-to-end delay?""",
    trans="""<b>P10.</b> 长度为 L 的分组从端系统 A 出发，经过三段链路和两个分组交换机到达目的端系统。设第 i 段链路的长度、传播速率、传输速率分别为 d<sub>i</sub>、s<sub>i</sub>、R<sub>i</sub>（i = 1, 2, 3），每个交换机对每个分组的处理时延为 d<sub>proc</sub>，忽略排队时延。求端到端总时延的表达式。若分组长 1500 字节，三段链路传播速率均为 2.5×10<sup>8</sup> m/s、传输速率均为 2 Mbps，交换机处理时延 3 ms，三段链路长度分别为 5000 km、4000 km、1000 km，求具体端到端时延。<br><br>
<b>P11.</b> 在上一题中，设 R<sub>1</sub> = R<sub>2</sub> = R<sub>3</sub> = R、d<sub>proc</sub> = 0；并假设交换机不采用存储转发，而是收到一位就立即转发一位（直通交换）。求端到端时延。""",
    ans="""P10：d<sub>end-end</sub> = Σ(L/R<sub>i</sub> + d<sub>i</sub>/s<sub>i</sub>) + 2d<sub>proc</sub>，代入得 64 ms。<br>P11：d<sub>end-end</sub> = L/R + Σd<sub>i</sub>/s<sub>i</sub> = 6 + 40 = 46 ms。""",
    ana="""<p><b>【考点】</b>端到端时延 = 各段发送时延 + 各段传播时延 + 各交换机处理时延（+排队时延）。</p>
<p><b>【P10 步骤】</b>① L = 1500 字节 = 1500×8 = 12,000 bit；② 每段发送时延 = 12,000 ÷ 2×10<sup>6</sup> = 6 ms，三段共 18 ms；③ 传播时延：5000 km ÷ 2.5×10<sup>8</sup> m/s = 20 ms，4000 km → 16 ms，1000 km → 4 ms，共 40 ms；④ 两个交换机各 3 ms，共 6 ms；⑤ 总计 18 + 40 + 6 = 64 ms。</p>
<p><b>【P11 步骤】</b>直通交换下，交换机收到第一位就转发，不再等整个分组；整条路径上相当于只有源端的一次串行发送，发送时延只算一份 L/R = 6 ms，传播时延仍为 40 ms，故 46 ms。</p>
<p><b>【易错】</b>1500 字节必须换算成 bit；P11 不是 3×6 ms，直通交换把三段发送时延"重叠"成了一段。</p>""",
)

add(
    num=6,
    topic="奈奎斯特定理 / QAM",
    en="""Under the condition of no noise, if the frequency bandwidth of a communication link is 6 kHz and QAM modulation technology with 4 phases and 2 amplitudes in each phase is adopted, what is the maximum data transmission rate of the communication link?""",
    trans="""无噪声条件下，某通信链路的频带宽度为 6 kHz，采用 QAM 调制，每个相位有 4 种相位、2 种幅度。求该链路的最大数据传输速率。""",
    ans="""36 kbps。""",
    ana="""<p><b>【考点】</b>无噪声信道用奈奎斯特定理 C = 2W·log<sub>2</sub>M。</p>
<p><b>【步骤】</b>① 每个码元可取的符号数 M = 4 种相位 × 2 种幅度 = 8；② 每码元携带 log<sub>2</sub>8 = 3 bit；③ C = 2 × 6 kHz × 3 = 36 kbps。</p>
<p><b>【易错】</b>无噪声条件用奈奎斯特，不要用香农公式；M 是相位与幅度的组合数（4×2），不是 4+2。</p>""",
)

add(
    num=7,
    topic="电路交换 vs 分组交换 / 统计复用",
    en="""Suppose users share a 2 Mbps link. Also suppose each user transmits continuously at 1 Mbps when transmitting, but each user transmits only 20 percent of the time.<br>
a. When circuit switching is used, how many users can be supported?<br>
b. For the remainder of this problem, suppose packet switching is used. Why will there be essentially no queuing delay before the link if two or fewer users transmit at the same time? Why will there be a queuing delay if three users transmit at the same time?<br>
c. Find the probability that a given user is transmitting.<br>
d. Suppose now there are three users. Find the probability that at any given time, all three users are transmitting simultaneously. Find the fraction of time during which the queue grows.""",
    trans="""假设用户共享一条 2 Mbps 链路，每个用户在发送时以 1 Mbps 连续发送，但只有 20% 的时间在发送。<br>
a. 采用电路交换时最多支持多少用户？<br>
b. 改用分组交换。为什么两个或更少用户同时发送时基本没有排队时延？三个用户同时发送时为什么会有排队时延？<br>
c. 求某用户正在发送的概率。<br>
d. 设有三个用户，求任意时刻三个用户同时发送的概率；求队列增长的时间比例。""",
    ans="""a）2 个用户；b）见解析；c）0.2；d）0.008，队列增长的时间比例为 0.008。""",
    ana="""<p><b>【考点】</b>电路交换预分配资源、分组交换统计复用；二项分布。</p>
<p><b>【a】</b>电路交换为每个用户固定预留 1 Mbps，2 Mbps ÷ 1 Mbps = 2 个用户。</p>
<p><b>【b】</b>分组交换按需使用带宽。2 个用户同时发送共需 2 Mbps，恰好等于链路容量，分组可以立即发出，不排队；3 个用户同时发送共需 3 Mbps，超过容量 2 Mbps，多出的 1 Mbps 必须在缓冲区排队，故产生排队时延。</p>
<p><b>【c】</b>用户发送时间占 20%，故任意时刻正在发送的概率 p = 0.2。</p>
<p><b>【d】</b>三个用户相互独立，同时发送的概率 = 0.2<sup>3</sup> = 0.008。队列只有在总需求超过链路容量的时段才增长，这里即三人同时发送的时段，因此队列增长的时间比例也是 0.008。</p>
<p><b>【易错】</b>d 问的是"时间比例"，不是"平均队列长度"；三个用户时，两人同时发送仍不排队（2 Mbps = 容量），只有三人同时发送才排队。</p>""",
)

add(
    num=8,
    topic="节点时延：有线 vs 无线",
    en="""A user can directly connect to a server through either long-range wireless or a twisted-pair cable for transmitting a 1500-bytes file. The transmission rates of the wireless and wired media are 2 and 100 Mbps, respectively. Assume that the propagation speed in air is 3×10<sup>8</sup> m/s, while the speed in the twisted pair is 2×10<sup>8</sup> m/s. If the user is located 1 km away from the server, what is the nodal delay when using each of the two technologies?""",
    trans="""用户可通过远距离无线或双绞线直接连接服务器，传输 1500 字节的文件。无线与有线的传输速率分别为 2 Mbps 和 100 Mbps；空气中传播速率 3×10<sup>8</sup> m/s，双绞线中为 2×10<sup>8</sup> m/s。用户距服务器 1 km，求两种技术下的节点时延。""",
    ans="""有线约 0.125 ms；无线约 6.003 ms。""",
    ana="""<p><b>【考点】</b>节点时延 = 发送时延 + 传播时延（题目未给处理与排队时延，忽略）。</p>
<p><b>【步骤】</b>① 文件长度 = 1500×8 = 12,000 bit；② 有线：发送 12,000 ÷ 100×10<sup>6</sup> = 1.2×10<sup>-4</sup> s = 0.12 ms，传播 1000 ÷ 2×10<sup>8</sup> = 5×10<sup>-6</sup> s = 0.005 ms，合计 0.125 ms；③ 无线：发送 12,000 ÷ 2×10<sup>6</sup> = 6×10<sup>-3</sup> s = 6 ms，传播 1000 ÷ 3×10<sup>8</sup> ≈ 3.33×10<sup>-6</sup> s ≈ 0.0033 ms，合计约 6.003 ms。</p>
<p><b>【结论】</b>本例中有线比无线快约 48 倍，瓶颈在发送速率而非传播距离。</p>
<p><b>【易错】</b>1500 字节忘记乘 8；把传播速率 3×10<sup>8</sup> m/s 与带宽混用。</p>""",
)

add(
    num=9,
    topic="传播时延与发送时延（教材 P6）",
    en="""<b>P6.</b> This elementary problem begins to explore propagation delay and transmission delay, two central concepts in data networking. Consider two hosts, A and B, connected by a single link of rate R bps. Suppose that the two hosts are separated by m meters, and suppose the propagation speed along the link is s meters/sec. Host A is to send a packet of size L bits to Host B.<br>
a. Express the propagation delay, d<sub>prop</sub>, in terms of m and s.<br>
b. Determine the transmission time of the packet, d<sub>trans</sub>, in terms of L and R.<br>
c. Ignoring processing and queuing delays, obtain an expression for the end-to-end delay.<br>
d. Suppose Host A begins to transmit the packet at time t = 0. At time t = d<sub>trans</sub>, where is the last bit of the packet?<br>
e. Suppose d<sub>prop</sub> is greater than d<sub>trans</sub>. At time t = d<sub>trans</sub>, where is the first bit of the packet?<br>
f. Suppose d<sub>prop</sub> is less than d<sub>trans</sub>. At time t = d<sub>trans</sub>, where is the first bit of the packet?<br>
g. Suppose s = 2.5×10<sup>8</sup> m/s, L = 120 bits, and R = 56 kbps. Find the distance m so that d<sub>prop</sub> equals d<sub>trans</sub>.""",
    trans="""<b>P6.</b> 主机 A、B 经一条速率 R bps 的链路相连，相距 m 米，传播速率 s 米/秒。A 向 B 发送长 L bit 的分组。<br>
a. 用 m、s 表示传播时延 d<sub>prop</sub>；<br>
b. 用 L、R 表示发送时延 d<sub>trans</sub>；<br>
c. 忽略处理与排队时延，写出端到端时延；<br>
d. A 在 t = 0 开始发送，t = d<sub>trans</sub> 时最后一个比特在哪里？<br>
e. 若 d<sub>prop</sub> &gt; d<sub>trans</sub>，t = d<sub>trans</sub> 时第一个比特在哪里？<br>
f. 若 d<sub>prop</sub> &lt; d<sub>trans</sub>，t = d<sub>trans</sub> 时第一个比特在哪里？<br>
g. 设 s = 2.5×10<sup>8</sup> m/s、L = 120 bit、R = 56 kbps，求使 d<sub>prop</sub> = d<sub>trans</sub> 的距离 m。""",
    ans="""a）m/s；b）L/R；c）m/s + L/R；d）最后一个比特刚离开 A（位于 A 的出口）；e）第一个比特仍在链路中，尚未到达 B；f）第一个比特已到达 B；g）m = 536 km。""",
    ana="""<p><b>【考点】</b>发送时延（把比特推上链路）与传播时延（比特在介质中行进）相互独立。</p>
<p><b>【a—c】</b>d<sub>prop</sub> = m/s；d<sub>trans</sub> = L/R；端到端时延 = m/s + L/R。</p>
<p><b>【d】</b>t = d<sub>trans</sub> 时最后一个比特刚好发送完毕，位置在 A 的出口（刚进入链路）。</p>
<p><b>【e】</b>d<sub>prop</sub> &gt; d<sub>trans</sub> 表示链路很长、比特"跑得慢"，第一个比特已走了 d<sub>trans</sub>·s = (L/R)s &lt; m，仍在链路中，未到 B。</p>
<p><b>【f】</b>d<sub>prop</sub> &lt; d<sub>trans</sub> 表示第一个比特在发送结束前就已到达 B。</p>
<p><b>【g】</b>令 L/R = m/s，得 m = Ls/R = 120×2.5×10<sup>8</sup> ÷ 56,000 ≈ 5.36×10<sup>5</sup> m = 536 km。</p>
<p><b>【易错】</b>d 问的是"最后一个比特"，不要答成第一个比特；e、f 两问要结合"第一个比特已经走了多远"判断，而不是看最后一个比特。</p>""",
)

add(
    num=10,
    topic="分组交换 / 二项分布（教材 P8）",
    en="""<b>P8.</b> Suppose users share a 3 Mbps link. Also suppose each user requires 150 kbps when transmitting, but each user transmits only 10 percent of the time.<br>
a. When circuit switching is used, how many users can be supported?<br>
b. For the remainder of this problem, suppose packet switching is used. Find the probability that a given user is transmitting.<br>
c. Suppose there are 120 users. Find the probability that at any given time, exactly n users are transmitting simultaneously. (Hint: Use the binomial distribution.)<br>
d. Find the probability that there are 21 or more users transmitting simultaneously.""",
    trans="""用户共享 3 Mbps 链路，每个用户发送时需 150 kbps，但只有 10% 的时间在发送。<br>
a. 电路交换时最多支持多少用户？<br>
b. 改用分组交换，求某用户正在发送的概率；<br>
c. 设 120 个用户，求任意时刻恰有 n 个用户同时发送的概率（提示：二项分布）；<br>
d. 求 21 个或更多用户同时发送的概率。""",
    ans="""a）20 个；b）0.1；c）C(120,n)·0.1<sup>n</sup>·0.9<sup>120−n</sup>；d）约 0.003（中心极限定理近似；二项分布精确值约 0.0079）。""",
    ana="""<p><b>【考点】</b>电路交换的资源预留与分组交换的统计复用；二项分布与中心极限定理。</p>
<p><b>【a】</b>3 Mbps ÷ 150 kbps = 20 个用户。</p>
<p><b>【b】</b>发送时间占 10%，故 p = 0.1。</p>
<p><b>【c】</b>120 个用户独立，同时发送人数 X ~ B(120, 0.1)，P(X = n) = C(120,n) p<sup>n</sup>(1−p)<sup>120−n</sup>。</p>
<p><b>【d】</b>P(X ≥ 21) = 1 − Σ<sub>n=0</sub><sup>20</sup> C(120,n)p<sup>n</sup>(1−p)<sup>120−n</sup>。用中心极限定理：μ = 12，σ = √(120×0.1×0.9) = 3.286，z = (21−12)/3.286 ≈ 2.74，P ≈ 1 − 0.997 = 0.003。若用连续性修正 z = (20.5−12)/3.286 ≈ 2.59，得约 0.005；二项分布精确求和约 0.0079。考试按题目要求的近似方法作答，通常写 0.003。</p>
<p><b>【易错】</b>c 问的 n 是变量，不要代入具体数；d 问是"21 个或更多"，注意用 1 减去 0～20 的累计概率。</p>""",
)

add(
    num=11,
    topic="路由器排队（教材 P10 图 1.16）",
    en="""<b>P10.</b> Consider the network illustrated in Figure 1.16. Assume the two hosts on the left of the figure start transmitting packets of 1500 bytes at the same time towards Router B. Suppose the link rates between the hosts and Router A is 4 Mbps. One link has a 6 ms propagation delay and the other has a 2 ms propagation delay. Will queuing delay occur at Router A?""",
    trans="""考虑图 1.16 的网络。左侧两台主机同时向路由器 B 发送 1500 字节的分组。主机到路由器 A 的链路速率均为 4 Mbps，其中一条链路传播时延为 6 ms，另一条为 2 ms。路由器 A 处会产生排队时延吗？""",
    ans="""不会。""",
    ana="""<p><b>【考点】</b>排队是否发生取决于"分组到达路由器输出端口的时刻是否重叠"。</p>
<p><b>【步骤】</b>① 1500 字节 = 12,000 bit，在 4 Mbps 链路上的发送时延 = 12,000 ÷ 4×10<sup>6</sup> = 3 ms；② 两个分组同时开始发送，到达路由器 A 的时刻分别为 3 + 2 = 5 ms（短传播时延链路）和 3 + 6 = 9 ms（长传播时延链路）；③ 第一个分组在 A 的输出链路上再发送 3 ms，占用 5～8 ms；④ 第二个分组 9 ms 才到达，此时第一个分组已发送完毕，输出端口空闲。</p>
<p><b>【结论】</b>两个分组到达 A 的时间相差 4 ms，大于一个分组的发送时间 3 ms，因此不会排队。</p>
<p><b>【易错】</b>只比较两条链路的传播时延差（4 ms）与发送时延（3 ms）即可判断；若题目改成输出链路速率更低，则即使到达不重叠也可能排队。</p>""",
)

add(
    num=12,
    topic="流量强度与排队时延（教材 P14）",
    en="""<b>P14.</b> Consider the queuing delay in a router buffer. Let I denote traffic intensity; that is, I = La/R. Suppose that the queuing delay takes the form IL/(R(1−I)) for I &lt; 1.<br>
a. Provide a formula for the total delay, that is, the queuing delay plus transmission delay.<br>
b. Plot the total delay as a function of L/R.""",
    trans="""考虑路由器缓冲区的排队时延。设流量强度 I = La/R，并假设当 I &lt; 1 时排队时延为 IL/[R(1−I)]。<br>
a. 写出总时延（排队时延 + 发送时延）的公式；<br>
b. 画出总时延随 L/R 变化的曲线。""",
    ans="""a）总时延 = (L/R)/(1−I)；b）令 x = L/R，总时延 = x/(1−ax)，随 x 增大而增大，x → 1/a 时趋于无穷。""",
    ana="""<p><b>【考点】</b>流量强度 I = La/R 的物理含义：到达速率与链路服务速率之比。</p>
<p><b>【a】</b>总时延 = IL/[R(1−I)] + L/R = L/R·[I/(1−I) + 1] = (L/R)/(1−I)。</p>
<p><b>【b】</b>令 x = L/R，则总时延 = x/(1−a x)。x = 0 时为 0；x 增大时分子增大、分母减小，总时延单调上升；当 x → 1/a（即 I → 1）时分母趋于 0，总时延趋于无穷大。</p>
<p><b>【结论】</b>流量强度接近 1 时，排队时延会急剧恶化，这是网络拥塞的根本原因；设计网络时应让平均流量强度明显小于 1。</p>
<p><b>【易错】</b>不要把 I 与 L/R 混为一谈：I = aL/R 还乘了平均到达率 a。</p>""",
)

add(
    num=13,
    topic="CSMA/CD 冲突检测时间",
    en="""A LAN adopts CSMA/CD protocol to realize the media access control. The data transmission rate is 10 Mbps, the distance between host A and host B is 2 km, and the signal propagation speed is 200,000 km/s. If there is a conflict when two hosts send data, how long will it take from the time when they start sending data to the time when both hosts detect the conflict? (What is the minimum and maximum duration?)""",
    trans="""某局域网采用 CSMA/CD 协议进行介质访问控制，数据传输速率 10 Mbps，主机 A、B 相距 2 km，信号传播速率 200,000 km/s。若两主机发送数据时发生冲突，从开始发送到双方都检测到冲突需要多长时间？（求最短与最长时间）""",
    ans="""最短 10 μs，最长 20 μs。""",
    ana="""<p><b>【考点】</b>CSMA/CD 的争用期 2τ：τ 为单程传播时延。</p>
<p><b>【步骤】</b>① τ = 2 km ÷ 200,000 km/s = 10<sup>-5</sup> s = 10 μs；② 最短：A、B 同时发送，冲突发生在链路中点，冲突信号传回两端各需 τ，双方在 τ = 10 μs 时检测到；③ 最长：A 的信号几乎到达 B 时 B 才开始发送，B 立即检测到冲突，而冲突信号还要传回 A，A 在 2τ = 20 μs 时检测到。</p>
<p><b>【结论】</b>检测到冲突的时间在 τ ～ 2τ 之间，2τ 称为争用期（碰撞窗口）。</p>
<p><b>【易错】</b>把最短时间答成 0 或 2τ；注意题目问的是"双方都检测到"，最坏情况要算冲突信号回传 A 的时间。</p>""",
)

add(
    num=14,
    topic="二进制指数退避（教材 R6）",
    en="""<b>R6.</b> In CSMA/CD, after the fifth collision, what is the probability that a node chooses K = 4? The result K = 4 corresponds to a delay of how many seconds on a 10 Mbps Ethernet?""",
    trans="""在 CSMA/CD 中，第 5 次冲突后，节点选择 K = 4 的概率是多少？在 10 Mbps 以太网上，K = 4 对应的退避时间是多少秒？""",
    ans="""概率 1/32；退避时间 204.8 μs。""",
    ana="""<p><b>【考点】</b>二进制指数退避：第 n 次冲突后从 {0, 1, …, 2<sup>n</sup>−1} 中随机取 K。</p>
<p><b>【步骤】</b>① 第 5 次冲突后 K ∈ {0, 1, …, 31}，共 32 个取值，P(K = 4) = 1/32；② 10 Mbps 以太网一个争用期 = 512 bit 时间 = 512 ÷ 10<sup>7</sup> = 51.2 μs；③ 退避时间 = K × 51.2 μs = 4 × 51.2 = 204.8 μs。</p>
<p><b>【易错】</b>第 n 次冲突后的范围是 2<sup>n</sup> 个值，不是 2<sup>n−1</sup>；以太网争用期是 512 bit 时间（51.2 μs），不是 512 μs。</p>""",
)

add(
    num=15,
    topic="CRC 循环冗余校验（教材 P5）",
    en="""<b>P5.</b> Consider the generator G = 1001, and suppose that D has the value 11000111010. What is the value of R?""",
    trans="""设生成多项式 G = 1001，数据 D = 11000111010，求 CRC 余数 R。""",
    ans="""R = 110。""",
    ana="""<p><b>【考点】</b>CRC：在 D 后补 (生成多项式位数 − 1) 个 0，做模 2 除法，余数即为 R。</p>
<p><b>【步骤】</b>① G = 1001 为 4 位，补 3 个 0：11000111010 000；② 用 1001 对 11000111010000 做模 2 除法（异或），逐位消去最高位 1；③ 余数为 110。</p>
<p><b>【校验】</b>把 R 接到 D 后得到 11000111010110，应能被 1001 整除（余数为 0）。</p>
<p><b>【易错】</b>补 0 的个数是 G 的位数减 1（这里 3 个），不是 G 的位数；模 2 除法用异或，不借位。</p>""",
)

add(
    num=16,
    topic="CRC 练习（教材 P6）",
    en="""<b>P6.</b> Rework the previous problem, but suppose that D has the value<br>
a. 01101010101<br>b. 11111010101<br>c. 10001100001""",
    trans="""重做上一题，设数据 D 分别为：<br>a. 01101010101　b. 11111010101　c. 10001100001""",
    ans="""a）R = 011；b）R = 011；c）R = 110。""",
    ana="""<p><b>【考点】</b>同一生成多项式 G = 1001，对不同数据求 CRC 余数。</p>
<p><b>【方法】</b>每组数据后补 3 个 0，用 1001 做模 2 除法：<br>
a. 01101010101 → 余数 011；<br>
b. 11111010101 → 余数 011；<br>
c. 10001100001 → 余数 110。</p>
<p><b>【提示】</b>a 与 b 的最高位不同但余数相同，说明 CRC 只对"能被 G 整除"这一性质敏感，不能仅凭余数反推数据。</p>
<p><b>【易错】</b>前导 0 不要省略；余数必须写满 3 位（如 011 不能写成 11）。</p>""",
)

add(
    num=17,
    topic="时隙 ALOHA 效率推导（教材 P8）",
    en="""<b>P8.</b> In Section 6.3, we provided an outline of the derivation of the efficiency of slotted ALOHA. In this problem we'll complete the derivation.<br>
a. Recall that when there are N active nodes, the efficiency of slotted ALOHA is Np(1−p)<sup>N−1</sup>. Find the value of p that maximizes this expression.<br>
b. Using the value of p found in (a), find the efficiency of slotted ALOHA by letting N approach infinity. Hint: (1 − 1/N)<sup>N</sup> approaches 1/e as N approaches infinity.""",
    trans="""<b>P8.</b> 教材 6.3 节给出了时隙 ALOHA 效率推导的提纲，本题补全推导。<br>
a. 当有 N 个活跃节点时，时隙 ALOHA 的效率为 Np(1−p)<sup>N−1</sup>，求使该式最大的 p；<br>
b. 用 (a) 求得的 p，令 N → ∞，求时隙 ALOHA 的极限效率（提示：(1−1/N)<sup>N</sup> → 1/e）。""",
    ans="""a）p = 1/N；b）效率 → 1/e ≈ 0.368（36.8%）。""",
    ana="""<p><b>【考点】</b>时隙 ALOHA 的效率：某时隙恰有一个节点发送的概率。</p>
<p><b>【a】</b>E(p) = Np(1−p)<sup>N−1</sup>。对 p 求导：E′(p) = N(1−p)<sup>N−2</sup>[1 − Np]，令其为 0，得 p = 1/N（p = 1 时 E = 0，为极小值）。</p>
<p><b>【b】</b>代入 p = 1/N：E = N·(1/N)·(1−1/N)<sup>N−1</sup> = (1−1/N)<sup>N−1</sup>。当 N → ∞ 时，(1−1/N)<sup>N</sup> → 1/e，故 E → 1/e ≈ 0.368。</p>
<p><b>【结论】</b>时隙 ALOHA 的最大效率为 36.8%；纯 ALOHA 的效率还要再减半，约为 18.4%。</p>
<p><b>【易错】</b>求导时注意 (1−p)<sup>N−1</sup> 的指数；不要把 p = 1/N 代成 p = 1。</p>""",
)

add(
    num=18,
    topic="CRC 再练（与 15、16 题重复）",
    en="""Consider the generator G = 1001, and 1) suppose that D has the value 11000111010. What is the value of R?<br>
2) If D has the value 11111010101, what is the value of R?""",
    trans="""设生成多项式 G = 1001，1）D = 11000111010，求 R；2）D = 11111010101，求 R。""",
    ans="""1）R = 110；2）R = 011。""",
    ana="""<p><b>【考点】</b>与第 15、16 题相同的 CRC 模 2 除法，可对照练习。</p>
<p><b>【步骤】</b>① G = 1001 为 4 位，补 3 个 0；② 模 2 除：<br>
1）11000111010 → 余数 110；<br>
2）11111010101 → 余数 011。</p>
<p><b>【易错】</b>余数位数固定为 3 位；D 的前导 0 不能丢。</p>""",
)

add(
    num=19,
    topic="Dijkstra 最短路径",
    en="""Consider the following network. With the indicated link costs, use Dijkstra's shortest-path algorithm to compute the shortest path from x to all network nodes. Give the shortest-path tree and the forwarding table from x to all network nodes.""",
    trans="""考虑下图网络及链路代价，用 Dijkstra 算法计算从 x 到所有节点的最短路径，给出最短路径树和 x 的转发表。""",
    ans="""最短距离：y = 6，z = 8，v = 3，w = 6，u = 6，t = 7。转发表：y→y，z→z，v→v，w→w，u→v，t→v。""",
    ana="""<p><b>【考点】</b>Dijkstra 贪心算法：每次从未确定节点中选距离最小者加入集合 N′，再用它松弛邻居。</p>
<p><b>【步骤】</b>N′ 从 {x} 开始：D(y)=6，D(z)=8，D(v)=3，D(w)=6，其余 ∞。<br>
① 选 v(3)：经 v 得 D(t)=3+4=7，D(u)=3+3=6，D(w)=min(6,3+4)=6；<br>
② 选 y(6)：经 y 到 t 为 6+7=13、到 z 为 18，均不改进；<br>
③ 选 w(6)：经 w 到 u 为 6+3=9，不改进；<br>
④ 选 u(6)：经 u 到 t 为 6+2=8，不改进；<br>
⑤ 选 t(7)：经 t 到 u 为 9，不改进；<br>
⑥ 选 z(8)：结束。</p>
<p><b>【最短路径树】</b>x–y(6)、x–z(8)、x–v(3)、x–w(6)、v–u(3)、v–t(4)。</p>
<p><b>【转发表】</b>目的 y 经 y；z 经 z；v 经 v；w 经 w；u 经 v；t 经 v。</p>
<p><b>【易错】</b>x→t 的最短路径是 x–v–t = 7，不是 x–y–t = 13；x→u 是 x–v–u = 6，不是 x–w–u = 9。距离相同的节点（如 w 与 u 均为 6）加入顺序可交换，结果不变。</p>""",
    fig="p16_x481.jpeg",
)

add(
    num=20,
    topic="报文交换 vs 分组交换",
    en="""L = 7.5 Mbits, R = 1.5 Mbps, t<sub>prop</sub> = propagation delay of each link. Divide the message into 5000 small packets: l = 1.5 kbits.<br>
(1) Calculate the end-to-end delay of message switching (数据不分组，直接发送) and packet switching (数据分组后发送).<br>
(2) Explain why message switching is replaced by packet switching in the Internet.""",
    trans="""报文长度 L = 7.5 Mbit，链路速率 R = 1.5 Mbps，每段链路传播时延为 t<sub>prop</sub>，路径共 3 段链路。将报文分成 5000 个小分组，每组长 l = 1.5 kbit。<br>
（1）分别计算报文交换（不分组，整报文发送）和分组交换的端到端时延；<br>
（2）说明 Internet 为什么用分组交换取代报文交换。""",
    ans="""（1）报文交换：15 + 3t<sub>prop</sub> s；分组交换：5.002 + 3t<sub>prop</sub> s。（2）见解析。""",
    ana="""<p><b>【考点】</b>存储转发时延：报文交换整报文逐段转发，分组交换可流水线转发。</p>
<p><b>【报文交换】</b>整报文 7.5 Mbit 在每段链路上的发送时间 = 7.5 ÷ 1.5 = 5 s；3 段存储转发共 3×5 = 15 s，加 3 段传播时延 3t<sub>prop</sub>，总时延 = 15 + 3t<sub>prop</sub> s。</p>
<p><b>【分组交换】</b>每组 1.5 kbit，发送时间 = 1.5 k ÷ 1.5 M = 1 ms；共 n = 5000 组。第 1 组经过 3 段需 3 ms，之后每组再增加 1 ms，总发送时延 = (5000 + 2)×1 ms = 5.002 s；加 3t<sub>prop</sub>，总时延 = 5.002 + 3t<sub>prop</sub> s。</p>
<p><b>【（2）】</b>分组交换把长报文切成短分组，实现流水线传输，端到端时延大幅下降（本例 15 s → 5.002 s）；短分组占用缓冲区小，路由器无需为整个报文预留存储；出错时只需重传一个小分组，而不是整个报文；多个流可以更公平地共享链路。</p>
<p><b>【易错】</b>分组交换的总发送时延是 (n + k − 1)l/R（k 段链路），不是 n·k·l/R；本例 n = 5000、k = 3，故为 5002 ms。</p>""",
    fig="p17_x486.jpeg",
)

add(
    num=21,
    topic="电路交换与分组交换的时延条件",
    en="""The message to be sent is X (bits) in total. There are K links from the source to the destination. The propagation delay of each link is D (s) and the bandwidth is R (bps). In circuit switching, the circuit establishment time is S (s). In packet switching, the message can be divided into several packets with P (bits) length. It is assumed that the processing time and queuing time of the message/packets at each node are ignored.<br>
Q: Under what conditions is the end-to-end delay of circuit switching greater than that of packet switching?""",
    trans="""待发送报文共 X bit，源到目的共 K 段链路，每段传播时延 D 秒、带宽 R bps。电路交换的建链时间为 S 秒；分组交换把报文分成若干长度为 P bit 的分组。忽略各节点的处理与排队时延。问：在什么条件下电路交换的端到端时延大于分组交换？""",
    ans="""S &gt; (K − 1)P/R 时，电路交换时延大于分组交换。""",
    ana="""<p><b>【考点】</b>两种交换方式的端到端时延表达式。</p>
<p><b>【电路交换】</b>T<sub>电路</sub> = S + X/R + K·D。</p>
<p><b>【分组交换】</b>报文分成 X/P 个分组，采用存储转发流水线。总发送时延 = X/R + (K−1)P/R（最后一个分组还要经过后面 K−1 段，每段 P/R），传播时延 = K·D，故 T<sub>分组</sub> = X/R + (K−1)P/R + K·D。</p>
<p><b>【比较】</b>令 T<sub>电路</sub> &gt; T<sub>分组</sub>：S + X/R + KD &gt; X/R + (K−1)P/R + KD，消去相同项得 S &gt; (K−1)P/R。</p>
<p><b>【说明】</b>原文档答案处写作 "s 大于 kp/b"，是笔误；正确条件是 (K−1)P/R，手写批注也已改为 (K−1)P/R。</p>
<p><b>【易错】</b>分组交换多出的不是 K·P/R，而是 (K−1)·P/R——第一个分组的 P/R 已包含在 X/R 中。</p>""",
)

add(
    num=22,
    topic="以太网 CSMA/CD 与 802.11 CSMA/CA",
    en="""Ethernet is by far the most prevalent wired LAN technology. Ethernet uses CSMA/CD (carrier sense multiple access with collision detection) media access protocol with binary exponential backoff to address the collision problem in a shared broadcast link.<br>
a) In a network using CSMA/CD protocol, the transmission medium is a complete cable, the transmission rate is 1 Gbps, and the speed of signal propagation in the cable is 200,000 km/s. If the minimum length of the data frame is 1000 bits, what should be the distance between the farthest two nodes? (m)<br>
b) According to the binary exponential backoff algorithm, after the 11th collision, what is the probability that a node chooses K = 5? The result K = 5 corresponds to a delay of how many seconds on a 10 Mbps Ethernet?<br>
c) For 802.11 wireless LANs, the CSMA with collision avoidance mechanism (CSMA/CA) is used instead of collision detection. Please briefly describe how 802.11 implements collision avoidance.""",
    trans="""以太网采用 CSMA/CD 与二进制指数退避解决共享广播链路的冲突问题。<br>
a）某 CSMA/CD 网络使用完整电缆，传输速率 1 Gbps，信号传播速率 200,000 km/s。若最小数据帧长为 1000 bit，最远两节点间距离应为多少米？<br>
b）按二进制指数退避算法，第 11 次冲突后节点选择 K = 5 的概率是多少？在 10 Mbps 以太网上 K = 5 对应多长退避时间？<br>
c）802.11 无线局域网为什么用 CSMA/CA 而不是冲突检测？简述 802.11 如何实现冲突避免。""",
    ans="""a）100 m；b）1/1024，256 μs；c）见解析。""",
    ana="""<p><b>【a】</b>为保证发送端在发完最小帧之前能检测到冲突，需 L<sub>min</sub>/R ≥ 2D/v，即 D ≤ L<sub>min</sub>·v/(2R) = 1000×2×10<sup>8</sup> ÷ (2×10<sup>9</sup>) = 100 m。</p>
<p><b>【b】</b>二进制指数退避在第 n 次冲突后从 {0, …, 2<sup>n</sup>−1} 中取 K；n ≥ 10 时范围固定为 1024 个值，故第 11 次冲突后 P(K = 5) = 1/1024。10 Mbps 以太网一个争用期 = 512 bit 时间 = 51.2 μs，K = 5 的退避时间 = 5×51.2 = 256 μs。</p>
<p><b>【c】</b>802.11 的冲突避免：① 发送前先监听信道，空闲且经过 DIFS 后才发送；② 若信道忙则随机退避，退避计数器递减到 0 才发送；③ 可选 RTS/CTS 握手，先预约信道，解决隐藏终端问题；④ 接收方正确收到数据后回复 ACK，发送方收不到 ACK 就重传。</p>
<p><b>【易错】</b>a 中 v 的单位换算（200,000 km/s = 2×10<sup>8</sup> m/s）；b 中第 11 次冲突仍按 1024 个值（上限 10 次），不是 2048。</p>""",
)
