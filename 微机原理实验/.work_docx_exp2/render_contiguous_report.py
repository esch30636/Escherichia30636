import importlib.util
from pathlib import Path
from pypdf import PdfReader
S=Path(r'C:/Users/taiya/.codex/plugins/cache/openai-primary-runtime/documents/26.1015.12040/skills/documents')
spec=importlib.util.spec_from_file_location('renderer',S/'render_docx.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.convert_to_pdf=lambda *args,**kwargs:(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/report_contiguous_bytes.pdf','Native Word PDF export')
pages=r.rasterize(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/report_contiguous_bytes.docx',r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/report_contiguous_render',140,False,False)
print('PAGES',len(pages))
for i,p in enumerate(PdfReader(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/report_contiguous_bytes.pdf').pages):
 t=p.extract_text() or '';print(i+1,len(t),t[-120:].replace('\n',' | '))
