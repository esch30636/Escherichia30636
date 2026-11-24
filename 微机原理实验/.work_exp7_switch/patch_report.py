from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from xml.parsers import expat
from copy import deepcopy
import json,hashlib

ROOT=Path(__file__).resolve().parent.parent;WORK=Path(__file__).resolve().parent
REPORT=ROOT/'实验七'/'实验七_8086中断实验预习报告.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';NS={'w':W,'a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
with ZipFile(REPORT) as z:
    infos=z.infolist();parts={i.filename:z.read(i) for i in infos}
raw=parts['word/document.xml'];root=E.fromstring(raw);body=root.find('w:body',NS)
def para(template,text):
    p=deepcopy(template)
    p.attrib.clear()
    props=p.find('w:pPr',NS)
    rp=p.find('.//w:rPr',NS)
    rp=deepcopy(rp) if rp is not None else None
    for c in list(p):
        if c is not props:p.remove(c)
    r=E.SubElement(p,'{'+W+'}r')
    if rp is not None:r.append(rp)
    t=E.SubElement(r,'{'+W+'}t');t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=text
    return E.tostring(p,encoding='utf-8',with_tail=False)
texts={
21:'了解8086硬件中断机制，掌握中断类型号和中断向量的作用。利用S4拨动开关、74HC244和8255实现交通灯中断控制，学习现场保护、现场恢复和IRET；不使用8259和INT软中断。',
25:'完成实验七内容B。正常时按交通灯B组要求运行：红绿灯阶段6s（含绿灯闪3次），黄灯4s。S4拨高触发硬件中断，双黄灯持续闪烁；S4拨低后恢复原灯态，继续正常交通灯。',
26:'F4区8位拨码固定中断号11H。B2区S4的正脉冲输出同时接INTR和PC0：INTR触发中断，PC0反馈开关电平。中断程序每半周期检查PC0，低电平时返回。',
31:'IF＝1且INTR为高时，8086通过/INTA读取11H，按0000:0044H处向量进入服务程序。8255控制字81H使PA输出、PC低4位输入；读取0272H的bit0判断是否继续黄闪。LED低电平点亮。',
38:'B2区S4正脉冲输出同时分接A3区INTR和D3区PC0。PC0也可从JP24第1位引出，先用逻辑笔确认S4输出高、低电平能随位置保持。',
41:'F4拨码IN7～IN0固定00010001，不作为模式开关；S4初始置低。B4的RD必须接INTA。新增PC0反馈线必接，否则中断程序不能判断何时退出。',
43:'程序只用硬件中断，INT_NO＝11H。S4正脉冲端分接INTR与PC0；CTRL_WORD＝81H。DELAY_COUNT仍须校准至每单位0.5s。星研使用GBK编码源文件，UTF-8副本代码相同。',
114:'CUR_LIGHT保存正常灯码。中断保持SI不变，并保存、恢复AX、BX、CX、DX、DI、DS；主程序的状态位置和剩余延时得以保留。',
154:'中断内保持IF＝0，开关高时持续黄闪。程序在亮、灭间检查PC0，开关低时恢复灯态并IRET。单位校准为0.5s后，返回检测延迟最多约0.5s；黄闪不再限于10次。',
156:'预期现象：正常时按交通灯B组顺序循环；S4拨高后，两方向红、绿灯均灭，双黄灯持续同步闪烁；S4拨低后，在一个延时单位内恢复所保存的灯态，继续原流程。',
157:'实测记录：中断号11H；S4高时现象________；拨低后恢复________；延时校准值________。实验照片及实际问题在上机后补充。',
160:'请求来自B2区S4的正脉冲输出，输出分接INTR和PC0。F4拨码独立固定为00010001，提供11H中断号（1＋5＋2＋9＝17）。S4高时进入并保持双黄闪，低时退出；先用逻辑笔检查该输出与PC0电平一致。',
165:'4  为什么要增加PC0反馈线？',
166:'INTR用于请求中断，程序不能直接读取CPU的INTR引脚。将同一开关输出分接PC0后，可通过IN AL,DX读取0272H，检查bit0决定继续黄闪或返回。返回前INTR应低，避免IRET恢复IF后再响应。',
168:'PA1和PA5接两方向黄灯，低有效，故黄灯同亮码为FFH－02H－20H＝DDH，全灭码为FFH。S4拨低后，程序先输出CUR_LIGHT，再恢复寄存器并IRET；SI保持不变，原延时计数恢复后从断点继续。'
}
replacements={(i,i+1):para(body[i],t) for i,t in texts.items()}
code=(WORK/'EXP7_UTF8.ASM').read_text(encoding='utf-8').splitlines()
a=code.index('RESTART:');b=code.index('IRQ_SERVICE PROC FAR')
for begin,end,lines in [(44,84,code[:a]),(85,111,code[a:b]),(118,154,code[b:])]:
    replacements[(begin,end)]=b''.join(para(body[44],line) for line in lines)
depth=0;bd=None;starts=[]
parser=expat.ParserCreate()
def start(name,attrs):
    global depth,bd
    depth+=1
    if name=='w:body':bd=depth
    elif bd is not None and depth==bd+1:starts.append(parser.CurrentByteIndex)
def end(name):
    global depth,bd
    if name=='w:body':bd=None
    depth-=1
parser.StartElementHandler=start;parser.EndElementHandler=end;parser.Parse(raw,True)
new=raw
for (begin,end),chunk in sorted(replacements.items(),reverse=True):new=new[:starts[begin]]+chunk+new[starts[end]:]
assert new[:starts[20]]==raw[:starts[20]]
E.fromstring(new);parts['word/document.xml']=new
relroot=E.fromstring(parts['word/_rels/document.xml.rels'])
for i,name in [(29,'circuit'),(33,'flow')]:
    rid=body[i].xpath('.//a:blip/@r:embed',namespaces=NS)[0]
    target=next(r.get('Target') for r in relroot if r.get('Id')==rid)
    parts['word/'+target]=(WORK/(name+'.png')).read_bytes()
with ZipFile(REPORT,'w') as z:
    for info in infos:z.writestr(info,parts[info.filename])
with ZipFile(WORK/'switch_before.docx') as z:
    changed=[n for n in z.namelist() if z.read(n)!=parts[n]]
proof={'cover_xml_exact':True,'changed_parts':changed,'interrupt_hex':'11H','8255_control':'81H','feedback':'S4 positive output to INTR and PC0','mode':'high:continuous dual yellow; low:restore','soft_interrupt_instructions':False,'report_sha256':hashlib.sha256(REPORT.read_bytes()).hexdigest()}
(WORK/'report_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False,indent=2))
