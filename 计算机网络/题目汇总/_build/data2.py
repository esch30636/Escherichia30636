# -*- coding: utf-8 -*-
ITEMS = []


def add(**kw):
    ITEMS.append(kw)


add(
    num=23,
    topic="五层协议栈（教材 P47 R23）",
    en="""<b>R23.</b> What are the five layers in the Internet protocol stack? What are the principal responsibilities of each of these layers?""",
    trans="""Internet 协议栈的五层分别是什么？各层的主要职责是什么？""",
    ans="""自顶向下：应用层、传输层、网络层、数据链路层、物理层。""",
    ana="""<p><b>【考点】</b>五层模型及各层职责（与第 29 题重复）。</p>
<p><b>【要点】</b>① 应用层：支持各类网络应用（HTTP、DNS、SMTP 等）；② 传输层：提供端到端（进程到进程）的数据传输，如 TCP 的可靠传输、UDP 的无连接传输；③ 网络层：数据报的路由与转发；④ 数据链路层：保证数据帧在相邻节点间的可靠传输，进行差错检测与介质访问控制；⑤ 物理层：在相邻节点链路上透明传输比特流。</p>
<p><b>【记忆】</b>应用—传输—网络—链路—物理，自顶向下；越往下越接近"比特在介质中怎么走"。</p>""",
)

add(
    num=24,
    topic="数字编码波形",
    en="""Please draw the signal waveform of 00110110 with NRZ-L, Manchester Coding, and Differential Manchester Coding.""",
    trans="""画出比特串 00110110 的 NRZ-L、曼彻斯特编码和差分曼彻斯特编码信号波形。""",
    ans="""见题后波形图。约定：NRZ-L 中 0 为低电平、1 为高电平；曼彻斯特编码 0 为"低→高"、1 为"高→低"；差分曼彻斯特编码每个码元中间必跳变，码元开始处 0 跳变、1 不跳变（设初始电平为高）。""",
    ana="""<p><b>【考点】</b>三种基带编码的规则。</p>
<p><b>【规则】</b>① NRZ-L：电平直接表示比特，0 低、1 高（极性可反，考试需与题目约定一致）；② 曼彻斯特：每个码元中间必有一次跳变，0 为前半高、后半低（即高→低），1 为前半低、后半高（低→高）——注意不同教材极性约定可能相反，本题按 IEEE 802.3 常用约定；③ 差分曼彻斯特：每个码元中间必跳变；码元开始处有跳变表示 0，无跳变表示 1，初始电平需假设（本题设第一个码元开始前为高电平）。</p>
<p><b>【易错】</b>曼彻斯特编码的"0/1 对应哪种跳变"在不同教材中可能相反，答题时先写清约定；差分曼彻斯特只看"码元开始处是否跳变"，不要与中间跳变混淆。</p>
<p><b>【小结】</b>曼彻斯特和差分曼彻斯特都含时钟信息，常用于以太网；NRZ-L 无自同步能力。</p>""",
    fig="WAVES",
)

add(
    num=25,
    topic="GBN 与 SR 的发送窗口上限",
    en="""Considering GBN protocol and SR protocol, assuming that the length of sequence number space is n, what is the maximum allowed sender window?""",
    trans="""对于 GBN 和 SR 协议，设序号空间长度为 n，发送窗口的最大允许值分别是多少？""",
    ans="""GBN：n − 1；SR：⌊n/2⌋（n 为偶数时常写 n/2）。""",
    ana="""<p><b>【考点】</b>序号空间与窗口大小的约束，核心是"接收方不能把新分组误认为旧分组的重传"。</p>
<p><b>【GBN】</b>接收窗口为 1，只按序接收。若发送窗口为 w，发送方可能连续发出 w 个分组；接收方期望的序号为 m，发送方窗口为 [m−w, m−1]。若 w = n，序号会绕回，接收方无法区分"新分组"与"重传"，故必须 w ≤ n−1。</p>
<p><b>【SR】</b>发送窗口和接收窗口均为 w。发送方窗口 [m−w, m−1]，接收方窗口 [m, m+w−1]；为避免两个窗口在序号空间上重叠，需 2w ≤ n，即 w ≤ n/2。</p>
<p><b>【易错】</b>GBN 是 n−1，不是 n；SR 是 n/2，不是 n−1。若 n 为奇数，SR 取 ⌊n/2⌋。</p>""",
)

add(
    num=26,
    topic="GBN 窗口与 ACK 取值（教材 P22）",
    en="""<b>P22.</b> Consider the GBN protocol with a sender window size of 4 and a sequence number range of 1,024. Suppose that at time t, the next in-order packet that the receiver is expecting has a sequence number of k. Assume that the medium does not reorder messages. Answer the following questions:<br>
a. What are the possible sets of sequence numbers inside the sender's window at time t? Justify your answer.<br>
b. What are all possible values of the ACK field in all possible messages currently propagating back to the sender at time t? Justify your answer.""",
    trans="""考虑 GBN 协议，发送窗口大小为 4，序号范围为 0～1023。设在时刻 t，接收方期望的下一个按序分组序号为 k，且介质不乱序。回答：<br>
a. 时刻 t 发送方窗口内可能的序号集合有哪些？说明理由。<br>
b. 时刻 t 正在回传给发送方的所有 ACK 中，ACK 字段的可能取值有哪些？说明理由。""",
    ans="""a）{k−4,…,k−1}、{k−3,…,k}、{k−2,…,k+1}、{k−1,…,k+2}、{k,…,k+3}。<br>b）ACK 字段可能为 k−1、k−2、k−3、k−4。""",
    ana="""<p><b>【考点】</b>GBN 的累积确认与发送窗口滑动。</p>
<p><b>【a】</b>接收方期望 k，说明它已正确收到 k−1 及之前的全部分组。发送方的窗口起点 send_base 是"最老的未确认分组"，它可以是 k−4、k−3、k−2、k−1、k（对应 0～4 个 ACK 尚未到达）；窗口长 4，故窗口分别为 [k−4,k−1]、[k−3,k]、[k−2,k+1]、[k−1,k+2]、[k,k+3]。</p>
<p><b>【b】</b>接收方已收到 k−1，故它发出的 ACK 至少到 k−1；尚未到达发送方的 ACK 只可能是 k−4、k−3、k−2、k−1（若发送方还在等 k−4 的确认，则 k−5 及更早的 ACK 必已到达）。ACK k 不可能出现，因为接收方还没收到分组 k。</p>
<p><b>【说明】</b>原文档手写批注写作"k−3、k−2、k−1、k"，其中 k 不可能出现，应为 k−4～k−1。</p>
<p><b>【易错】</b>发送窗口起点不一定等于 k；不要把"接收方期望 k"误认为"发送方已确认到 k"。</p>""",
)

add(
    num=27,
    topic="SR/GBN 与交替位协议（教材 P24）",
    en="""<b>P24.</b> Answer true or false to the following questions and briefly justify your answer:<br>
a. With the SR protocol, it is possible for the sender to receive an ACK for a packet that falls outside of its current window.<br>
b. With GBN, it is possible for the sender to receive an ACK for a packet that falls outside of its current window.<br>
c. The alternating-bit protocol is the same as the SR protocol with a sender and receiver window size of 1.<br>
d. The alternating-bit protocol is the same as the GBN protocol with a sender and receiver window size of 1.""",
    trans="""判断下列说法是否正确并简要说明理由：<br>
a. SR 协议中，发送方可能收到一个落在当前窗口之外的分组的 ACK；<br>
b. GBN 协议中，发送方可能收到一个落在当前窗口之外的分组的 ACK；<br>
c. 交替位协议与发送、接收窗口均为 1 的 SR 协议相同；<br>
d. 交替位协议与发送、接收窗口均为 1 的 GBN 协议相同。""",
    ans="""a、b、c、d 均正确（True）。""",
    ana="""<p><b>【考点】</b>窗口滑动与延迟到达的 ACK；窗口为 1 时三种协议等价。</p>
<p><b>【a】</b>正确。接收方的 ACK 可能延迟到达；当 ACK 到达时，发送窗口已经向前滑动，该 ACK 对应的分组已落在窗口之外，发送方会忽略它。</p>
<p><b>【b】</b>正确。GBN 的累积 ACK 同样可能延迟到达；例如发送方已滑过某分组，随后收到它的旧 ACK，该 ACK 已在窗口之外，发送方按规则忽略。</p>
<p><b>【c】</b>正确。窗口为 1 时，SR 退化为"发一个、等一个 ACK、再发下一个"，与交替位协议一致。</p>
<p><b>【d】</b>正确。GBN 在窗口为 1 时同样是停等协议；此时累积确认与单个确认没有区别。</p>
<p><b>【易错】</b>a、b 的关键是"ACK 在途延迟"，不是"发送方主动接收窗口外的 ACK"；c、d 的关键是窗口为 1 时乱序不可能发生。</p>""",
)

add(
    num=28,
    topic="接入技术分类",
    en="""List six access technologies. Classify each one as home access, enterprise access, or wide-area wireless access.""",
    trans="""列出六种接入技术，并将每种归类为家庭接入、企业接入或广域无线接入。""",
    ans="""① 拨号调制解调器（家庭）；② DSL（家庭/小型办公室）；③ 有线电视电缆（家庭）；④ 100 Mbps 交换式以太网（企业）；⑤ Wi-Fi 802.11（家庭/企业）；⑥ 3G/4G/5G（广域无线）。""",
    ana="""<p><b>【考点】</b>网络边缘的接入网分类。</p>
<p><b>【答案表】</b></p>
<table class="tbl"><tr><th>接入技术</th><th>中文</th><th>分类</th></tr>
<tr><td>Dial-up modem</td><td>拨号调制解调器</td><td>家庭接入</td></tr>
<tr><td>DSL</td><td>数字用户线</td><td>家庭/小型办公室</td></tr>
<tr><td>Cable (HFC)</td><td>有线电视电缆</td><td>家庭接入</td></tr>
<tr><td>Switched Ethernet</td><td>交换式以太网</td><td>企业接入</td></tr>
<tr><td>Wi-Fi (802.11)</td><td>无线局域网</td><td>家庭/企业接入</td></tr>
<tr><td>3G/4G/5G</td><td>蜂窝移动网络</td><td>广域无线接入</td></tr></table>
<p><b>【易错】</b>DSL 与 Cable 都属于家庭宽带，但 DSL 走电话线、Cable 走有线电视同轴电缆；Wi-Fi 是局域网接入，不属于广域无线。</p>""",
)

add(
    num=29,
    topic="五层协议栈（与 23 题重复）",
    en="""<b>R23.</b> What are the five layers in the Internet protocol stack? What are the principal responsibilities of each of these layers?""",
    trans="""Internet 协议栈的五层是什么？各层的主要职责是什么？""",
    ans="""应用层、传输层、网络层、数据链路层、物理层。""",
    ana="""<p><b>【考点】</b>与第 23 题完全相同，可对照记忆。</p>
<p><b>【要点】</b>应用层支撑网络应用；传输层提供进程到进程的传输；网络层负责路由与转发；数据链路层负责相邻节点间的帧传输与差错检测；物理层负责比特流的透明传输。</p>
<p><b>【记忆】</b>自顶向下五层；考试若问"各自处理什么 PDU"：应用层—报文，传输层—报文段/用户数据报，网络层—数据报，链路层—帧，物理层—比特。</p>""",
)

add(
    num=30,
    topic="路由器/交换机/主机处理的层次（教材 R25）",
    en="""<b>R25.</b> Which layers in the Internet protocol stack does a router process? Which layers does a link-layer switch process? Which layers does a host process?""",
    trans="""路由器处理协议栈的哪几层？链路层交换机处理哪几层？主机处理哪几层？""",
    ans="""路由器：网络层、数据链路层、物理层（现代路由器可能因防火墙/NAT 处理传输层）；链路层交换机：数据链路层、物理层；主机：全部五层。""",
    ana="""<p><b>【考点】</b>各设备的协议栈实现深度。</p>
<p><b>【路由器】</b>核心工作是路由与转发，需要处理到网络层（IP 首部、路由表）；同时要实现下层链路与物理接口，故处理第 1～3 层。现代家用路由器还做 NAT/防火墙，会查看传输层端口，但这属于附加功能。</p>
<p><b>【链路层交换机】</b>根据 MAC 地址转发帧，不处理 IP，故只到数据链路层（第 1～2 层）。</p>
<p><b>【主机】</b>运行应用程序，需完整实现五层。</p>
<p><b>【易错】</b>不要因为交换机有 IP 管理地址就认为它处理网络层；转发用户数据时仍只到链路层。</p>""",
)

add(
    num=31,
    topic="二进制指数退避（与 14 题重复）",
    en="""<b>R6.</b> In CSMA/CD, after the fifth collision, what is the probability that a node chooses K = 4? The result K = 4 corresponds to a delay of how many seconds on a 10 Mbps Ethernet?""",
    trans="""CSMA/CD 中第 5 次冲突后节点选择 K = 4 的概率是多少？10 Mbps 以太网上 K = 4 对应多长退避时间？""",
    ans="""1/32；204.8 μs。""",
    ana="""<p><b>【考点】</b>与第 14 题重复。</p>
<p><b>【步骤】</b>第 5 次冲突后 K ∈ {0,…,31}，P = 1/32；争用期 51.2 μs，退避 4×51.2 = 204.8 μs。</p>
<p><b>【易错】</b>第 n 次冲突后的取值个数是 2<sup>n</sup>；n ≥ 10 后固定为 1024 个。</p>""",
)

add(
    num=32,
    topic="无线网络：基础设施模式 vs 自组织模式",
    en="""What does it mean for a wireless network to be operating in "infrastructure mode"? If the network is not in infrastructure mode, what mode of operation is it in, and what is the difference between that mode of operation and infrastructure mode?""",
    trans="""无线网络工作在"基础设施模式"是什么意思？若不在基础设施模式，它处于什么模式？该模式与基础设施模式有何区别？""",
    ans="""基础设施模式：所有无线主机通过基站（接入点 AP）接入更大网络；非基础设施模式称为自组织（ad hoc）模式，主机之间直接通信，需自行提供路由、地址分配、名称解析等服务。""",
    ana="""<p><b>【考点】</b>802.11 的两种组网模式。</p>
<p><b>【基础设施模式】</b>网络以接入点（AP）为中心，无线主机先关联到 AP，所有通信都经 AP 中转；AP 通常还连接有线网络，提供 DHCP、DNS、路由等基础设施服务。</p>
<p><b>【自组织模式】</b>没有 AP，无线主机对等直接通信；路由、地址分配、类似 DNS 的名称解析等都要由主机自身完成，常用于应急通信、传感器网络或设备直连。</p>
<p><b>【区别】</b>是否有中心基站；是否依赖固定基础设施；通信是否必须经过 AP 中转。</p>
<p><b>【易错】</b>自组织模式不是"没有网络"，而是"没有固定基础设施"；主机仍可互相通信。</p>""",
)

add(
    num=33,
    topic="802.11 的确认帧",
    en="""Why are acknowledgments used in 802.11 but not in wired Ethernet?""",
    trans="""为什么 802.11 使用确认帧，而有线以太网不使用？""",
    ans="""无线信道无法像有线以太网那样可靠地检测冲突，且误码率高，需用 ACK 确认帧是否成功送达；有线以太网可通过 CSMA/CD 检测冲突并中止发送，误码率低，故链路层不需要 ACK。""",
    ana="""<p><b>【考点】</b>无线链路与有线链路的差异对链路层可靠性的影响。</p>
<p><b>【无线侧】</b>① 无线站难以在发送的同时检测冲突（隐藏终端、信号衰减、半双工），冲突造成的损坏往往在接收端才发现；② 无线信道误码率明显高于有线；③ 因此 802.11 在链路层用 ACK：接收方正确收到帧后回复 ACK，发送方收不到 ACK 就重传。</p>
<p><b>【有线侧】</b>CSMA/CD 能在发送过程中检测冲突并立即中止，冲突帧很短；有线介质误码率低，剩余差错交给上层（TCP）处理即可，链路层不必逐帧确认。</p>
<p><b>【易错】</b>不要答成"无线没有冲突检测所以没有冲突"；802.11 用 CSMA/CA 避免冲突，但仍可能发生冲突，ACK 是失败后的补救。</p>""",
)

add(
    num=34,
    topic="CSMA 为何仍会冲突",
    en="""Why does collision occur in CSMA, if all nodes perform carrier sensing before transmission?""",
    trans="""既然所有节点在发送前都进行载波监听，为什么 CSMA 仍会发生冲突？""",
    ans="""因为信号传播存在时延：节点监听到信道空闲时，另一个节点的信号可能仍在途中，两个节点会同时开始发送，从而冲突。""",
    ana="""<p><b>【考点】</b>传播时延导致载波监听"看到的"信道状态滞后。</p>
<p><b>【解释】</b>设 A、B 相距较远。B 开始发送时，信号需要 τ 时间才能到达 A；若 A 在信号到达前监听信道，会认为信道空闲并开始发送，于是 A、B 同时发送，在链路中发生冲突。传播时延越大，这种"监听滞后"越明显。</p>
<p><b>【结论】</b>CSMA 只能降低冲突概率，不能消除冲突；CSMA/CD 进一步在发送过程中检测冲突并退避。</p>
<p><b>【易错】</b>不要把"载波监听"理解为"实时掌握全网状态"；监听到的只是本地介质上已到达的信号。</p>""",
)

add(
    num=35,
    topic="距离向量算法（节点 z 的距离表）",
    en="""Consider the network shown below, and assume that each node initially knows the costs to each of its neighbors. Consider the distance-vector algorithm and show the distance table entries at node z.""",
    trans="""考虑下图网络，假设每个节点最初只知道到各邻居的代价。用距离向量算法给出节点 z 的距离表。""",
    ans="""D<sub>z</sub>(u) = 6，D<sub>z</sub>(v) = 5，D<sub>z</sub>(x) = 2，D<sub>z</sub>(y) = 5，D<sub>z</sub>(z) = 0。""",
    ana="""<p><b>【考点】</b>距离向量：D<sub>z</sub>(d) = min<sub>v∈邻居</sub> {c(z,v) + D<sub>v</sub>(d)}。</p>
<p><b>【邻居向量】</b>v 的初始向量：(u 1, v 0, x 3, y 3, z 5)；x 的初始向量：(u 4, v 3, x 0, y 3, z 2)。z 到 v、x 的链路代价分别为 6、2。</p>
<p><b>【计算】</b>经 v：u=6+1=7，v=6+0=6，x=6+3=9，y=6+3=9，z=6+5=11；经 x：u=2+4=6，v=2+3=5，x=2+0=2，y=2+3=5，z=2+2=4。取较小值。</p>
<table class="tbl"><tr><th>z 的距离表</th><th>u</th><th>v</th><th>x</th><th>y</th><th>z</th></tr>
<tr><td>经 v（c=6）</td><td>7</td><td>6</td><td>9</td><td>9</td><td>11</td></tr>
<tr><td>经 x（c=2）</td><td>6</td><td>5</td><td>2</td><td>5</td><td>4</td></tr>
<tr><td><b>D<sub>z</sub></b></td><td><b>6</b></td><td><b>5</b></td><td><b>2</b></td><td><b>5</b></td><td><b>0</b></td></tr></table>
<p><b>【易错】</b>不能直接把邻居向量抄成 z 的行，必须加上 c(z,v) 或 c(z,x)；z 到 u 的最短路径是 z–x–v–u = 2+3+1 = 6。</p>""",
    fig="p29_x534.jpeg",
)

add(
    num=36,
    topic="距离向量：无穷计数与毒性逆转",
    en="""Consider a three-node topology shown below. If the DV routing algorithm is used in the network,<br><!--FIG-->
(1) what problem will happen when c(Y,X) changes from 4 to 40?<br>
(2) In order to solve this problem, after the self-update, what distance vector table does router Y tell its neighbors?""",
    trans="""考虑下图三节点拓扑。若使用距离向量路由算法：<br>
（1）当链路代价 c(Y,X) 从 4 变为 40 时会发生什么问题？<br>
（2）为解决该问题，Y 在自我更新后向邻居通告的距离向量表是什么？""",
    ans="""（1）无穷计数（count-to-infinity）问题。（2）Y 告诉 Z：x = ∞，y = 0，z = 2；Y 告诉 X：x = 22，y = 0，z = 2。""",
    ana="""<p><b>【考点】</b>距离向量算法的"坏消息传得慢"与毒性逆转（poisoned reverse）。</p>
<p><b>【（1）】</b>初始时 Z 到 X 的最短路径是 Z–Y–X（2+4=6），即 Z 经 Y 到 X。当 c(Y,X) 由 4 变 40，Y 若仍用 Z 通告的旧距离 6，会算出"经 Z 到 X = 2+6 = 8"，而 Z 的 6 又是经 Y 得到的，形成环路。于是 Y、Z 互相把距离越抬越高（8、10、12……），直到超过 Z 的直连代价 20 才停止，这就是无穷计数。</p>
<p><b>【（2）】</b>采用毒性逆转：Y 若经 Z 到达 X，就向 Z 通告 D<sub>Y</sub>(X) = ∞，Z 不会再经 Y 走 X，从而直接使用直连 20。Y 的更新结果：到 X 经 Z 为 2+20 = 22，到 Z 为 2，到自身为 0。故 Y→Z 的通告为 (x ∞, y 0, z 2)；Y→X 的通告为 (x 22, y 0, z 2)。</p>
<p><b>【易错】</b>毒性逆转只"毒化"去往某目的地的方向，不是把所有距离都置 ∞；Y 告诉 X 的 x 值是 22，不是 ∞。</p>""",
    fig="p30_x538.jpeg",
    figw=52,
)

add(
    num=37,
    topic="以太网帧与 IP 首部分析",
    en="""Figure 1 shows the network topology, and Figure 2 shows the hex-content of the first 80 bytes of an Ethernet frame of the host for a Web request.<br>
(1) What is the IP address of the Web server? What is the MAC address of the default gateway of this host?<br>
(2) When the IP packet encapsulated in this frame is forwarded through router R, which fields in the IP packet need to be modified?""",
    trans="""图 1 为网络拓扑，图 2 为主机发出的一次 Web 请求以太网帧前 80 字节的十六进制内容。<br>
（1）Web 服务器的 IP 地址是多少？该主机默认网关的 MAC 地址是多少？<br>
（2）该帧封装的 IP 分组经路由器 R 转发时，IP 首部中哪些字段需要修改？""",
    ans="""（1）服务器 IP：64.170.98.32；默认网关 MAC：00-21-27-21-51-ee。<br>（2）TTL、首部校验和；若分组长度大于 MTU，还要修改总长度、标志和片偏移字段。""",
    ana="""<p><b>【考点】</b>以太网帧格式、IP 首部格式、ARP 与网关的关系。</p>
<p><b>【（1）】</b>以太网帧前 6 字节为目的 MAC：00 21 27 21 51 ee；接着 6 字节为源 MAC：00 15 c5 c1 5a 28；类型 0800 表示 IPv4。目的 MAC 不是服务器的 MAC，而是默认网关（路由器 R 的内网接口）的 MAC，因为目的网络不在本地。IP 首部从第 15 字节开始，目的 IP 位于 IP 首部偏移 16～19 字节，即帧内第 30～33 字节：40 aa 62 20 = 64.170.98.32。</p>
<p><b>【（2）】</b>路由器转发时逐跳改写：① TTL 减 1；② 首部校验和重新计算；③ 若出口 MTU 小于分组长度，需要分片，修改总长度、MF 标志和片偏移。源/目的 IP 一般不变（除非 NAT）。</p>
<p><b>【易错】</b>把源 MAC 当成网关 MAC；忘记 TTL 减 1 后校验和必须重算；分片时"总长度、标志、片偏移"三个字段要一起改。</p>""",
    fig="p31_x544.jpeg",
    figw=92,
)

add(
    num=38,
    topic="子网划分",
    en="""One University owns the block of IP addresses of the form 103.46.112.0/20. Suppose it wants to create four subnets from this block, with each block having the same number of IP addresses. Please complete the following list.<br>
The block of IPv4 address: 103.46.112.0/20<br>
The prefixes (of form a.b.c.d/x) for the 1st subnet: ______<br>
The prefixes (of form a.b.c.d/x) for the 3rd subnet: ______<br>
The directed broadcast address of the 2nd subnet: ______<br>
Loopback test address (local host IP address): ______""",
    trans="""某大学拥有地址块 103.46.112.0/20，欲将其等分为 4 个子网，请完成下表：<br>
地址块：103.46.112.0/20<br>
第 1 个子网前缀：______<br>
第 3 个子网前缀：______<br>
第 2 个子网的定向广播地址：______<br>
回环测试地址（本地主机 IP）：______""",
    ans="""第 1 个子网：103.46.112.0/22；第 3 个子网：103.46.120.0/22；第 2 个子网广播地址：103.46.119.255；回环地址：127.0.0.1。""",
    ana="""<p><b>【考点】</b>CIDR 子网划分：/20 有 2<sup>12</sup> = 4096 个地址，等分为 4 个子网，每个 1024 个地址，前缀长度 22。</p>
<p><b>【步骤】</b>① 4 个子网的第三字节起点分别为 112、116、120、124，即 103.46.112.0/22、103.46.116.0/22、103.46.120.0/22、103.46.124.0/22；② 第 2 个子网 103.46.116.0/22 的地址范围是 103.46.116.0～103.46.119.255，定向广播地址为 103.46.119.255；③ 回环地址固定为 127.0.0.1。</p>
<p><b>【易错】</b>第 2 个子网的广播地址不是 103.46.116.255（那是第 1 个子网的广播地址），而是 103.46.119.255；/22 的块大小是 4 个第三字节值，不是 2 个。</p>""",
)

add(
    num=39,
    topic="IP 分片",
    en="""Consider sending a 1600-byte IP datagram into a link that has an MTU of 500 bytes. Assuming a 20-byte IP header and the original datagram is stamped with the identification number 345. Please complete the fragmentation for the large datagram. Give the specific values of the fields related to fragmentation.""",
    trans="""将一个 1600 字节的 IP 数据报发往 MTU = 500 字节的链路。设 IP 首部 20 字节，原数据报标识为 345。请完成分片，并给出与分片有关字段的具体值。""",
    ans="""4 个分片（长度, ID, MF, 片偏移）：(500, 345, 1, 0)、(500, 345, 1, 60)、(500, 345, 1, 120)、(160, 345, 0, 180)。""",
    ana="""<p><b>【考点】</b>IP 分片：除最后一片外，每片数据部分必须是 8 字节的整数倍；片偏移以 8 字节为单位。</p>
<p><b>【步骤】</b>① 数据部分 = 1600 − 20 = 1580 字节；② MTU 500，每片最多携带 500 − 20 = 480 字节，且 480 是 8 的倍数；③ 1580 = 480×3 + 140，故前 3 片各 480 字节数据（总长 500），最后一片 140 字节数据（总长 160）；④ 片偏移分别为 0、480/8=60、960/8=120、1440/8=180；⑤ 前三片 MF=1，最后一片 MF=0；所有片 ID 均为 345。</p>
<p><b>【易错】</b>片偏移的单位是 8 字节，不是字节；最后一片长度 160 不是 500；MF 标志只有最后一片为 0。</p>""",
)

add(
    num=40,
    topic="路由器与路由协议填空",
    en="""1. What is the principal responsibility of a router?<br>
2. MTU means ______, it relates to the ______ field in the header of an IP datagram.<br>
3. There are two levels for the routing protocols in the Internet: intra-autonomous system routing protocol and inter-autonomous system routing protocol. ______, ______ routing protocols are widely used for intra-AS routing. And all ASs run a same inter-AS routing protocol: ______.""",
    trans="""1. 路由器的主要职责是什么？<br>
2. MTU 的意思是______，它与 IP 数据报首部中的______字段有关。<br>
3. Internet 的路由协议分两级：自治系统内部路由协议和自治系统之间路由协议。______、______ 是广泛使用的 AS 内部路由协议；所有 AS 运行同一种 AS 间路由协议：______。""",
    ans="""1. 路由与转发。2. 最大传输单元；分片（标志/片偏移）。3. OSPF、RIP；BGP。""",
    ana="""<p><b>【考点】</b>路由器功能、MTU 与分片、路由协议分类。</p>
<p><b>【1】</b>路由器的主要职责是运行路由协议计算路由表（路由），并按转发表把分组从入端口转发到出端口（转发）。</p>
<p><b>【2】</b>MTU = Maximum Transmission Unit，最大传输单元，即链路层帧能承载的最大 IP 数据报长度；超过 MTU 时 IP 层需要分片，涉及标志字段（MF/DF）和片偏移字段。</p>
<p><b>【3】</b>AS 内部常用 OSPF（链路状态）和 RIP（距离向量）；AS 之间统一使用 BGP（路径向量）。</p>
<p><b>【易错】</b>RIP 与 OSPF 都是内部网关协议（IGP），BGP 是外部网关协议（EGP）；不要把 BGP 填到内部协议的空里。</p>""",
)

add(
    num=41,
    topic="IPv6 转发加速",
    en="""What aspects of the IPv6 protocol have been improved to speed up the IP forwarding speed within the network? The analysis can be combined with the IPv6 and IPv4 datagram formats.""",
    trans="""IPv6 在哪些方面做了改进以加快网络中的 IP 转发速度？可结合 IPv6 与 IPv4 数据报格式分析。""",
    ans="""① 简化首部格式，固定 40 字节首部长度；② 移除首部校验和；③ 不允许中间路由器分片与重组；④ 选项移到扩展首部，路由器通常无需处理。""",
    ana="""<p><b>【考点】</b>IPv6 首部设计对转发性能的优化。</p>
<p><b>【要点】</b>① IPv4 首部长度可变（20～60 字节），路由器需按 IHL 解析；IPv6 首部固定 40 字节，字段位置固定，便于硬件快速解析。② IPv4 每跳都要校验首部并重算校验和；IPv6 取消首部校验和，减少每跳计算。③ IPv4 允许中间路由器分片；IPv6 只允许源端分片，中间路由器不再分片/重组。④ IPv4 选项字段使首部长度不定；IPv6 把选项放到扩展首部，路由器一般直接跳过，不逐个处理。⑤ 地址长度增至 128 位，但通过简化首部和层次化地址分配，仍能提高查表与转发效率。</p>
<p><b>【易错】</b>IPv6 并没有"取消分片"，而是把分片限制在源端；也没有"取消校验"，传输层校验仍存在（UDP 校验在 IPv6 中反而变为强制）。</p>""",
)

add(
    num=42,
    topic="Traceroute 与 ICMP",
    en="""What two types of ICMP messages are received at the sending host executing the Traceroute program?""",
    trans="""执行 Traceroute 程序时，发送主机会收到哪两类 ICMP 报文？""",
    ans="""Type 11 Code 0（TTL 超时）和 Type 3 Code 3（目的端口不可达）。""",
    ana="""<p><b>【考点】</b>Traceroute 利用 ICMP 差错报文逐跳探测路径。</p>
<p><b>【原理】</b>源主机依次发送 TTL = 1, 2, 3, … 的 UDP 报文。TTL 减到 0 的路由器丢弃报文并回送 ICMP 超时报文（Type 11, Code 0），源主机由此得到该跳的地址和往返时间。当报文到达目的主机时，目的主机因 UDP 端口不可达回送 ICMP 端口不可达报文（Type 3, Code 3），探测结束。</p>
<p><b>【易错】</b>Type 11 Code 0 是"TTL 超时"，不是"目的不可达"；Type 3 Code 3 是"端口不可达"，不是"主机不可达"（Code 1）。</p>""",
)

add(
    num=43,
    topic="NAT 的作用与工作过程",
    en="""When does the NAT (Network Address Translation) protocol need? How does it work?""",
    trans="""什么时候需要 NAT（网络地址转换）？它如何工作？""",
    ans="""当内网主机使用私有地址访问外网（或外网访问内网服务）时，需要在私有地址与公网地址之间转换。NAT 路由器维护转换表，把内网 IP + 端口映射为公网 IP + 端口，用端口号区分不同内网主机。""",
    ana="""<p><b>【考点】</b>NAT 的动机与端口复用机制。</p>
<p><b>【何时需要】</b>IPv4 地址不足，内部网络普遍使用 10/8、172.16/12、192.168/16 等私有地址；这些地址不能在公网路由，内网主机访问 Internet 时必须由 NAT 路由器把源地址转换为公网地址。</p>
<p><b>【工作过程】</b>① 内网主机发出分组（源 IP 私有、源端口 p）；② NAT 路由器把源 IP 改为公网 IP，源端口改为一个新的公网端口 P，并在 NAT 转换表中记录 (私有 IP, p) ↔ (公网 IP, P)；③ 外网回送分组的目的地址为公网 IP、目的端口 P；④ NAT 路由器查表还原为私有 IP、端口 p，转发给内网主机。</p>
<p><b>【易错】</b>NAT 不是"给每台内网主机分配一个公网 IP"，而是多个内网主机复用同一个公网 IP，靠端口号区分；转换表是 NAT 工作的核心。</p>""",
)

add(
    num=44,
    topic="ARP、交换机与路由器（图 6.33）",
    en="""Consider Figure 6.33. Now we replace the router between subnets 1 and 2 with a switch S1, and label the router between subnets 2 and 3 as R1.<br>
a. Consider sending an IP datagram from Host E to Host F. Will Host E ask router R1 to help forward the datagram? Why? In the Ethernet frame containing the IP datagram, what are the source and destination IP and MAC addresses?<br>
b. Suppose E would like to send an IP datagram to B, and assume that E's ARP cache does not contain B's MAC address. Will E perform an ARP query to find B's MAC address? Why? In the Ethernet frame (containing the IP datagram destined to B) that is delivered to router R1, what are the source and destination IP and MAC addresses?<br>
c. Suppose Host A would like to send an IP datagram to Host B, and neither A's ARP cache contains B's MAC address nor does B's ARP cache contain A's MAC address. Further suppose that the switch S1's forwarding table contains entries for Host B and router R1 only. Thus, A will broadcast an ARP request message. What actions will switch S1 perform once it receives the ARP request message? Will router R1 also receive this ARP request message? If so, will R1 forward the message to Subnet 3? Once Host B receives this ARP request message, it will send back to Host A an ARP response message. But will it send an ARP query message to ask for A's MAC address? Why? What will switch S1 do once it receives an ARP response message from Host B?""",
    trans="""考虑图 6.33。现将子网 1 与子网 2 之间的路由器换成交换机 S1，并把子网 2 与子网 3 之间的路由器记为 R1。<br>
a. 主机 E 向主机 F 发送 IP 数据报，E 会请路由器 R1 帮忙转发吗？为什么？封装该数据报的以太网帧的源/目的 IP 与 MAC 地址分别是什么？<br>
b. E 向 B 发送 IP 数据报，且 E 的 ARP 缓存中没有 B 的 MAC 地址。E 会发 ARP 查询 B 的 MAC 吗？为什么？到达路由器 R1 的以太网帧的源/目的 IP 与 MAC 地址是什么？<br>
c. 主机 A 向主机 B 发送数据报，A、B 的 ARP 缓存都没有对方。S1 的转发表只有 B 和 R1 的表项。A 广播 ARP 请求后：S1 如何处理？R1 会收到吗？会转发到子网 3 吗？B 收到请求后回送 ARP 响应，它会再发 ARP 查询 A 的 MAC 吗？为什么？S1 收到 B 的响应后做什么？""",
    ans="""a. 不会。E、F 在同一子网，E 直接以 F 的 MAC 为目的地址发送。源 IP = E，目的 IP = F；源 MAC = E，目的 MAC = F。<br>
b. 不会。B 不在 E 的子网，E 应查询默认网关 R1 的 MAC。到达 R1 的帧：源 IP = E，目的 IP = B；源 MAC = E，目的 MAC = R1 的接口 MAC。<br>
c. S1 向除入端口外的所有端口泛洪 ARP 请求；R1 会收到，但不向子网 3 转发（路由器不转发广播）；B 不回发 ARP 查询，因为请求中已含 A 的 MAC；S1 收到响应后转发给 A 所在端口，并学习 B 的 MAC 与端口映射。""",
    ana="""<p><b>【考点】</b>同一子网 vs 跨子网的寻址：IP 地址始终端到端不变，MAC 地址逐跳改变；ARP 的作用范围是广播域。</p>
<p><b>【a】</b>E 用子网掩码判断 F 与自己同属子网 3，于是直接在链路层把帧发给 F，不经过 R1。帧内源/目的 IP 为 E/F，源/目的 MAC 为 E/F。</p>
<p><b>【b】</b>B 在子网 1，与 E 不同子网，E 不能直接 ARP B（ARP 广播不能跨路由器）。E 查默认网关得到 R1 的 IP，ARP 查询 R1 的 MAC，然后把目的 IP 为 B 的帧发给 R1。到达 R1 的帧：源 IP E、目的 IP B；源 MAC E、目的 MAC R1 的入接口 MAC。</p>
<p><b>【c】</b>ARP 请求是广播帧（目的 MAC FF-FF-FF-FF-FF-FF），S1 查表找不到广播地址，向除入端口外的所有端口泛洪。R1 收到后不会转发到子网 3——路由器隔离广播域。B 收到请求后，从请求帧的源 MAC 字段已获得 A 的 MAC，因此直接单播响应，无需再发 ARP 查询。S1 收到响应后按目的 MAC 转发到 A 的端口，同时把 B 的 MAC 与入端口写入转发表（自学习）。</p>
<p><b>【易错】</b>a 中 IP 与 MAC 都不要写成网关；b 中 E 不会 ARP B；c 中路由器不转发广播，交换机对未知单播/广播是泛洪。</p>""",
    fig="p34_x555.jpeg",
)
