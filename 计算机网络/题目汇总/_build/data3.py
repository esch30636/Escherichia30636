# -*- coding: utf-8 -*-
ITEMS = []


def add(**kw):
    ITEMS.append(kw)


add(
    num=45,
    topic="TCP 序号与确认号",
    en="""Host A and B are communicating over a TCP connection, and Host B has already received from A all bytes up through byte 126. Suppose Host A then sends two segments to Host B back-to-back. The first and second segments contain 80 and 40 bytes of data, respectively. In the first segment, the sequence number is 127, the source port number is 302, and the destination port number is 80. Host B sends an acknowledgment whenever it receives a segment from Host A.<br>
a. In the second segment sent from Host A to B, what are the sequence number, source port number, and destination port number?<br>
b. If the first segment arrives before the second segment, in the acknowledgment of the first arriving segment, what is the acknowledgment number, the source port number, and the destination port number?<br>
c. If the second segment arrives before the first segment, in the acknowledgment of the first arriving segment, what is the acknowledgment number?""",
    trans="""主机 A、B 通过 TCP 通信，B 已收到 A 发来的直到第 126 字节的全部数据。A 随后连续发送两个报文段，第一个含 80 字节数据，第二个含 40 字节数据；第一个报文段的序号为 127，源端口 302，目的端口 80。B 每收到一个报文段就发送确认。<br>
a. A 发给 B 的第二个报文段的序号、源端口、目的端口是什么？<br>
b. 若第一个报文段先到达，则对先到报文段的确认中，确认号、源端口、目的端口是什么？<br>
c. 若第二个报文段先到达，则对先到报文段的确认号是什么？""",
    ans="""a）seq = 207，源端口 302，目的端口 80。<br>b）ACK = 207，源端口 80，目的端口 302。<br>c）ACK = 127。""",
    ana="""<p><b>【考点】</b>TCP 序号按字节编号；确认号 = 期望收到的下一个字节序号；确认报文的方向与端口对调。</p>
<p><b>【a】</b>第一个报文段占 127～206 共 80 字节，故第二个报文段序号 = 127 + 80 = 207；端口不变：源 302、目的 80。</p>
<p><b>【b】</b>B 正确收到 127～206，期望下一个字节 207，故确认号 = 207；确认由 B 发往 A，源端口为 B 的 80，目的端口为 A 的 302。</p>
<p><b>【c】</b>第二个报文段先到，但 B 期望的是 127，收到的是 207～246，属于失序报文段，B 只能重复确认 127（表示仍在等待 127 及之后的数据），不会确认 207。</p>
<p><b>【易错】</b>a 中第二个序号是 207，不是 128；b 中端口要互换；c 中 TCP 不会"先确认后到的段"，只会给出期望序号 127。</p>""",
)

add(
    num=46,
    topic="TCP 流量控制",
    en="""Host A and B are directly connected with a 100 Mbps link. There is one TCP connection between the two hosts, and Host A is sending to Host B an enormous file over this connection. Host A can send its application data into its TCP socket at a rate as high as 120 Mbps but Host B can read out of its TCP receive buffer at a maximum rate of 50 Mbps. Describe the effect of TCP flow control.""",
    trans="""主机 A、B 通过 100 Mbps 链路直连，二者之间有一条 TCP 连接，A 正在向 B 发送一个很大的文件。A 向其 TCP 套接字写入应用数据的速率最高可达 120 Mbps，但 B 从 TCP 接收缓冲区读出数据的速率最高只有 50 Mbps。描述 TCP 流量控制的作用。""",
    ans="""A 的实际发送速率被链路限制在 100 Mbps；B 的接收缓冲区以约 50 Mbps 的速率被填满。缓冲区满后 B 通告 RcvWindow = 0，A 停止发送；A 长期平均发送速率约为 50 Mbps，与 B 的读取速率匹配。""",
    ana="""<p><b>【考点】</b>TCP 流量控制：接收方通过接收窗口（RcvWindow）限制发送方，防止缓冲区溢出。</p>
<p><b>【步骤】</b>① 链路容量 100 Mbps，A 即使应用层能写 120 Mbps，实际最多也只能以 100 Mbps 发送；② B 以 50 Mbps 从缓冲区取数据，缓冲区填充速率约为 100 − 50 = 50 Mbps；③ 缓冲区满后，B 在 ACK 中把 RcvWindow 置 0，A 停止发送；④ B 应用读走数据后窗口恢复，A 继续发送，如此反复；⑤ 长期平均来看，A 的发送速率不会超过 B 的读取速率 50 Mbps。</p>
<p><b>【说明】</b>原文档答案写作"填充速率约 40 Mbps、长期速率不超过 60 Mbps"，与题设数字不一致，应为 50 Mbps。按 100−50 = 50 计算即可。</p>
<p><b>【易错】</b>流量控制（rwnd，接收方能力）与拥塞控制（cwnd，网络能力）是两套机制，本题只涉及流量控制；A 的实际速率取 min(应用写入速率, 链路速率, 接收窗口约束)。</p>""",
)

add(
    num=47,
    topic="TCP Reno 拥塞控制（图 3.58）",
    en="""Consider Figure 3.58. Assuming TCP Reno is the protocol experiencing the behavior shown above, answer the following questions. In all cases, you should provide a short discussion justifying your answer.<br><!--FIG-->
a. Identify the intervals of time when TCP slow start is operating.<br>
b. Identify the intervals of time when TCP congestion avoidance is operating.<br>
c. After the 16th transmission round, is segment loss detected by a triple duplicate ACK or by a timeout?<br>
d. After the 22nd transmission round, is segment loss detected by a triple duplicate ACK or by a timeout?<br>
e. What is the initial value of ssthresh at the first transmission round?""",
    trans="""考虑图 3.58 的 TCP Reno 拥塞窗口变化，回答并简要说明理由：<br>
a. 哪些时间段处于慢启动？<br>b. 哪些时间段处于拥塞避免？<br>c. 第 16 轮之后的分组丢失是由三次重复 ACK 还是超时检测到的？<br>d. 第 22 轮之后呢？<br>e. 第 1 轮时 ssthresh 的初始值是多少？""",
    ans="""a）0～6；b）6～16；c）三次重复 ACK（快速重传）；d）超时；e）ssthresh = 32。""",
    ana="""<p><b>【考点】</b>Reno 的慢启动（指数增长）、拥塞避免（线性增长）、快速恢复（窗口减半）与超时（窗口置 1）。</p>
<p><b>【a、b】</b>0～6 轮 cwnd 从 1 开始按 1、2、4、8、16、32 指数增长，是慢启动；到 32 后转为每轮 +1 的线性增长，6～16 轮为拥塞避免。</p>
<p><b>【c】</b>第 16 轮 cwnd 约 42，随后降到约 21（减半），这是三次重复 ACK 触发快速重传/快速恢复的特征；若是超时，cwnd 会直接降为 1。</p>
<p><b>【d】</b>第 22 轮 cwnd 从约 30 直接降到 1，随后重新慢启动，说明是超时。</p>
<p><b>【e】</b>慢启动在 cwnd = 32 时转为线性增长，故初始 ssthresh = 32。</p>
<p><b>【易错】</b>快速恢复是"减半"，超时是"置 1"；第 16 轮后 cwnd 没有回到 1，所以不是超时。</p>""",
    fig="p37_x566.jpeg",
    figw=60,
)

add(
    num=48,
    topic="OSI 端到端服务",
    en="""In the OSI model, the first bottom-up level to provide end-to-end services is ( )<br>
A. data link layer　B. transport layer　C. session layer　D. application layer""",
    trans="""OSI 模型中，自底向上第一个提供端到端服务的层次是（ ）。<br>A. 数据链路层　B. 传输层　C. 会话层　D. 应用层""",
    ans="""B（传输层）。""",
    ana="""<p><b>【考点】</b>各层服务的范围：链路层是相邻节点（点到点），传输层是端到端（进程到进程）。</p>
<p><b>【说明】</b>物理层、数据链路层只负责相邻节点之间的一跳传输；网络层负责主机到主机的路由与转发，但不保证进程间的连接；传输层通过端口实现进程到进程的通信，是自底向上第一个真正的端到端层。</p>
<p><b>【易错】</b>网络层常被误认为"端到端"，它提供的是主机到主机的数据报服务；"端到端"在 OSI 语境中通常指进程到进程。</p>""",
)

add(
    num=49,
    topic="网络体系结构的描述范围",
    en="""Among the following options, which is not described in the network architecture is ( )<br>
A. layers in the network<br>B. protocols used by each layer<br>C. internal implementation details of the protocols<br>D. functions that must be completed by each layer""",
    trans="""下列选项中，不属于网络体系结构描述内容的是（ ）。<br>A. 网络中的层次　B. 每层使用的协议　C. 协议的内部实现细节　D. 每层必须完成的功能""",
    ans="""C。""",
    ana="""<p><b>【考点】</b>网络体系结构是"分层 + 各层功能 + 协议"的抽象，不规定具体实现。</p>
<p><b>【说明】</b>网络体系结构描述层次划分、每层的功能以及层间使用的协议；至于协议用什么算法、用什么数据结构、代码怎么写，属于实现细节，不属于体系结构。这样才能实现"同一体系结构，多种实现"。</p>
<p><b>【易错】</b>协议本身是体系结构的一部分，但协议的内部实现不是；不要把"协议"与"协议的实现"混为一谈。</p>""",
)

add(
    num=50,
    topic="TCP/IP 模型中为应用层提供服务的层次",
    en="""In the TCP/IP reference model, what directly provides services for the application layer is ( )<br>
A. Presentation layer　B. Transmission layer　C. Network layer　D. Network interface layer""",
    trans="""TCP/IP 参考模型中，直接为应用层提供服务的是（ ）。<br>A. 表示层　B. 传输层　C. 网络层　D. 网络接口层""",
    ans="""B（传输层）。""",
    ana="""<p><b>【考点】</b>TCP/IP 四层模型中相邻层的服务关系。</p>
<p><b>【说明】</b>TCP/IP 模型没有独立的表示层和会话层，应用层直接调用传输层（TCP/UDP）提供的服务；传输层再把数据交给网络层。表示层是 OSI 七层模型中的概念。</p>
<p><b>【易错】</b>题目问"直接提供服务"，答案是传输层；网络层是为传输层服务，不是直接为应用层服务。</p>""",
)

add(
    num=51,
    topic="协议封装效率",
    en="""Assuming that the application layer in the ISO/OSI reference model wants to send 400 B data (without splitting), except the physical layer and application layer, all other layers introduce 20 B additional overhead when packaging PDU. The transmission efficiency of the application layer is about ( )<br>
A. 80%　B. 83%　C. 87%　D. 91%""",
    trans="""ISO/OSI 参考模型中，应用层要发送 400 B 数据（不拆分），除物理层和应用层外，其余每层封装 PDU 时都增加 20 B 开销。应用层的传输效率约为（ ）。<br>A. 80%　B. 83%　C. 87%　D. 91%""",
    ans="""A（80%）。""",
    ana="""<p><b>【考点】</b>OSI 七层封装：应用层之下还有表示层、会话层、传输层、网络层、数据链路层共 5 层，每层加 20 B。</p>
<p><b>【步骤】</b>① 总开销 = 5×20 = 100 B；② 总长度 = 400 + 100 = 500 B；③ 效率 = 400/500 = 80%。</p>
<p><b>【易错】</b>只数传输层、网络层、数据链路层三层会得到 400/460 ≈ 87%（选项 C 就是这一陷阱）；OSI 中表示层和会话层也会封装。</p>""",
)

add(
    num=52,
    topic="物理层接口特性",
    en="""In the physical layer interface characteristics, the time sequence used to describe the completion of each function is ( )<br>
A. Mechanical Characteristics<br>B. Electrical Characteristics<br>C. Functional Characteristics<br>D. Procedural Characteristics""",
    trans="""物理层接口特性中，用于描述完成各功能的时间顺序的是（ ）。<br>A. 机械特性　B. 电气特性　C. 功能特性　D. 规程特性""",
    ans="""D（规程特性）。""",
    ana="""<p><b>【考点】</b>物理层四大接口特性。</p>
<p><b>【说明】</b>机械特性规定接口形状、引脚数量与排列；电气特性规定电压、电平、阻抗等；功能特性规定各引脚的功能；规程特性（过程特性）规定各功能事件发生的时序和步骤，即"什么时候做什么"。</p>
<p><b>【易错】</b>"时间顺序"对应规程/过程特性，不是功能特性；功能特性回答"引脚是干什么的"，不回答"先后顺序"。</p>""",
)

add(
    num=53,
    topic="物理层接口规范的范围",
    en="""Among the following options, that do not belong to the definition scope of physical layer interface specification is ( )<br>
A. interface shape　B. pin function　C. physical address　D. signal level""",
    trans="""下列选项中，不属于物理层接口规范定义范围的是（ ）。<br>A. 接口形状　B. 引脚功能　C. 物理地址　D. 信号电平""",
    ans="""C（物理地址）。""",
    ana="""<p><b>【考点】</b>物理层与数据链路层的职责边界。</p>
<p><b>【说明】</b>接口形状属于机械特性，引脚功能属于功能特性，信号电平属于电气特性，都由物理层接口规范定义。物理地址（MAC 地址）用于链路层的帧寻址，属于数据链路层范畴。</p>
<p><b>【易错】</b>"物理地址"名字里有"物理"，但它不是物理层的内容；MAC 地址是数据链路层地址。</p>""",
)

add(
    num=54,
    topic="奈奎斯特 / QAM",
    en="""Under the condition of no noise, if the frequency bandwidth of a communication link is 3 kHz and QAM modulation technology with 4 phases and 4 amplitudes in each phase is adopted, the maximum data transmission rate of the communication link is ( )<br>
A. 12 kbps　B. 24 kbps　C. 48 kbps　D. 96 kbps""",
    trans="""无噪声条件下，通信链路带宽为 3 kHz，采用 QAM 调制，每个相位有 4 种相位、4 种幅度。该链路的最大数据传输速率为（ ）。<br>A. 12 kbps　B. 24 kbps　C. 48 kbps　D. 96 kbps""",
    ans="""B（24 kbps）。""",
    ana="""<p><b>【考点】</b>奈奎斯特定理 C = 2W·log<sub>2</sub>M。</p>
<p><b>【步骤】</b>① M = 4×4 = 16；② 每码元 4 bit；③ C = 2×3000×log<sub>2</sub>16 = 2×3000×4 = 24,000 bps = 24 kbps。</p>
<p><b>【易错】</b>M 是相位数与幅度数的乘积 16，不是 8；无噪声用奈奎斯特，不要用香农公式。</p>""",
)

add(
    num=55,
    topic="波特率与比特率",
    en="""If the data transmission rate of a communication link is 2400 bps and 4-phase modulation is adopted, the baud rate of the link is ( )<br>
A. 600 baud　B. 1200 baud　C. 4800 baud　D. 9600 baud""",
    trans="""某通信链路的数据传输速率为 2400 bps，采用 4 相调制，则该链路的波特率为（ ）。<br>A. 600 baud　B. 1200 baud　C. 4800 baud　D. 9600 baud""",
    ans="""B（1200 baud）。""",
    ana="""<p><b>【考点】</b>比特率 = 波特率 × 每码元比特数。</p>
<p><b>【步骤】</b>① 4 相调制每个码元有 4 种状态，携带 log<sub>2</sub>4 = 2 bit；② 波特率 = 2400 ÷ 2 = 1200 baud。</p>
<p><b>【易错】</b>把 4 相直接当成 4 bit（应为 2 bit）；比特率与波特率的换算关系是 log<sub>2</sub>M，不是 M。</p>""",
)

add(
    num=56,
    topic="香农公式",
    en="""If the frequency bandwidth connecting R2 and R3 link is 8 kHz and the signal-to-noise ratio is 30 dB, and the actual data transmission rate of the link is about 50% of the maximum data transmission rate, the actual data transmission rate of the link is about ( )<br>
A. 8 kbps　B. 20 kbps　C. 40 kbps　D. 80 kbps""",
    trans="""连接 R2 与 R3 的链路带宽为 8 kHz，信噪比为 30 dB，链路实际数据传输速率约为最大速率的 50%，则实际速率约为（ ）。<br>A. 8 kbps　B. 20 kbps　C. 40 kbps　D. 80 kbps""",
    ans="""C（40 kbps）。""",
    ana="""<p><b>【考点】</b>香农公式 C = W·log<sub>2</sub>(1 + S/N)；dB 与信噪比的换算。</p>
<p><b>【步骤】</b>① 30 dB = 10·log<sub>10</sub>(S/N)，故 S/N = 1000；② C<sub>max</sub> = 8000×log<sub>2</sub>(1001) ≈ 8000×9.97 ≈ 79.7 kbps ≈ 80 kbps；③ 实际速率 = 0.5×80 = 40 kbps。</p>
<p><b>【易错】</b>30 dB 对应 1000 倍，不是 30 倍；log<sub>2</sub>(1001) ≈ 10 是常用近似（严格为 9.97）。</p>""",
)

add(
    num=57,
    topic="影响信道传输速率的因素",
    en="""Among the following factors, which will not affect the channel data transmission rate is ( )<br>
A. signal to noise ratio　B. frequency bandwidth　C. symbol speed　D. signal propagation speed""",
    trans="""下列因素中，不会影响信道数据传输速率的是（ ）。<br>A. 信噪比　B. 频带宽度　C. 码元速率　D. 信号传播速度""",
    ans="""D（信号传播速度）。""",
    ana="""<p><b>【考点】</b>数据传输速率由带宽、信噪比、码元速率决定；传播速度只影响时延。</p>
<p><b>【说明】</b>奈奎斯特公式说明速率与带宽、码元状态数有关；香农公式说明速率与带宽、信噪比有关；码元速率直接决定波特率。信号传播速度决定信号在介质中走多快，影响传播时延，不改变单位时间能传多少比特。</p>
<p><b>【易错】</b>"传播速度快"不等于"传输速率高"；光纤传播速度略低于电缆，但带宽和速率高得多。</p>""",
)

add(
    num=58,
    topic="曼彻斯特编码波形译码",
    en="""If the following figure shows the signal waveform received by the 10Base-T network interface card, the bit string received by the network interface card is ( )<br><!--FIG-->
A. 00110110　B. 10101101　C. 01010010　D. 11000101""",
    trans="""下图是 10Base-T 网卡接收到的信号波形，则该网卡接收到的比特串是（ ）。<br>A. 00110110　B. 10101101　C. 01010010　D. 11000101""",
    ans="""A（00110110）。""",
    ana="""<p><b>【考点】</b>10Base-T 使用曼彻斯特编码，每个码元中间必有一次跳变；跳变方向表示比特。</p>
<p><b>【译码】</b>按码元逐位看中间跳变：低→高记为 0，高→低记为 1（IEEE 802.3 约定），得到 0 0 1 1 0 1 1 0，即 00110110。若采用相反约定，得到补码 11001001，不在选项中。</p>
<p><b>【易错】</b>不要把"电平高低"直接当比特（那是 NRZ）；曼彻斯特看的是每位中间的跳变方向。选项中没有 11001001，说明命题采用 IEEE 约定。</p>""",
    fig="p42_x584.jpeg",
    figw=88,
)

add(
    num=59,
    topic="GBN 重传帧数",
    en="""The data link layer uses the GBN protocol, and the sender has sent frames numbered 0～7. When the timer expires, if the sender only receives the acknowledgement of frames 0, 2 and 3, the number of frames to be retransmitted by the sender is ( )<br>
A. 2　B. 3　C. 4　D. 5""",
    trans="""数据链路层采用 GBN 协议，发送方已发送 0～7 号帧。计时器超时时，发送方只收到 0、2、3 号帧的确认，则发送方需要重传的帧数是（ ）。<br>A. 2　B. 3　C. 4　D. 5""",
    ans="""C（4 帧）。""",
    ana="""<p><b>【考点】</b>GBN 的累积确认：收到 ACK n 表示 n 号及之前的帧都已正确收到。</p>
<p><b>【步骤】</b>① 收到 3 号帧的确认，说明 0～3 号帧全部正确接收（2 号帧的确认也被 3 号累积确认覆盖）；② 超时后从最后一个被确认的帧之后开始重传，即 4、5、6、7 号，共 4 帧。</p>
<p><b>【易错】</b>不要按"只收到 0、2、3 三个确认"去重传 1、4、5、6、7 五帧；GBN 是累积确认，1 号帧已被 3 号确认覆盖。若题目改成 SR，则只需重传未被确认的 1、4、5、6、7 帧。</p>""",
)

add(
    num=60,
    topic="CSMA/CD 最小帧长与距离",
    en="""In a LAN using CSMA/CD protocol, the transmission medium is a complete cable, the transmission rate is 1 Gbps, and the signal propagation rate in the cable is 200,000 km/s. If the minimum data frame length is reduced by 800 bits, the distance between the farthest two stations needs to be at least ( )<br>
A. increased by 160 m　B. increased by 80 m　C. reduced by 160 m　D. reduced by 80 m""",
    trans="""某 CSMA/CD 局域网使用完整电缆，传输速率 1 Gbps，信号传播速率 200,000 km/s。若最小数据帧长度减少 800 bit，则最远两站点间距离至少应（ ）。<br>A. 增加 160 m　B. 增加 80 m　C. 减少 160 m　D. 减少 80 m""",
    ans="""D（减少 80 m）。""",
    ana="""<p><b>【考点】</b>CSMA/CD 最小帧长与争用期的关系：L<sub>min</sub>/R ≥ 2D/v，即 L<sub>min</sub> ≥ 2D·R/v。</p>
<p><b>【步骤】</b>① 帧长减少 800 bit，发送时延减少 800 ÷ 10<sup>9</sup> = 8×10<sup>-7</sup> s；② 为保持"发送时延 ≥ 2×传播时延"，传播时延需减少 4×10<sup>-7</sup> s；③ 距离减少量 = v·Δt = 2×10<sup>8</sup> × 4×10<sup>-7</sup> = 80 m。</p>
<p><b>【易错】</b>忘记除以 2（往返）；传播速率 200,000 km/s = 2×10<sup>8</sup> m/s，不要写成 2×10<sup>5</sup>。</p>""",
)

add(
    num=61,
    topic="TCP 三次握手",
    en="""Host A sends a TCP segment (SYN=1, seq=11220) to host B and expects to establish a TCP connection with host B. If host B accepts the connection request, the correct TCP segment sent by host B to host A may be ( )<br>
A. SYN=0, ACK=0, seq=11221, ack=11221<br>B. SYN=1, ACK=1, seq=11220, ack=11220<br>C. SYN=1, ACK=1, seq=11221, ack=11221<br>D. SYN=0, ACK=0, seq=11220, ack=11220""",
    trans="""主机 A 向主机 B 发送 TCP 报文段（SYN=1，seq=11220）请求建立连接。若 B 接受请求，B 发给 A 的正确报文段可能是（ ）。<br>A. SYN=0, ACK=0, seq=11221, ack=11221<br>B. SYN=1, ACK=1, seq=11220, ack=11220<br>C. SYN=1, ACK=1, seq=11221, ack=11221<br>D. SYN=0, ACK=0, seq=11220, ack=11220""",
    ans="""C。""",
    ana="""<p><b>【考点】</b>TCP 三次握手中 SYN+ACK 报文段的标志位与序号。</p>
<p><b>【说明】</b>B 接受连接时回复 SYN=1、ACK=1：① SYN=1 表示 B 也发起方向、同步自己的初始序号；② ACK=1 表示确认 A 的 SYN；③ 确认号 ack = A 的 seq + 1 = 11220 + 1 = 11221；④ B 自己的序号 seq 为其初始序号，题目给的选项中为 11221（可与 ack 相同，二者含义不同）。</p>
<p><b>【易错】</b>ack 必须是 11221 而不是 11220（SYN 占一个序号）；B 的 seq 是 B 自己的初始序号，不是照抄 A 的 seq。</p>""",
)

add(
    num=62,
    topic="TCP 发送窗口",
    en="""A TCP connection is established between host A and host B, and the MSS length of TCP is 1000 bytes. If the current congestion window of host A is 4000 bytes, after host A sends two MSS segments to host B continuously, host A successfully receives the confirmation segment of the first segment sent by host B, and the size of the receiving window in the confirmation segment is 2000 bytes, then the maximum number of bytes that host A can also send to host B is ( )<br>
A. 1000　B. 2000　C. 3000　D. 4000""",
    trans="""A、B 建立 TCP 连接，MSS = 1000 字节。A 当前拥塞窗口为 4000 字节，连续向 B 发送两个 MSS 的报文段后，成功收到 B 对第一个报文段的确认，确认报文中的接收窗口为 2000 字节。此时 A 还能向 B 发送的最大字节数是（ ）。<br>A. 1000　B. 2000　C. 3000　D. 4000""",
    ans="""A（1000 字节）。""",
    ana="""<p><b>【考点】</b>发送窗口 = min(拥塞窗口 cwnd, 接收窗口 rwnd)；已发送未确认的数据占用窗口。</p>
<p><b>【步骤】</b>① A 已发送 2 个 MSS = 2000 字节；② 收到第一个报文段的 ACK 后，仍有第二个报文段 1000 字节未被确认；③ 可用窗口 = min(cwnd, rwnd) − 未确认数据。此时 rwnd = 2000，cwnd ≥ 4000（慢启动还可能增至 5000），故 min = 2000；④ 还能发送 2000 − 1000 = 1000 字节。</p>
<p><b>【易错】</b>直接用 rwnd = 2000 作答，忘记减去已在途的 1000 字节；拥塞窗口不是瓶颈，接收窗口才是。</p>""",
)

add(
    num=63,
    topic="TCP 确认序号",
    en="""A TCP connection has been established between host A and host B. Host A sends three consecutive TCP segments to host B, including 300 bytes, 400 bytes and 500 bytes payload respectively. The sequence number of the third segment is 900. If host B receives only the first and third segments correctly, the confirmation sequence number sent by host B to host A is ( )<br>
A. 300　B. 500　C. 1200　D. 1400""",
    trans="""A、B 已建立 TCP 连接。A 连续向 B 发送三个 TCP 报文段，数据长度分别为 300、400、500 字节，第三个报文段的序号为 900。若 B 只正确收到第一个和第三个报文段，则 B 发给 A 的确认序号是（ ）。<br>A. 300　B. 500　C. 1200　D. 1400""",
    ans="""B（500）。""",
    ana="""<p><b>【考点】</b>TCP 确认号 = 期望收到的下一个字节序号；失序时重复确认缺口起点。</p>
<p><b>【步骤】</b>① 第三个报文段序号 900，其前有 400 + 300 = 700 字节，故第一个报文段序号 = 900 − 700 = 200；② 第一个报文段覆盖 200～499，第二个覆盖 500～899，第三个覆盖 900～1399；③ B 收到第一、三个，缺第二个，期望的下一个字节是 500，故确认号 = 500。</p>
<p><b>【易错】</b>不要确认 1200（第三个报文段末尾）或 1400；TCP 只按序确认，缺口未填补前一直确认 500。</p>""",
)

add(
    num=64,
    topic="TCP 拥塞窗口变化",
    en="""A TCP connection always sends TCP segments with 1 KB MSS. The sender has enough data to send. A timeout event occurs when the congestion window is 16 KB. If the transmission of TCP segments in the next four RTTs is successful, when all TCP segments sent in the fourth RTT receive positive responses, the size of the congestion window is ( )<br>
A. 7 KB　B. 8 KB　C. 9 KB　D. 16 KB""",
    trans="""某 TCP 连接始终以 1 KB MSS 发送报文段，发送方有足够数据。当拥塞窗口为 16 KB 时发生超时。若接下来四个 RTT 的传输都成功，则第四个 RTT 发送的所有报文段都收到确认时，拥塞窗口大小为（ ）。<br>A. 7 KB　B. 8 KB　C. 9 KB　D. 16 KB""",
    ans="""C（9 KB）。""",
    ana="""<p><b>【考点】</b>TCP 超时后的慢启动与拥塞避免：ssthresh = 超时窗口的一半，cwnd 置 1。</p>
<p><b>【步骤】</b>① 超时：ssthresh = 16 ÷ 2 = 8 KB，cwnd = 1 KB；② 第 1 个 RTT 后 cwnd = 2 KB；③ 第 2 个 RTT 后 cwnd = 4 KB；④ 第 3 个 RTT 后 cwnd = 8 KB（达到 ssthresh，慢启动结束）；⑤ 第 4 个 RTT 进入拥塞避免，cwnd = 8 + 1 = 9 KB。</p>
<p><b>【易错】</b>第 3 个 RTT 达到 8 KB 后不再翻倍；第 4 个 RTT 只加 1 KB，不是 16 KB 或 8 KB。</p>""",
)

add(
    num=65,
    topic="IPv6 地址展开",
    en="""An IPv6 address with zero compression is 1A00::C057:50:8:15/60, the full expression of this address with colon hexadecimal notation is ______.""",
    trans="""采用零压缩表示的 IPv6 地址为 1A00::C057:50:8:15/60，用完整冒号十六进制表示法写出该地址：______。""",
    ans="""1A00:0:0:0:C057:50:8:15/60。""",
    ana="""<p><b>【考点】</b>IPv6 的 "::" 零压缩：一个 "::" 代表一组或多组连续的 0，且整个地址中只能出现一次。</p>
<p><b>【步骤】</b>① 完整 IPv6 地址有 8 组 16 位；② 已写出 1A00、C057、50、8、15 共 5 组，故 "::" 代表 8 − 5 = 3 组 0；③ 展开为 1A00:0:0:0:C057:50:8:15/60。</p>
<p><b>【易错】</b>"::" 展开的组数 = 8 − 已写组数，不要多补或少补；/60 是前缀长度，不属于地址本身，展开时保留。</p>""",
)
