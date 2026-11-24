import importlib.util,sys
from pathlib import Path
skill=Path(r'C:/Users/taiya/.codex/plugins/cache/openai-primary-runtime/documents/26.1015.12040/skills/documents')
spec=importlib.util.spec_from_file_location('renderer',skill/'render_docx.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.convert_to_pdf=lambda *args,**kwargs:(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/reference.pdf','Native Microsoft Word PDF export')
print(r.rasterize(r'D:/Legion/Downloads/实验1 数据传送 预习实验报告.docx',r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2/reference-render',130,False,False))
