import importlib.util
from pathlib import Path
from pypdf import PdfReader
skill=Path(r'C:/Users/taiya/.codex/plugins/cache/openai-primary-runtime/documents/26.1015.12040/skills/documents')
spec=importlib.util.spec_from_file_location('renderer',skill/'render_docx.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.convert_to_pdf=lambda *args,**kwargs:(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/no_tables_v2.pdf','Native Microsoft Word PDF export')
pages=r.rasterize(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/report_no_tables_review.docx',r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/no_tables_render_v2',140,False,False)
print('Rendered',len(pages),'pages')
for i,p in enumerate(PdfReader(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/no_tables_v2.pdf').pages):
 t=p.extract_text() or '';print('PAGE',i+1,'chars',len(t),'START',t[:130].replace('\n',' | '),'END',t[-130:].replace('\n',' | '))
