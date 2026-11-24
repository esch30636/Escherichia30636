import importlib.util
from pathlib import Path
from pypdf import PdfReader
S=Path(r'C:/Users/taiya/.codex/plugins/cache/openai-primary-runtime/documents/26.1015.12040/skills/documents')
spec=importlib.util.spec_from_file_location('renderer',S/'render_docx.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.convert_to_pdf=lambda *args,**kwargs:(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/final_report_v1.pdf','Native Word PDF export')
paths=r.rasterize(r'D:/Legion/Downloads/实验2 静态存贮器16位读写 最终实验报告.docx',r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/final_report_render_v1',140,False,False)
print('PAGES',len(paths))
for i,p in enumerate(PdfReader(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/final_report_v1.pdf').pages):
 t=p.extract_text() or '';print(i+1,len(t),'START',t[:80].replace('\n',' | '),'END',t[-100:].replace('\n',' | '))
