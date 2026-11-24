from pathlib import Path
from pypdf import PdfReader
from docx import Document
root=Path.cwd(); out=root/'.work_read'
for f in sorted(root.rglob('*')):
    if '.work_read' in f.parts or '补丁' in f.parts or not f.is_file(): continue
    name='_'.join(f.relative_to(root).parts)
    if f.suffix.lower()=='.pdf':
        r=PdfReader(f); texts=[]
        for i,p in enumerate(r.pages): texts.append(f'\n\n===== PDF PAGE {i+1} =====\n'+(p.extract_text() or ''))
        (out/(name+'.txt')).write_text(''.join(texts),encoding='utf-8')
        print(name, 'pages=',len(r.pages),'chars=',sum(map(len,texts)))
    elif f.suffix.lower()=='.docx':
        d=Document(f); lines=[p.text for p in d.paragraphs]
        for table in d.tables:
            lines.extend(' | '.join(c.text for c in row.cells) for row in table.rows)
        (out/(name+'.txt')).write_text('\n'.join(lines),encoding='utf-8')
        print(name,'chars=',sum(map(len,lines)))
