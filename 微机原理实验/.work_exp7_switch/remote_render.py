from pathlib import Path
import sys, time, json, subprocess, hashlib
import pythoncom
from win32com.client import DispatchEx
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent
POPLER = Path(r'C:\Users\legion\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin')

def render(stem):
    started = time.perf_counter()
    src = ROOT / (stem + '.docx')
    out = ROOT / (stem + '_render')
    out.mkdir(exist_ok=True)
    pythoncom.CoInitialize()
    word = DispatchEx('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    word.Options.UpdateLinksAtOpen = False
    doc = word.Documents.Open(str(src), ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False, Visible=False)
    doc.Repaginate()
    pages = doc.ComputeStatistics(2)
    pdf = out / (stem + '.pdf')
    doc.ExportAsFixedFormat(str(pdf), 17, OpenAfterExport=False)
    doc.Close(False)
    word.Quit()
    pythoncom.CoUninitialize()
    subprocess.run([str(POPLER / 'pdftoppm.exe'), '-r', '120', '-png', str(pdf), str(out / 'page')], check=True, capture_output=True)
    info = {'source': src.name, 'pages': pages, 'seconds': round(time.perf_counter()-started, 2), 'method': 'Word read-only PDF export and Poppler 120dpi; no Computer Use', 'sha256': hashlib.sha256(src.read_bytes()).hexdigest()}
    (out/'render.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(info),flush=True)
    if stem == 'report' and (ROOT/'template_render').exists():
        a = Image.open(sorted((ROOT/'template_render').glob('page-*.png'))[0]).convert('RGB')
        b = Image.open(sorted(out.glob('page-*.png'))[0]).convert('RGB')
        same = a.size == b.size and ImageChops.difference(a,b).getbbox() is None
        (out/'cover-comparison.json').write_text(json.dumps({'cover_pixel_identical':same,'reference_size':a.size,'output_size':b.size},indent=2),encoding='utf-8')
        print('cover_pixel_identical',same,flush=True)

if __name__ == '__main__':
    render(sys.argv[1])
