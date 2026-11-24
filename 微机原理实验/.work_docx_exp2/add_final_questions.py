from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
from hashlib import sha256
from lxml import etree as E
import runpy, sys, json

sys.stdout.reconfigure(encoding='utf-8')
T=Path(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2')
target=T.parent.parent/'实验2 静态存贮器16位读写 最终实验报告.docx'
baseline=T/'before_32_words.docx'
assert target.read_bytes()==baseline.read_bytes(), 'Final report changed; inspect before patching.'
(T/'before_add_questions.docx').write_bytes(target.read_bytes())
sys.argv=['update_32_words.py','draft']
runpy.run_path(str(T/'update_32_words.py'),run_name='__main__')
source=T/'report_32_draft.docx'
out=T/'report_with_questions_review.docx'
with ZipFile(source) as z: parts={i.filename:z.read(i.filename) for i in z.infolist()}
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q=lambda s:'{'+W+'}'+s
root=E.fromstring(parts['word/document.xml']);body=root.find(q('body'))
def text(p):return ''.join(p.itertext()) if False else ''.join(p.xpath('.//w:t/text()',namespaces={'w':W}))
def settext(p,t):
    r=p.find(q('r'));rp=deepcopy(r.find(q('rPr'))) if r is not None and r.find(q('rPr')) is not None else None
    for c in list(p):
        if c.tag!=q('pPr'):p.remove(c)
    r=E.SubElement(p,q('r'))
    if rp is not None:r.append(rp)
    tt=E.SubElement(r,q('t'));tt.text=t;tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    return p

paras=body.findall(q('p'))
resultheading=next(p for p in paras if text(p)=='实验结果')
summaryheading=next(p for p in paras if text(p)=='实验总结')
normal=deepcopy(paras[paras.index(resultheading)+1])
for p in paras:
    if text(p).startswith('32字版程序的指令级仿真通过'):
        settext(p,'原16字版本运行时，源区与目标区一致，程序停在TRUE。本版按0000H至001FH共32个字设置三处CX=20H。实际调试中，将计数改为20H或40H后仍只观察到0000H至000FH，3020H处所见内容为乱值，32字写入是否完整及异常原因仍需核查。')
    elif text(p).startswith('Byte窗口中每两个字节'):
        settext(p,'32字程序的指令级仿真通过，但不能代替实验机验证。按设计，Word窗口应显示0000H至001FH；Byte窗口中00 00、01 00、02 00分别表示0000H、0001H、0002H，末尾001FH位于8000:303EH，两个字节为1F、00。')

def newpara(t,bold=False):
    p=settext(deepcopy(normal),t)
    pp=p.find(q('pPr'))
    if pp is None:pp=E.Element(q('pPr'));p.insert(0,pp)
    # New section paragraphs flow naturally; only the heading starts a new page.
    for tag in ['pageBreakBefore','keepNext']:
        for e in list(pp.findall(q(tag))):pp.remove(e)
    if bold:
        E.SubElement(pp,q('keepNext'))
        rp=p.find(q('r')).find(q('rPr'))
        if rp is None:rp=E.Element(q('rPr'));p.find(q('r')).insert(0,rp)
        if rp.find(q('b')) is None:E.SubElement(rp,q('b'))
    return p

heading=settext(deepcopy(summaryheading),'实验拓展与思考')
pp=heading.find(q('pPr'))
if pp is None:pp=E.Element(q('pPr'));heading.insert(0,pp)
if pp.find(q('pageBreakBefore')) is None:E.SubElement(pp,q('pageBreakBefore'))
at=body.index(summaryheading)
body.insert(at,heading);at+=1
items=[
('1、Move中为什么比较SI、DI，是否必须比较？',True),
('在DS=ES且传送范围不跨越段末尾的前提下，比较SI与DI是为了选择复制方向，防止源区与目标区重叠时覆盖尚未读取的数据。SI=DI时可直接返回；SI>DI时正向复制；SI<DI时原程序采用倒序复制。',False),
('倒序复制先把SI、DI移到各自最后一个字，再用STD使每次MOVSW后两个指针减2。数据仍从DS:[SI]写到ES:[DI]，源、目标没有交换，实际复制由REP MOVSW完成。本实验3000H源区与6000H目标区不重叠，正向也能完成复制，因此本次固定地址传送并非必须比较SI、DI；保留判断是为了沿用原Move结构。',False),
('2、本实验与实验一数据传送实验有何异同？',True),
('两者都使用SI、DI指向源区和目标区，由CX控制长度，并通过串传送、串比较及方向标志完成复制与校验。实验一主要练习程序中的数据传送；实验二还需访问外接SRAM，理解片选、读写控制及高低字节通道。原程序使用MOVSB、CMPSB，每次处理1字节；本实验使用MOVSW、CMPSW，每次处理16位字，指针每次变化2。32个字共64字节，32表示数量，数据宽度仍为16位。',False),
('4、各条指令的作用是什么？',True),
('程序中的每条指令已逐行注释。MOV完成寄存器或内存赋值，ADD、SUB与INC用于调整指针或字值；LOOP先将CX减1，非零时跳回。CALL与RET完成子程序调用和返回；NOP执行一次空操作，可作为断点位置，本身不会暂停程序。',False),
('CMP比较操作数而不改写它们；JZ在相等时跳转，JNB在无符号比较不低于时跳转，JNE在不等时跳转。CLD使DF=0，串操作后地址递增；STD使DF=1，地址递减。REP MOVSW按CX给出的字数复制，REPE CMPSW在相等且CX非零时继续比较。JMP $使程序停留在当前指令处循环。',False),
('SEGMENT、ENDS、DW、DUP、PROC、ENDP、ASSUME和END是汇编伪指令，用于定义段、存储空间、过程及入口，不作为CPU指令执行。ASSUME只声明段的对应关系，DS、ES仍须由MOV实际赋值。',False),
('5、单步执行时寄存器如何变化？',True),
('以下为三处CX=20H时的理论核对值，不作为实测记录。当前实验机的32字写入异常尚未查明，不能把这些数值写成已观察到的运行结果。',False),
('初始化：MOV AX,8000H后AX=8000H；MOV DS,AX和MOV ES,AX后DS=ES=8000H。NOP不改变这些值。写入准备完成后CX=0020H、SI=3000H、AX=0000H。',False),
('首轮写入：MOV [SI],AX把0000H存入8000:3000；ADD SI,2后SI=3002H；INC AX后AX=0001H；LOOP后CX=001FH并跳回。32轮结束时AX=0020H、SI=3040H、CX=0000H，最后写入的字应为001FH。',False),
('复制准备：重新设置CX=0020H、SI=3000H、DI=6000H。CALL进入Move，CLD使DF=0；CMP比较后因SI<DI而进入倒序准备，JZ与JNB均不跳转。AX仍为0020H。',False),
('倒序准备：SI两次加CX，依次为3020H、3040H，再减2为303EH；DI依次为6020H、6040H，再减2为603EH。STD使DF=1。REP MOVSW完成32次复制后SI=2FFEH、DI=5FFEH、CX=0000H，RET返回主程序。',False),
('比较与结束：重置CX=0020H、SI=3000H、DI=6000H，CLD使DF=0。若32个字均相等，REPE CMPSW结束时SI=3040H、DI=6040H、CX=0000H、ZF=1，JNE不跳转，进入TRUE；若发现不等，ZF=0并进入ERROR。最后一个字不等时CX也可能为0，因此不能只看CX判断成功。',False),
]
for t,b in items:body.insert(at,newpara(t,b));at+=1
assert not root.findall('.//'+q('tbl'))
content='\n'.join(text(p) for p in body.findall(q('p')))
assert content.count('MOV CX,20H')>=3
assert '3、绘制' not in content
assert all(s in content for s in ['实验拓展与思考','1、Move','2、本实验','4、各条指令','5、单步执行'])
parts['word/document.xml']=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for n,d in parts.items():z.writestr(n,d)
with ZipFile(baseline) as z:
    for n in z.namelist():
        if n not in ('word/document.xml','word/media/image3.png'):assert z.read(n)==parts[n],n
(T/'questions_manifest.json').write_text(json.dumps({'target':str(target),'baseline_sha256':sha256(baseline.read_bytes()).hexdigest(),'review':str(out),'questions':[1,2,4,5],'omitted':'optional circuit drawing per user','tables':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(out)
