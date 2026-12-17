from pathlib import Path
from docx import Document
from docx.shared import Pt,Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import shutil
root=Path('计算机网络/实验')
d=Document(next(root.glob('2026*合订版*.docx')))
p=d.paragraphs
def remove(i):
 for a in p[i]._p.xpath('.//a:blip'):d.part.drop_rel(a.get(qn('r:embed')))
 p[i].clear()
def fmt(a,text,size=10,b=False,font='Consolas',center=False):
 a.clear();a.alignment=int(center);f=a.paragraph_format;f.first_line_indent=f.left_indent=f.right_indent=Pt(0);f.space_after=f.space_before=Pt(2);f.line_spacing=Pt(size+4);f.keep_together=True;f.keep_with_next=b
 r=a.add_run(text);r.font.name=font;r.font.size=Pt(size);r.bold=b;r._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'宋体')
commands={17:'''ipconfig
Ethernet:
   IPv4 Address. . . . . . . . . . . : 10.17.45.198
   Subnet Mask . . . . . . . . . . . : 255.255.254.0
   Default Gateway . . . . . . . . . : fe80::5616:51ff:fe56:8e79%21
                                       10.17.45.254''',19:'''arp -a 10.17.45.254 -N 10.17.45.198
Interface: 10.17.45.198 --- 0x15
  Internet Address      Physical Address      Type
  10.17.45.254          54-16-51-56-8e-79     dynamic''',23:'''ping -n 4 10.17.45.254
Pinging 10.17.45.254 with 32 bytes of data:
Reply from 10.17.45.254: bytes=32 time=1ms TTL=64
Reply from 10.17.45.254: bytes=32 time=1ms TTL=64
Reply from 10.17.45.254: bytes=32 time=1ms TTL=64
Reply from 10.17.45.254: bytes=32 time<1ms TTL=64
Ping statistics for 10.17.45.254:
    Packets: Sent = 4, Received = 4, Lost = 0 (0% loss),
    Minimum = 0ms, Maximum = 1ms, Average = 0ms''',25:'''route print -4
Network Destination  Netmask          Gateway       Interface     Metric
0.0.0.0              0.0.0.0          10.17.45.254  10.17.45.198      35
0.0.0.0              0.0.0.0          198.18.0.2    198.18.0.1         0
10.17.44.0           255.255.254.0    On-link       10.17.45.198     291
10.17.45.198         255.255.255.255  On-link       10.17.45.198     291
10.17.45.255         255.255.255.255  On-link       10.17.45.198     291''',27:'''tracert -d -h 2 -w 500 10.17.45.254
Tracing route to 10.17.45.254 over a maximum of 2 hops:
  1     1 ms    <1 ms    <1 ms    10.17.45.254
Trace complete.''',32:'''tshark -v
TShark (Wireshark) 5.0.0 (v5.0.0-0-gf4f95f36ce2f).''',37:'''capinfos -I http.pcapng
Description = Meta
Filter string = tcp port 80 and host 198.18.0.1 and host 198.18.1.37
Number of packets = 10'''}
for i,text in commands.items():
 remove(i);fmt(p[i],p[i+1].text[1:],11,True,'Arial');fmt(p[i+1],text,9.5 if i==25 else 10)
p[21].text='arp -a 查询到网关 10.17.45.254 对应的动态表项为 54-16-51-56-8e-79，与抓包中的 ARP 应答一致。ipconfig 和 route 仅摘录相关行。'
p[39].text=p[39].text.replace('图中为capinfos','上方为 capinfos ')
out=root/'实验二'/'清晰截图';out.mkdir(exist_ok=True)
for j,i in enumerate([131,140,150,160,169],1):
 file=out/next(out.parent.glob(f'0{j} *.png')).name;shutil.copyfile(f'.labsharp/c{j}.png',file);remove(i);p[i].paragraph_format.line_spacing=1.0;p[i].add_run().add_picture(str(file),width=Cm(14.5))
for i,key in zip([35,43,49,56,65,72,74,79,86,93,100,107,116,118],'三-2 三-4a 三-4b 三-5 四-1 四-2 四-7 四-3 四-4 四-5 四-6 五-3 五-1 五-2'.split()):
 file=next((root/'实验一'/'清晰截图').glob(key+' *.png'));remove(i);p[i].paragraph_format.line_spacing=1.0;p[i].add_run().add_picture(str(file),width=Cm(14.5));p[i+1].text='图'+file.stem
for i in [67,68,113,177,178,180]:
 remove(i);p[i]._p.getparent().remove(p[i]._p)
p[173].text='交换机接入端口'
p[174].text=p[174].text.split('实际铺设')[0]
p[179].text='六个部门的代表机均能通过同一台出口路由器 Edge 访问外部主机 External。'
p[76].text='7　UDP 首部为 D3 72 C0 2D 00 15 7F 4B。源端口为 54130，目的端口为 49197。长度字段为 21 字节，包括 8 字节首部和 13 字节数据。校验和为 0x7F4B，用于检测传输差错。'
for i in [74,118]:p[i].paragraph_format.page_break_before=True
d.settings.element.append(OxmlElement('w:doNotAutoCompressPictures'))
d.save(root/'2026年《计算机网络》实验报告（修订中）.docx')
