from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from lxml import etree as E
from hashlib import sha256
import sys,json
status=sys.argv[1] if len(sys.argv)>1 else 'draft'
assert status in ['draft','success','not_rerun']
T=Path(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2')
S=T/'before_32_words.docx';O=T/('report_32_'+status+'.docx')
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q=lambda t:'{'+W+'}'+t
with ZipFile(S) as z:parts={i.filename:z.read(i.filename) for i in z.infolist()}
root=E.fromstring(parts['word/document.xml']);body=root.find(q('body'))
def text(p):return ''.join(p.xpath('.//w:t/text()',namespaces={'w':W}))
def ptext(p,t):
 r=p.find(q('r'));props=deepcopy(r.find(q('rPr'))) if r is not None and r.find(q('rPr')) is not None else None
 for c in list(p):
  if c.tag!=q('pPr'):p.remove(c)
 r=E.SubElement(p,q('r'))
 if props is not None:r.append(props)
 tt=E.SubElement(r,q('t'));tt.text=t;tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 return p
oldcode=[];inside=False
for p in body.findall(q('p')):
 t=text(p)
 if t.startswith('; 实验二：'):inside=True
 if inside:oldcode.append(t)
 if inside and t.strip().startswith('END START'):break
mapping={
'2、按字对源区':'2、按字向3000H～303FH写入0000H～001FH共32个字，再复制到6000H～603FH，用REPE CMPSW校验；DS=ES=8000H。',
'本实验按3000H':'本实验按16位字操作，每个字占2字节。32个字共64字节，赋值、复制、比较的三处CX均取20H；最后一个字001FH位于源区303EH和目标区603EH。',
'; 本版处理16个字：':'; 本版处理32个字：3000H～303FH，依次写入0000H～001FH。',
'; 若需写入0000H～001FH':'; 赋值、复制、比较三处均使用MOV CX,20H。',
'; 此时源区扩展到':'; 每字16位，占2字节；32个字共64字节，目标区6000H～603FH。'}
for p in body.findall(q('p')):
 t=text(p)
 for start,new in mapping.items():
  if t.startswith(start):ptext(p,new);break
 else:
  if t.lstrip().startswith('MOV CX,10H'):
   new=t.replace('MOV CX,10H','MOV CX,20H')
   new=new.replace('准备写16个字，共32字节','准备写32个字，共64字节').replace('设置复制字数为16','设置复制字数为32').replace('重新设置比较字数为16','重新设置比较字数为32')
   ptext(p,new)
  elif t.lstrip().startswith('INC AX'):ptext(p,t.replace('0000H～000FH','0000H～001FH'))
# Replace result prose without attributing a newly modified run to earlier confirmation.
children=list(body)
ri=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p)=='实验结果')
si=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p)=='实验总结')
proto=deepcopy(children[ri+1]);heading=children[si]
for p in children[ri+1:si]:body.remove(p)
if status=='success':
 first='程序将0000H～001FH共32个字写入3000H～303FH，再复制到6000H～603FH。重新运行后，源区与目标区数据一致，程序停在TRUE处，32字版本的赋值、复制和校验通过。'
elif status=='not_rerun':
 first='原16字版本已运行成功，源区与目标区一致并停在TRUE。本版改为32个字，写入0000H～001FH，源区扩至3000H～303FH，目标区扩至6000H～603FH；修改后尚未重新运行。'
else:
 first='32字版程序的指令级仿真通过：源区3000H～303FH为0000H～001FH，复制后目标区6000H～603FH与源区一致。硬件复测结果尚待确认，需核对末字001FH及TRUE处的运行状态。'
results=[
first,
'Byte窗口中每两个字节组成一个16位字：00 00、01 00、02 00分别表示0000H、0001H、0002H。末尾应为1E 00、1F 00；001FH在303EH处按字显示，在303EH、303FH处按字节显示为1F、00。',
'按程序计算，倒序复制从303EH、603EH开始。比较前重置SI、DI、CX并执行CLD，全部比较完成时SI=3040H、DI=6040H、CX=0。根据比较标志和TRUE/ERROR位置判断结果，不能只看CX。']
at=body.index(heading)
for t in results:body.insert(at,ptext(deepcopy(proto),t));at+=1
if status=='draft':
 for p in body.findall(q('p')):
  if text(p).startswith('本实验在实验一Move框架上完成了'):
   ptext(p,'程序沿用实验一Move框架，实现32个16位字的赋值、复制与校验。两片62256分别承担低、高字节通道，系统地址线比RAM片内地址线高一位；段地址8000H使源、目标落在B4的存储器片选范围内。')
# Keep code intact except the three required count changes; validate executable diff.
newcode=[];inside=False
for p in body.findall(q('p')):
 t=text(p)
 if t.startswith('; 实验二：'):inside=True
 if inside:newcode.append(t)
 if inside and t.strip().startswith('END START'):break
def instructions(lines):
 return [s for t in lines if (s:=t.split(';')[0].strip())]
oldins=instructions(oldcode);newins=instructions(newcode)
assert len(oldins)==len(newins)
diff=[(a,b) for a,b in zip(oldins,newins) if a!=b]
assert diff==[('MOV CX,10H','MOV CX,20H')]*3,diff
alltext='\n'.join(text(p) for p in body.findall(q('p')))
assert alltext.count('MOV CX,20H')>=3
for obsolete in ['3000H～301FH','6000H～601FH','0000H～000FH','301EH','601EH','CX取10H','CX取10H']:
 assert obsolete not in alltext,obsolete
assert not root.findall('.//'+q('tbl'))
parts['word/document.xml']=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
# The flow diagram is rId9 -> media/image3.png in this retained document.
parts['word/media/image3.png']=(T/'flow_32.png').read_bytes()
with ZipFile(O,'w',ZIP_DEFLATED) as z:
 for n,data in parts.items():z.writestr(n,data)
with ZipFile(S) as old,ZipFile(O) as new:
 assert set(old.namelist())==set(new.namelist())
 for n in old.namelist():
  if n not in ['word/document.xml','word/media/image3.png']:assert old.read(n)==new.read(n),n
(T/'report_32_code.asm').write_text('\n'.join(newcode)+'\n',encoding='utf-8')
(T/'report_32_manifest.json').write_text(json.dumps({'status':status,'source_sha256':sha256(S.read_bytes()).hexdigest(),'output':str(O),'changes':['32 words','three CX=20H','source 3000H-303FH','destination 6000H-603FH','values 0000H-001FH','flow diagram','Byte readout explanation']},ensure_ascii=False,indent=2),encoding='utf-8')
print(O)
print('Three instruction changes verified; obsolete address ranges removed; no tables.')

