const sharp=require('C:/Users/taiya/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const base='D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/';
const fs=require('fs');
const common='<style>text{font-family:Microsoft YaHei,SimSun,sans-serif;fill:#000;font-size:25px} .small{font-size:21px} .b{font-weight:bold} rect,polygon{fill:#fff;stroke:#222;stroke-width:2} path{fill:none;stroke:#222;stroke-width:2}</style><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" style="fill:#222;stroke:none"/></marker></defs>';
const circuit='<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="330">'+common+
'<rect x="10" y="55" width="245" height="230"/><text x="132" y="100" text-anchor="middle" class="b">8086 系统总线</text><text x="132" y="145" text-anchor="middle">A3 区</text><text x="132" y="190" text-anchor="middle">A1～A15</text><text x="132" y="235" text-anchor="middle">D0～D15</text>'+
'<rect x="725" y="15" width="355" height="135"/><text x="902" y="52" text-anchor="middle" class="b">低字节片 62256</text><text x="902" y="90" text-anchor="middle">D0～D7　 BLE 使能</text><text x="902" y="126" text-anchor="middle" class="small">保存偶地址字节</text>'+
'<rect x="725" y="185" width="355" height="135"/><text x="902" y="222" text-anchor="middle" class="b">高字节片 62256</text><text x="902" y="260" text-anchor="middle">D8～D15　BHE 使能</text><text x="902" y="296" text-anchor="middle" class="small">保存奇地址字节</text>'+
'<path d="M255 95H725" marker-end="url(#arrow)"/><text x="490" y="80" text-anchor="middle">系统 A1 → 芯片 A0，依次连接</text>'+
'<path d="M255 245H500V202H725" marker-end="url(#arrow)"/><text x="485" y="280" text-anchor="middle" class="small">两片共同组成 32K × 16 位</text>'+
'<path d="M500 95V202"/><text x="485" y="158" text-anchor="middle" class="small">mCS0 → CS</text><text x="485" y="188" text-anchor="middle" class="small">MEMR / MEMW → RD / WR</text></svg>';
const flow='<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="540">'+common+
'<rect x="300" y="5" width="500" height="50" rx="16"/><text x="550" y="39" text-anchor="middle">开始 设置 DS＝ES＝8000H</text>'+
'<rect x="300" y="75" width="500" height="50"/><text x="550" y="109" text-anchor="middle">源区按字写入 0000H～000FH</text>'+
'<rect x="300" y="145" width="500" height="50"/><text x="550" y="179" text-anchor="middle">设置 CX SI DI 调用 Move</text>'+
'<rect x="300" y="215" width="500" height="50"/><text x="550" y="249" text-anchor="middle">重置 CX SI DI 执行 CLD</text>'+
'<rect x="300" y="285" width="500" height="50"/><text x="550" y="319" text-anchor="middle">REPE CMPSW 逐字比较</text>'+
'<polygon points="550,355 750,405 550,455 350,405"/><text x="550" y="414" text-anchor="middle">是否发现不相等</text>'+
'<rect x="100" y="480" width="350" height="50" rx="12"/><text x="275" y="514" text-anchor="middle">是 进入 ERROR 自循环</text>'+
'<rect x="650" y="480" width="350" height="50" rx="12"/><text x="825" y="514" text-anchor="middle">否 进入 TRUE 自循环</text>'+
'<path d="M550 55V75M550 125V145M550 195V215M550 265V285M550 335V355" marker-end="url(#arrow)"/>'+
'<path d="M350 405H275V480" marker-end="url(#arrow)"/><path d="M750 405H825V480" marker-end="url(#arrow)"/></svg>';
(async()=>{for(const [name,svg]of [['circuit',circuit],['flow',flow]]){fs.writeFileSync(base+name+'.svg',svg);await sharp(Buffer.from(svg)).png().toFile(base+name+'.png')}process.stdout.write('Two report diagrams rendered.');})().catch(e=>{process.stderr.write(String(e));process.exitCode=1});

