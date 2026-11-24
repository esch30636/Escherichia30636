from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from hashlib import sha256
from lxml import etree as E
import json
D=Path(r'D:/Legion/Downloads');T=D/'微机原理资料包'/'.work_docx_exp2'
S=T/'before_final_report.docx';O=D/'实验2 静态存贮器16位读写 最终实验报告.docx'
assert not O.exists(),'Output already exists.'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q=lambda t:'{'+W+'}'+t
with ZipFile(S) as z:parts={i.filename:z.read(i.filename) for i in z.infolist()}
root=E.fromstring(parts['word/document.xml']);body=root.find(q('body'))
def text(p):return ''.join(p.xpath('.//w:t/text()',namespaces={'w':W}))
oldcode=[]
inside=False
for p in body.findall(q('p')):
 t=text(p)
 if t.startswith('; 实验二：'):inside=True
 if inside:oldcode.append(t)
 if t.strip().startswith('END START'):break
assert inside
normal=deepcopy(next(p for p in body.findall(q('p')) if text(p).startswith('源区3000H')))
def replace(p,t):
 rr=p.find(q('r'))
 props=deepcopy(rr.find(q('rPr'))) if rr is not None and rr.find(q('rPr')) is not None else None
 for c in list(p):
  if c.tag!=q('pPr'):p.remove(c)
 r=E.SubElement(p,q('r'))
 if props is not None:r.append(props)
 x=E.SubElement(r,q('t'));x.text=t;x.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 return p
def newpara(t):return replace(deepcopy(normal),t)
replacements=[
('微机原理实验预习报告','微机原理实验报告'),
('3、预习MOVSW','3、使用MOVSW、CMPSW、REP、REPE、CLD、STD完成传送与比较，分析SI、DI、CX及方向标志DF在执行过程中的变化。'),
('字数说明：','本实验按3000H～301FH的32字节范围处理16个字，CX取10H，依次写入0000H～000FH；目标区为6000H～601FH。'),
('mCS0的物理片选范围','mCS0的物理片选范围为80000H～BFFFFH。程序取DS=ES=8000H，源、目标物理起点分别为83000H、86000H。字数据按小端方式保存，例如0001H依次存为01H、00H。'),
('断电后接线，','本实验使用B4的RAM子区，地址线错一位连接，数据线同位连接。'),
('RAM地址线按','RAM地址线按Ai接系统A(i+1)，即RAM A0接系统A1。RAM A15是板端标识，单片62256实际地址输入为A0～A14。')]
remove_starts=['4、选做：','选做数码管显示时，','D3区的CS、A0、A1','D3的B、C是显示驱动接口','通电前复核片选、']
for p in list(body.findall(q('p'))):
 t=text(p)
 if any(t.startswith(x) for x in remove_starts):
  body.remove(p);continue
 for old,new in replacements:
  if t.startswith(old):replace(p,new);break
# Replace result and conclusion bodies with confirmed outcome and concise analysis.
children=list(body)
res=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p)=='实验结果')
summary=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p)=='实验总结')
resheading=children[res];sumheading=children[summary]
for p in children[res+1:summary]:body.remove(p)
at=body.index(sumheading)
results=[
'程序对源区3000H～301FH按字写入0000H～000FH，并将这16个字复制到目标区6000H～601FH。实验运行后，源区与目标区数据一致，程序停在TRUE处自循环，本次基础实验的按字复制与校验通过。',
'从程序流程看，SI=3000H小于DI=6000H，Move进入倒序分支，从301EH和601EH开始逐字复制。复制结束后，主程序重新设置SI、DI、CX，并用CLD恢复正向，再由REPE CMPSW比较。',
'本次比较未发现不一致，JNE ERROR没有发生跳转。判断结果应依据比较标志和程序停留位置；仅凭CX为0不能排除最后一个字不等的情况。']
for t in results:body.insert(at,newpara(t));at+=1
children=list(body);at=body.index(sumheading)+1
for p in children[at:]:
 if p.tag!=q('sectPr'):body.remove(p)
conclusions=[
'本实验在实验一Move框架上完成了16位外接SRAM的赋值、复制与校验。两片62256分别承担低、高字节通道，系统地址线比RAM片内地址线高一位；段地址8000H使源、目标落在B4的存储器片选范围内。',
'将字节操作改为字操作时，CX表示字数，SI和DI每次变化2，倒序末字起点应按“起点＋2×字数－2”计算。本实验两区不重叠，保留原来的方向判断，倒序复制同样能正确完成传送。']
for t in conclusions:body.insert(at,newpara(t));at+=1
newcode=[];inside=False
for p in body.findall(q('p')):
 t=text(p)
 if t.startswith('; 实验二：'):inside=True
 if inside:newcode.append(t)
 if t.strip().startswith('END START'):break
assert newcode==oldcode,'Code changed unexpectedly.'
alltext='\n'.join(text(p) for p in body.findall(q('p')))
assert '预习' not in alltext and '待补充' not in alltext and '实验后补充' not in alltext
assert not root.findall('.//'+q('tbl'))
parts['word/document.xml']=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(O,'w',ZIP_DEFLATED) as z:
 for n,data in parts.items():z.writestr(n,data)
with ZipFile(S) as old,ZipFile(O) as new:
 assert set(old.namelist())==set(new.namelist())
 for n in old.namelist():
  if n!='word/document.xml':assert old.read(n)==new.read(n),n
(T/'final_report_manifest.json').write_text(json.dumps({'source_sha256':sha256(S.read_bytes()).hexdigest(),'source_path':str(S),'output_path':str(O),'user_confirmed':'源区与目标区一致，程序停在TRUE，仅完成基础实验','code':'unchanged from latest report; code2 version','format':'no tables; cover preserved except report title'},ensure_ascii=False,indent=2),encoding='utf-8')
print('Saved:',O)
print('Latest code preserved; confirmed results inserted; all non-document XML parts unchanged.')

