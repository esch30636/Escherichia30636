"""把传感技术文件夹下的三份 Markdown 转成 A4 PDF。

链路：pandoc（Markdown -> HTML，图片与样式内嵌）-> 本地 MathJax 渲染公式
-> Playwright Chromium 打印 PDF。不依赖网络。
"""
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
PANDOC = r"D:\Applications\Anaconda3\Library\bin\pandoc"
MATHJAX = os.path.join(BASE, "mathjax-tex-svg.js")
CSS = os.path.join(BASE, "style.css")

FILES = [
    "2025年回忆版-参考答案.md",
    "模拟题A-真题同构卷.md",
    "模拟题B-轮换押题卷.md",
]

MATJAX_CONFIG = """
window.MathJax = {
  tex: {
    inlineMath: [['\\\\(', '\\\\)']],
    displayMath: [['\\\\[', '\\\\]']]
  },
  svg: { fontCache: 'global', scale: 1.0 },
  options: {
    enableMenu: false,
    skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']
  },
  startup: { typeset: true }
};
"""


def md_to_html(md_name):
    """pandoc: md -> 自包含 HTML（图片、CSS 已内嵌）"""
    src = os.path.join(ROOT, md_name)
    out = subprocess.run(
        [
            PANDOC,
            "-f", "markdown+tex_math_dollars+pipe_tables",
            "-t", "html5",
            "--mathjax=__INLINE__",
            "--standalone",
            "--embed-resources",
            f"--resource-path={ROOT}",
            f"--css={CSS}",
            src,
        ],
        capture_output=True,
        check=True,
    )
    html = out.stdout.decode("utf-8")

    # 移除 pandoc 自带的 MathJax 外链（下面改为内联，避免 file:// 的脚本限制）
    html = re.sub(
        r'<script src="__INLINE__"[^>]*>\s*</script>\s*', "", html
    )

    # 去掉紧挨着 <h1> 的分隔线：h1 本身已经强制分页，避免出现空白页
    html = re.sub(r"(?:<hr\s*/?>\s*)+(?=<h1)", "", html)
    # 连续分隔线合并为一条
    html = re.sub(r"(?:<hr\s*/?>\s*){2,}", "<hr />\n", html)

    # 注入本地 MathJax（内联，避免 file:// 下的脚本加载限制）
    with open(MATHJAX, encoding="utf-8") as f:
        mj = f.read()
    inject = (
        "<script>" + MATJAX_CONFIG + "</script>\n"
        "<script>" + mj + "</script>\n"
    )
    html = html.replace("</head>", inject + "</head>", 1)
    return html


def build(page_file, html, pdf_path):
    page_file.write_text(html, encoding="utf-8")
    page = page_file
    return page


def main():
    from playwright.sync_api import sync_playwright

    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        for name in FILES:
            stem = os.path.splitext(name)[0]
            html = md_to_html(name)
            tmp_html = os.path.join(BASE, f"{stem}.html")
            with open(tmp_html, "w", encoding="utf-8") as f:
                f.write(html)

            page.goto("file:///" + tmp_html.replace("\\", "/"))
            page.wait_for_load_state("load")
            # 等 MathJax 完成排版
            page.wait_for_function(
                "() => window.MathJax && window.MathJax.startup && "
                "window.MathJax.startup.promise",
                timeout=60000,
            )
            page.evaluate(
                "() => MathJax.startup.promise.then(() => "
                "MathJax.typesetPromise ? MathJax.typesetPromise() : null)"
            )
            page.wait_for_timeout(1500)

            # 公式错误检查
            errs = page.evaluate(
                """() => {
                    const bad = document.querySelectorAll('mjx-merror, [data-mjx-error]');
                    return Array.from(bad).slice(0, 8).map(
                        e => (e.getAttribute('data-mjx-error') || e.textContent || '').slice(0, 120)
                    );
                }"""
            )
            n_math = page.evaluate(
                "() => document.querySelectorAll('mjx-container').length"
            )

            pdf_path = os.path.join(ROOT, stem + ".pdf")
            page.pdf(
                path=pdf_path,
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template="<div></div>",
                footer_template=(
                    '<div style="width:100%;font-size:8pt;color:#666;'
                    'font-family:Segoe UI, sans-serif;padding:0 15mm;'
                    'display:flex;justify-content:space-between;align-items:center;">'
                    f'<span>{stem}</span>'
                    '<span><span class="pageNumber"></span> / '
                    '<span class="totalPages"></span></span>'
                    "</div>"
                ),
                margin={
                    "top": "16mm",
                    "bottom": "16mm",
                    "left": "15mm",
                    "right": "15mm",
                },
            )
            size = os.path.getsize(pdf_path) / 1024
            results.append((stem, n_math, len(errs), size, errs))
            print(
                f"[ok] {stem}: math={n_math} errors={len(errs)} "
                f"size={size:.0f}KB"
            )
            for e in errs:
                print("     !", e)

        browser.close()

    return 0 if all(r[2] == 0 for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
