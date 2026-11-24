from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math

ROOT=Path(__file__).resolve().parent
FONT=r'C:\Windows\Fonts\simsun.ttc'
BOLD=r'C:\Windows\Fonts\simhei.ttf'

def canvas(w,h):
    im=Image.new('RGB',(w,h),'white')
    return im,ImageDraw.Draw(im)

def text(d,xy,s,size=30,bold=False,anchor='mm'):
    d.multiline_text(xy,s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill='black',anchor=anchor,align='center',spacing=12)

def box(d,rect,s,size=30):
    d.rounded_rectangle(rect,radius=12,fill='white',outline='black',width=3)
    text(d,((rect[0]+rect[2])/2,(rect[1]+rect[3])/2),s,size)

def arrow(d,pts,label=None,labelxy=None,size=26):
    d.line(pts,fill='black',width=3)
    x,y=pts[-1]; x0,y0=pts[-2]; a=math.atan2(y-y0,x-x0)
    d.polygon([(x,y),(x-14*math.cos(a-.5),y-14*math.sin(a-.5)),(x-14*math.cos(a+.5),y-14*math.sin(a+.5))],fill='black')
    if label:text(d,labelxy,label,size)

im,d=canvas(1600,820)
box(d,(30,70,340,190),'B2  S4拨动开关\n正脉冲输出端',28)
box(d,(1120,65,1560,320),'A3  8086\nINTR 接收中断请求\n/INTA 中断响应\nD0～D7 读取类型号')
arrow(d,[(340,125),(1120,125)],'INTR（高电平有效）',(730,95))
box(d,(30,300,340,430),'F4  8位拨动开关\n设定中断类型号 n')
box(d,(465,280,900,460),'B4 I/O区 74HC244\nIN0～IN7 → D0～D7\nCS244、BLE 接 GND')
arrow(d,[(340,365),(465,365)],'JP27→JP52',(395,260),23)
arrow(d,[(900,365),(1040,365),(1040,240),(1120,240)],'JP57→JP41',(1115,392),24)
arrow(d,[(1120,295),(980,295),(980,435),(900,435)],'/INTA→RD',(1070,450),25)
box(d,(465,595,900,770),'D3  8255，控制字81H\nPA输出0270H，PC0输入\nCS←CS1，A0/A1同名接',28)
arrow(d,[(400,125),(400,685),(465,685)])
d.ellipse((395,120,405,130),fill='black')
text(d,(210,510),'同一S4输出分接PC0\nPC口0272H的第0位',26)
box(d,(1120,595,1560,770),'F4  LED1～LED8\nPA0/1/2 东西绿/黄/红\nPA4/5/6 南北绿/黄/红')
arrow(d,[(1305,320),(1305,515),(680,515),(680,595)],'板上数据与读写总线',(965,548),25)
arrow(d,[(900,685),(1120,685)],'JP23→JP18',(1010,647),25)
text(d,(220,670),'0 点亮，1 熄灭\nPA3、PA7 保持1',28)
im.save(ROOT/'circuit.png',dpi=(300,300))

im,d=canvas(1600,1050)
text(d,(410,35),'主程序',34,True)
text(d,(1215,35),'中断服务程序',34,True)
for rect,s in [((140,85,680,185),'关中断，初始化 SS/SP、DS'),((140,240,680,350),'安装中断向量 n×4\n初始化8255，灯全灭，STI'),((140,405,680,515),'取灯光码，保存并输出\n按高字节调用延时'),((140,570,680,680),'指向下一状态\n表结束后重新开始')]:box(d,rect,s)
for y1,y2 in [(185,240),(350,405),(515,570)]:arrow(d,[(410,y1),(410,y2)])
arrow(d,[(140,625),(65,625),(65,460),(140,460)])
box(d,(950,85,1500,175),'CPU保存 FLAGS、CS、IP\n清 IF，进入中断入口',29)
box(d,(950,220,1500,310),'保存寄存器和数据段\n保护主程序现场',29)
d.polygon([(1225,355),(1495,420),(1225,485),(955,420)],fill='white',outline='black',width=3)
text(d,(1225,420),'读取PC0：S4为高？',28)
box(d,(950,540,1500,650),'DDH亮 / FFH灭，各一单位\n每半周期检查开关电平',29)
box(d,(950,735,1500,825),'恢复正常灯光码\n逆序恢复寄存器',29)
box(d,(950,870,1500,960),'IRET 恢复 IP、CS、FLAGS\n返回原断点继续运行',29)
for y1,y2 in [(175,220),(310,355),(485,540),(825,870)]:arrow(d,[(1225,y1),(1225,y2)])
text(d,(1265,513),'是',25)
arrow(d,[(1500,595),(1560,595),(1560,420),(1495,420)])
arrow(d,[(955,420),(865,420),(865,780),(950,780)])
text(d,(898,455),'否',25)
arrow(d,[(680,460),(820,460),(820,140),(950,140)],'INTR且IF=1',(810,85),26)
arrow(d,[(950,915),(815,915),(815,970),(95,970),(95,495),(140,495)],'中断返回后继续原流程',(850,1020),27)
text(d,(415,785),'中断可发生在正常循环的任意阶段\n返回后继续剩余延时和后续状态',28)
im.save(ROOT/'flow.png',dpi=(300,300))
print('diagrams ready',flush=True)
