from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from lxml import etree as E
from docx import Document
from docx.shared import Inches
import json

ROOT=Path(r'D:/Legion/Downloads/微机原理资料包')
TMP=ROOT/'.work_docx_exp2'
SRC=Path(r'D:/Legion/Downloads/实验1 数据传送 预习实验报告.docx')
OUT=Path(r'D:/Legion/Downloads/实验2 静态存贮器16位读写 预习实验报告.docx')
assert OUT != SRC
assert sha256(SRC.read_bytes()).hexdigest()=='49ab7e68cc843d47a96430ee11abd52d3b89a776d7e5386170c773a9e2fc6237'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
REL='http://schemas.openxmlformats.org/package/2006/relationships'
NS={'w':W}
def q(t):return '{'+W+'}'+t
def add(parent,tag,**attrs):
    e=E.SubElement(parent,q(tag))
    for k,v in attrs.items():e.set(q(k),str(v))
    return e
with ZipFile(SRC) as z:
    parts={i.filename:z.read(i.filename) for i in z.infolist()}
root=E.fromstring(parts['word/document.xml']);body=root.find(q('body'))
ps=body.findall(q('p'));normal_proto=deepcopy(ps[21]);heading_proto=deepcopy(ps[20])
section=deepcopy(body.find(q('sectPr')))
heading_style=heading_proto.find(q('pPr')).find(q('pStyle')).get(q('val'))
normal_style=normal_proto.find(q('pPr')).find(q('pStyle'))
style_root=E.fromstring(parts['word/styles.xml'])
coverstyle_id=ps[4].find(q('pPr')).find(q('pStyle')).get(q('val'))
coverstyle=deepcopy(next(x for x in style_root.findall(q('style')) if x.get(q('styleId'))==coverstyle_id))
coverstyle.set(q('styleId'),'ReportTitle')
coverstyle.find(q('name')).set(q('val'),'Title')
for node in coverstyle.findall(q('aliases')):coverstyle.remove(node)
ppr=coverstyle.find(q('pPr'))
if ppr is not None:
    for tag in ['numPr','outlineLvl','pBdr']:
        for node in ppr.findall(q(tag)):ppr.remove(node)
rpr=coverstyle.find(q('rPr'))
if rpr is None:rpr=add(coverstyle,'rPr')
col=rpr.find(q('color'))
if col is None:col=add(rpr,'color',val='000000')
col.attrib.clear();col.set(q('val'),'000000')
style_root.append(coverstyle)
# Cover title and project field only; preserve both original controls.
title=ps[4]
for x in list(title):
    if x.tag!=q('pPr'):title.remove(x)
title.find(q('pPr')).find(q('pStyle')).set(q('val'),'ReportTitle')
rr=add(title,'r');rp=add(rr,'rPr');add(rp,'rFonts',ascii='微软雅黑',hAnsi='微软雅黑',eastAsia='微软雅黑');add(rp,'color',val='000000')
add(rr,'t').text='微机原理实验预习报告'
controls=root.findall('.//'+q('sdt'))
for control in controls:
    alias=control.find('./'+q('sdtPr')+'/'+q('alias'))
    if alias is not None and alias.get(q('val'))=='实验项目':
        texts=control.findall('./'+q('sdtContent')+'//'+q('t'))
        assert len(texts)==1
        texts[0].text='实验二 静态存贮器16位读写实验'
# Remove only the source body slots, keep cover and exact section properties.
for x in list(body)[19:]:
    if x.tag!=q('sectPr'):body.remove(x)
def append(x):body.insert(len(body)-1,x);return x
def run(p,text,size=24,bold=False,code=False):
    r=add(p,'r');rp=add(r,'rPr')
    add(rp,'rFonts',ascii='Consolas' if code else 'Times New Roman',hAnsi='Consolas' if code else 'Times New Roman',eastAsia='宋体')
    add(rp,'sz',val=size);add(rp,'szCs',val=size);add(rp,'color',val='000000')
    if bold:add(rp,'b')
    t=add(r,'t');t.text=text;t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    return r
def para(text='',size=24,bold=False,code=False,center=False,before=0,after=60,keep=False):
    p=deepcopy(normal_proto)
    for x in list(p):
        if x.tag!=q('pPr'):p.remove(x)
    pp=p.find(q('pPr'))
    for x in list(pp):
        if x.tag in [q('spacing'),q('ind'),q('jc'),q('rPr'),q('keepNext'),q('keepLines'),q('pageBreakBefore')]:pp.remove(x)
    add(pp,'ind',left='420',right='0',firstLine='0')
    add(pp,'jc',val='center' if center else 'left')
    add(pp,'spacing',before=before,after=after,line='260' if code else '300',lineRule='exact' if code else 'auto')
    if keep:add(pp,'keepNext')
    add(pp,'keepLines');add(pp,'snapToGrid',val='0')
    run(p,text,size,bold,code)
    return append(p)
def heading(text,page=False):
    p=deepcopy(heading_proto)
    for x in list(p):
        if x.tag!=q('pPr'):p.remove(x)
    pp=p.find(q('pPr'))
    if page:add(pp,'pageBreakBefore')
    add(pp,'keepNext')
    run(p,text,size=32,bold=True)
    return append(p)
def pagebreak():
    p=E.Element(q('p'));r=add(p,'r');add(r,'br',type='page');append(p)
def table(headers,rows,widths):
    tbl=E.Element(q('tbl'));pr=add(tbl,'tblPr');add(pr,'tblW',w=sum(widths),type='dxa');add(pr,'tblInd',w=420,type='dxa')
    borders=add(pr,'tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:add(borders,edge,val='single',sz=4,color='D9D9D9')
    margins=add(pr,'tblCellMar')
    for side,v in [('top',40),('bottom',40),('left',95),('right',95)]:add(margins,side,w=v,type='dxa')
    add(pr,'tblLayout',type='fixed');grid=add(tbl,'tblGrid')
    for w in widths:add(grid,'gridCol',w=w)
    for i,row in enumerate([headers]+rows):
        tr=add(tbl,'tr');trpr=add(tr,'trPr');add(trpr,'cantSplit')
        if i==0:add(trpr,'tblHeader')
        for j,text in enumerate(row):
            tc=add(tr,'tc');tcp=add(tc,'tcPr');add(tcp,'tcW',w=widths[j],type='dxa');add(tcp,'vAlign',val='center')
            if i==0:add(tcp,'shd',fill='EDEDED',val='clear')
            p=add(tc,'p');pp=add(p,'pPr');add(pp,'spacing',before=0,after=0,line=250,lineRule='auto');add(pp,'jc',val='left');add(pp,'snapToGrid',val='0')
            run(p,text,size=21,bold=(i==0))
    append(tbl);para('',size=4,after=20)
rels=E.fromstring(parts['word/_rels/document.xml.rels'])
used_ids={x.get('Id') for x in rels};next_id=20
new_media={}
def picture(name,width_inches,caption):
    global next_id
    while 'rId'+str(next_id) in used_ids:next_id+=1
    rid='rId'+str(next_id);next_id+=1;used_ids.add(rid)
    x=E.SubElement(rels,'{'+REL+'}Relationship');x.set('Id',rid);x.set('Type',R+'/image');x.set('Target','media/exp2_'+name+'.png')
    new_media['word/media/exp2_'+name+'.png']=(TMP/(name+'.png')).read_bytes()
    tmpdoc=Document();p=tmpdoc.add_paragraph();p.add_run().add_picture(str(TMP/(name+'.png')),width=Inches(width_inches))
    pp=deepcopy(p._p)
    for blip in pp.xpath('.//*[local-name()="blip"]'):blip.set('{'+R+'}embed',rid)
    for prop in pp.xpath('.//*[local-name()="docPr"]'):prop.set('id',str(next_id+100));prop.set('name',name);prop.set('descr',caption)
    ppr=E.Element(q('pPr'));add(ppr,'jc',val='center');add(ppr,'spacing',before=50,after=50);add(ppr,'keepNext');pp.insert(0,ppr)
    append(pp);para(caption,size=21,center=True,after=80)
# Page 2: the source's first three sections.
heading('实验目的与要求')
para('1、了解静态存贮器的特性及扩展方法，掌握存贮器的读写控制和基本时序。')
para('2、理解两片62256组成16位存贮器的原理，掌握8086对高、低字节存贮体的访问方法。')
para('3、完成外接RAM的按字赋值、复制与校验，熟悉星研软件中的单步、断点、寄存器和存储器窗口。')
heading('实验设备')
para('SUN系列实验仪一套，PC机一台，星研集成环境软件及TASM编译工具，实验连接线若干。')
heading('实验内容与要求')
para('1、将B4区两片62256连接为32K×16位存贮器，共64K字节。连接片选、读写控制、字节使能、地址和数据总线。')
para('2、按字对源区3000H～301FH赋递增值，再将数据复制到6000H～601FH，使用REPE CMPSW校验；本程序令DS=ES=8000H。')
para('3、预习MOVSW、CMPSW、REP、REPE、CLD、STD的作用，理解SI、DI、CX及方向标志DF的变化，单步记录关键指令执行结果。')
para('4、选做：检测数据是否正确，正确时八个数码管显示11111111，错误时显示00000000。基础程序先在TRUE或ERROR处观察结果。')
para('字数说明：3000H～301FH为32字节，只能存16个字，因此预习程序写0000H～000FH，CX=10H。讲义另列的0000H～001FH共有32个字，若按该数值范围完成，应将三处字数改为20H，源、目标末地址分别扩展到303FH、603FH。')
# Page 3: principles and flow, source-derived heading numbering.
heading('实验原理图',page=True)
para('两片62256分别连接D0～D7和D8～D15，组成32K×16位RAM。系统A1接芯片A0，依次连接；CPU A0参与字节通道选择。')
picture('circuit',5.0,'图1 两片62256组成16位存贮器的逻辑示意')
table(['BLE','BHE','本次访问的字节通道'],[
['0','0','同时选中低、高字节通道，偶地址字访问'],
['0','1','低字节通道，偶地址字节'],
['1','0','高字节通道，奇地址字节'],
['1','1','均未使能']], [850,850,6150])
para('mCS0的物理片选范围为80000H～BFFFFH。取DS=ES=8000H时，源、目标物理起点分别为83000H、86000H；确认这些地址未被仿真RAM出借设置覆盖。字数据按小端方式保存，例如0001H依次存为01H、00H。',size=22)
heading('实验流程图')
picture('flow',4.8,'图2 按字赋值 复制与校验流程')
# Page 4: wiring.
heading('实验连线',page=True)
para('断电后接线，B4选择RAM子区的控制端，避免与简单I/O子区混接。地址线错一位，数据线同位连接。')
table(['B4 RAM区端子','A3系统总线区端子'],[
['CS','mCS0'],['BLE','BLE'],['BHE','BHE'],['RD','MEMR'],['WR','MEMW'],
['JP49 A0～A7','JP29中的A1～A8'],
['JP38 A8～A15','JP33中的A9～A16'],
['JP57 D0～D7','JP42 D0～D7'],
['JP56 D8～D15','JP40 D8～D15']], [3400,4450])
para('地址逐根按RAM Ai→系统A(i+1)连接。JP29只取A1～A8，JP33只取A9～A16，应核对起始信号和排线顺序。表中RAM A15为板端标识，单片62256的实际地址输入只有A0～A14。')
para('选做数码管显示时，增加以下连线。',bold=True,keep=True)
table(['源端','目标端'],[
['A3 CS1、A0、A1','D3 CS、A0、A1，逐项对应'],
['D3 B 显示段码接口','F5 B，整组同序'],
['D3 C 显示位选接口','F5 C，整组同序']], [3400,4450])
para('D3的B、C为显示驱动接口，不能直接用PB、PC排针替代。选做显示还需配套InitKeyDisplay、Display8实现；本页后面的基础程序保留TRUE/ERROR判断方式，不依赖显示库。')
para('通电前复核片选、MEMR/MEMW及排线顺序；进入调试后检查DS、ES和存储器窗口的地址类型。')
# Page 5/6: minimal adaptation of exactly the user's original frame.
heading('实验源代码',page=True)
para('沿用实验一的段结构、CALL Move、方向判断及TRUE/ERROR分支，加入源区按字赋值，复制和比较改为字操作。SS、SP由装载调试环境正确初始化后运行。',size=22)
main_code='''_STACK SEGMENT STACK          ; 定义堆栈段
       DW 100 DUP(?)          ; 100个字，共200字节
_STACK ENDS

DATA   SEGMENT                ; 保留数据段结构
DATA   ENDS

CODE   SEGMENT                ; 定义代码段
START  PROC NEAR              ; 主程序
       ASSUME CS:CODE, DS:DATA, SS:_STACK
       MOV AX,DATA            ; 原数据段初始化
       MOV DS,AX              ; 初始化DS
       MOV ES,AX              ; 初始化ES
       NOP                    ; 空操作，便于调试观察

       MOV AX,8000H           ; B4外接RAM段地址
       MOV DS,AX              ; 设置源数据段
       MOV ES,AX              ; 设置目标数据段

       MOV CX,10H             ; 16个字
       MOV SI,3000H           ; 源区起点
       MOV AX,0000H           ; 首个字值
WRITE_DATA:
       MOV [SI],AX            ; 写入一个16位字
       ADD SI,2               ; 字地址增加2
       INC AX                 ; 字值增加1
       LOOP WRITE_DATA        ; 完成16个字的赋值

       MOV CX,10H             ; 复制16个字
       MOV SI,3000H           ; 重置源起点
       MOV DI,6000H           ; 设置目标起点
       CALL Move              ; 调用原框架的Move

       MOV CX,10H             ; 比较16个字
       MOV SI,3000H           ; 重置源起点
       MOV DI,6000H           ; 重置目标起点
       CLD                    ; DF=0，正向比较
       REPE CMPSW             ; 逐字比较两区数据
       JNE ERROR              ; 不相等则进入ERROR
TRUE:  JMP $                  ; 成功，原地循环
ERROR: JMP $                  ; 失败，原地循环'''
move_code='''Move   PROC NEAR              ; 按字复制子程序
       CLD                    ; 默认正向复制
       CMP SI,DI              ; 比较同段源目标偏移
       JZ Return              ; 起点相同，无需复制
       JNB Move1              ; SI>=DI，正向复制

       ADD SI,CX              ; 源指针增加CX
       ADD SI,CX              ; 合计增加2×CX
       SUB SI,2               ; 指向源区最后一个字
       ADD DI,CX              ; 目标指针增加CX
       ADD DI,CX              ; 合计增加2×CX
       SUB DI,2               ; 指向目标区最后一个字
       STD                    ; DF=1，反向复制
Move1: REP MOVSW              ; 每次复制2字节
Return:RET                    ; 返回主程序
Move   ENDP                   ; Move定义结束
START  ENDP                   ; START定义结束
CODE   ENDS                   ; 代码段结束
       END START              ; 指定程序入口'''
for line in main_code.splitlines():para(line or ' ',size=20,code=True,after=0)
pagebreak();para('实验源代码 续',size=24,bold=True,keep=True,after=100)
for line in move_code.splitlines():para(line or ' ',size=20,code=True,after=0)
para('Move中CX的单位为字，因此倒序起点应为“起点＋2×CX－2”。本例先从301EH、601EH开始倒序复制。返回后DF仍为1，主程序在比较前执行CLD恢复正向。',size=22,before=100)
para('与实验一相比，三处CX由100H字节改为10H字，MOVSB改为MOVSW，CMPSB改为CMPSW；倒序末地址的“＋CX－1”改为“＋2×CX－2”。',size=22)
# Page 7: clearly distinguish prediction from experiment evidence.
heading('实验结果',page=True)
para('以下为预期现象及实验记录计划，实际数据、截图和运行结果在实验后填写。',bold=True)
para('按字显示时，源区3000H、3002H至301EH应依次为0000H、0001H至000FH；复制后目标区6000H、6002H至601EH应具有相同字值。按字节显示时，0001H应显示为01 00。')
table(['观察位置','预期寄存器或程序状态'],[
['进入Move前','SI=3000H，DI=6000H，CX=0010H'],
['REP MOVSW执行前','SI=301EH，DI=601EH，DF=1'],
['复制完成 返回主程序','SI=2FFEH，DI=5FFEH，CX=0，DF=1'],
['全部比较完成','SI=3020H，DI=6020H，CX=0，ZF=1'],
['成功或失败分支','相同停在TRUE；发现不等停在ERROR']], [3000,4850])
para('调试计划：打开8000:3000与8000:6000两个存储器窗口；在CALL Move后的第一条指令设置断点，观察复制结果。暂停时改坏目标首字或末字，再从比较参数设置处继续，验证ERROR分支。')
para('最后一个字不等时CX也可能为0，需依据CMPSW后的ZF和JNE判断，不能只看CX。可另用55AAH、AA55H测试高低字节通道。')
para('实际记录：源区截图________；目标区截图________；成功分支________；人为改错后的失败分支________。')
heading('实验总结')
para('预习思考：Move比较SI和DI是为了在同段数据块重叠时选择复制方向。本实验两区不重叠，可直接正向复制；为沿用实验一框架，仍保留原方向判断，倒序复制同样正确。')
para('本实验将软件数据传送扩展到B4硬件RAM，需要同时核对片选范围、段地址、地址线错位和高低字节使能。一个字占两个字节，字数、地址增量与倒序末地址必须一致。')
para('实验后补充：实际接线与调试问题、解决方法、寄存器记录及实验体会。')
# Deliver only the final DOCX; save source for internal verification, not as extra output.
(TMP/'report_code.asm').write_text(main_code+'\n\n'+move_code+'\n',encoding='utf-8')
parts['word/document.xml']=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
parts['word/styles.xml']=E.tostring(style_root,xml_declaration=True,encoding='UTF-8',standalone=True)
parts['word/_rels/document.xml.rels']=E.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone=True)
parts.update(new_media)
with ZipFile(OUT,'w',ZIP_DEFLATED) as z:
    for n,b in parts.items():z.writestr(n,b)
# Fidelity verification: all noneditable ZIP members and section geometry exact.
inventory=json.loads((TMP/'package-inventory.json').read_text(encoding='utf-8'))
with ZipFile(OUT) as z:
    for n,meta in inventory.items():
        if meta['role']=='preserve-only':assert sha256(z.read(n)).hexdigest()==meta['sha256'],n
    final=E.fromstring(z.read('word/document.xml'))
    def shape(e):return (e.tag,dict(e.attrib),e.text,[shape(c) for c in e])
    assert shape(final.find(q('body')).find(q('sectPr')))==shape(section)
    assert len(final.findall('.//'+q('sdt')))==2
    assert final.findall('.//'+q('sdt'))[1].findall('.//'+q('t'))[0].text=='2026/10/19 星期一'
assert sha256(SRC.read_bytes()).hexdigest()=='49ab7e68cc843d47a96430ee11abd52d3b89a776d7e5386170c773a9e2fc6237'
print(OUT)
print('Preserve-only parts, two content controls, geometry and original source SHA verified.')

