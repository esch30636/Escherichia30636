# -*- coding: utf-8 -*-
import base64
import os
import subprocess
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIGDIR = ROOT / "_figs"

sys.path.insert(0, str(HERE))
import data1
import data2
import data3

ITEMS = data1.ITEMS + data2.ITEMS + data3.ITEMS
assert len(ITEMS) == 65, len(ITEMS)


def img_uri(name):
    p = FIGDIR / name
    data = base64.b64encode(p.read_bytes()).decode()
    ext = "png" if p.suffix.lower() == ".png" else "jpeg"
    return "data:image/%s;base64,%s" % (ext, data)


def wave_svg(bits, scheme):
    bw = 38
    top, bot = 16, 58
    h = 76
    w = bw * len(bits) + 10

    def path_nrz():
        pts = []
        y = bot if bits[0] == "0" else top
        pts.append((0, y))
        for i, b in enumerate(bits):
            ny = bot if b == "0" else top
            if ny != y:
                pts.append((i * bw, y))
                pts.append((i * bw, ny))
                y = ny
            pts.append(((i + 1) * bw, y))
        return " ".join(("%d,%d" % p) for p in pts)

    def path_man():
        pts = []
        for i, b in enumerate(bits):
            if b == "0":
                y1, y2 = bot, top
            else:
                y1, y2 = top, bot
            pts += [(i * bw, y1), (i * bw + bw // 2, y1), (i * bw + bw // 2, y2), ((i + 1) * bw, y2)]
        return " ".join(("%d,%d" % p) for p in pts)

    def path_diff():
        pts = []
        y = top
        for i, b in enumerate(bits):
            if b == "0":
                y = bot if y == top else top
            pts.append((i * bw, y))
            y = bot if y == top else top
            pts += [(i * bw + bw // 2, pts[-1][1]), (i * bw + bw // 2, y), ((i + 1) * bw, y)]
        return " ".join(("%d,%d" % p) for p in pts)

    grid = []
    for i in range(len(bits) + 1):
        grid.append('<line x1="%d" y1="6" x2="%d" y2="66" stroke="#ddd" stroke-dasharray="2,2"/>' % (i * bw, i * bw))
    labels = "".join('<text x="%d" y="11" font-size="10" fill="#555" text-anchor="middle">%s</text>' % (i * bw + bw // 2, b) for i, b in enumerate(bits))
    paths = {"nrz": path_nrz, "man": path_man, "diff": path_diff}
    return (
        '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="100%%" height="100%%" fill="#fff"/>%s%s'
        '<polyline points="%s" fill="none" stroke="#1d4f7a" stroke-width="2.2" stroke-linejoin="round"/>'
        "</svg>"
    ) % (w, h, w, h, "".join(grid), labels, paths[scheme]())


def fig_html(item, analysis_mode):
    fig = item.get("fig")
    if not fig:
        return ""
    if fig == "WAVES":
        if not analysis_mode:
            return ""
        bits = "00110110"
        return (
            '<figure class="waves"><div class="wrow"><span class="wl">NRZ-L</span>%s</div>'
            '<div class="wrow"><span class="wl">曼彻斯特</span>%s</div>'
            '<div class="wrow"><span class="wl">差分曼彻斯特</span>%s</div>'
            '<figcaption>第 %d 题波形</figcaption></figure>'
        ) % (wave_svg(bits, "nrz"), wave_svg(bits, "man"), wave_svg(bits, "diff"), item["num"])
    w = item.get("figw", 58)
    return ('<figure><img style="max-width:%d%%" src="%s" alt="figure"/>'
            '<figcaption>第 %d 题图</figcaption></figure>') % (w, img_uri(fig), item["num"])


CSS = """
@page { size: A4; margin: 9mm 9mm 10mm 9mm; }
* { box-sizing: border-box; }
body { margin:0; font-family:"Cambria","Microsoft YaHei","SimSun",serif; font-size:9.4pt; line-height:1.36; color:#111; }
h1 { font-size:15pt; margin:0 0 1mm; text-align:center; letter-spacing:.4pt; color:#0e2a44; }
.sub { text-align:center; font-size:8.3pt; color:#666; margin:0 0 3mm; }
.q { margin:0 0 2.2mm; padding-bottom:1.4mm; border-bottom:.4pt dashed #ccc; }
.qh { font-weight:700; color:#0e2a44; margin-bottom:.7mm; font-size:9.6pt; }
.num { display:inline-block; min-width:7.5mm; color:#0b6b3a; }
.qnum { font-weight:700; color:#0b6b3a; margin-right:1.2mm; }
.topic { font-weight:400; color:#777; font-size:8.1pt; margin-left:1.2mm; }
.en p { margin:.3mm 0; }
figure { margin:1.1mm 0 .5mm; text-align:center; page-break-inside:avoid; }
figure img { max-width:58%; max-height:50mm; }
figcaption { font-size:7.6pt; color:#777; margin-top:.2mm; }
figure.waves { text-align:left; margin:.6mm 0; }
.wrow { display:flex; align-items:center; margin:.2mm 0; }
.wl { display:inline-block; width:24mm; font-size:8pt; color:#444; text-align:right; padding-right:2mm; }
.blk { margin:.8mm 0 0; }
.lbl { font-weight:700; color:#0b6b3a; }
.trans { color:#1b3f63; }
.ans { background:#f2f6fa; border-left:2.2pt solid #2b5c86; padding:.9mm 2mm; }
.ana p { margin:.55mm 0; }
.ana b { color:#0e2a44; }
.tbl { border-collapse:collapse; margin:.8mm 0; font-size:8.5pt; }
.tbl th,.tbl td { border:.4pt solid #999; padding:.5mm 1.6mm; text-align:center; }
sup, sub { line-height:0; }
.note { font-size:8.2pt; color:#555; text-align:center; margin:0 0 2.5mm; }
"""


def render(analysis_mode):
    title = "计算机网络题库 · 逐题翻译与解析" if analysis_mode else "计算机网络题库 · 纯题目"
    sub = "共 65 题　|　答案与解析以本题册为准" if analysis_mode else "共 65 题　|　本册只含题干与配图，答案与解析见另一册"
    out = []
    for it in ITEMS:
        part = ['<div class="q">']
        if analysis_mode:
            topic = '<span class="topic">%s</span>' % it.get("topic", "")
            part.append('<div class="qh"><span class="num">%d.</span>%s</div>' % (it["num"], topic))
        else:
            it = dict(it)
            it["en"] = '<span class="qnum">%d.</span> %s' % (it["num"], it["en"])
        fh = fig_html(it, analysis_mode)
        en = it["en"]
        if fh and "<!--FIG-->" in en:
            en = en.replace("<!--FIG-->", fh)
            fh = ""
        part.append('<div class="en">%s</div>' % en)
        if fh:
            part.append(fh)
        if analysis_mode:
            part.append('<div class="blk trans"><span class="lbl">【翻译】</span>%s</div>' % it["trans"])
            part.append('<div class="blk ans"><span class="lbl">【答案】</span>%s</div>' % it["ans"])
            part.append('<div class="blk ana"><span class="lbl">【解析】</span>%s</div>' % it["ana"])
        part.append("</div>")
        out.append("".join(part))
    tail = ""
    if analysis_mode:
        tail = ('<div class="note">注：第 21、26、46 题原答案存在笔误或前后不一致，解析中已标注并给出正确结果；'
                '第 14/31、15/18、23/29 题为重复题，已分别标注。</div>')
    html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>%s</title><style>%s</style></head><body>
<h1>%s</h1><div class="sub">%s</div>
%s
%s
</body></html>""" % (title, CSS, title, sub, "\n".join(out), tail)
    return html


def print_pdf(html_path, pdf_path):
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    cmd = [
        edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        "--virtual-time-budget=15000", "--print-to-pdf=%s" % pdf_path,
        Path(html_path).as_uri(),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=180)
    if not os.path.exists(pdf_path):
        print(r.stdout)
        print(r.stderr)
        raise SystemExit("PDF generation failed")


def add_page_numbers(pdf_path):
    doc = fitz.open(pdf_path)
    n = doc.page_count
    for i, page in enumerate(doc):
        text = "%d / %d" % (i + 1, n)
        w = page.rect.width
        page.insert_text((w / 2 - 9, page.rect.height - 12), text, fontsize=7.5, color=(0.45, 0.45, 0.45))
    doc.saveIncr()
    doc.close()
    return n


def main():
    for name, analysis in [("questions", False), ("analysis", True)]:
        hp = HERE / (name + ".html")
        pp = HERE / (name + ".pdf")
        hp.write_text(render(analysis), encoding="utf-8")
        print_pdf(hp, pp)
        n = add_page_numbers(pp)
        print(name, "pages:", n, "size:", os.path.getsize(pp) // 1024, "KB")

    q_out = ROOT / "计算机网络-题库-纯题目.pdf"
    a_out = ROOT / "计算机网络-题库-逐题翻译与解析.pdf"
    for src, dst in [(HERE / "questions.pdf", q_out), (HERE / "analysis.pdf", a_out)]:
        dst.write_bytes(src.read_bytes())
        print("written", dst, os.path.getsize(dst) // 1024, "KB")


if __name__ == "__main__":
    main()
