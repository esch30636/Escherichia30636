# handoff.md

## 目标

- 输入：`D:\Escherichia30636\计算机网络\题目汇总\计算机网络-全部习题与答案(1).doc`，共 65 题。
- 交付两份 PDF：纯题目版；逐题翻译与解析版（详细推导）。
- 排版要求：A4，空白尽可能小。

## 约束

- 默认简体中文，Windows 路径，文本文件 UTF-8（无 BOM）。
- 未经用户明确要求不执行 `git commit` / `git push`；破坏性操作先备份到 `D:\Agent\backup\`。
- 原构建依赖：`D:\Applications\Anaconda3\python.exe`、PyMuPDF、Edge headless（源码现状见“已知问题”）。

## 关键决定

- 纯题目版只含题干与配图，不含答案、翻译、考点。
- 解析版结构：英文题干 → 配图 → 【翻译】→【答案】→【解析】（考点/步骤/说明/易错）。
- HTML + CSS 经 Edge 打印 PDF；图片 base64 内嵌；Q24 波形用内联 SVG；`<!--FIG-->` 控制配图位置。
- 源答案修正：Q10(d) 用精确值、Q15=110、Q16=011/110、Q21 `S > (K−1)P/R`、Q26 `k−4..k−1`、Q46 50 Mbps；重复题 14/31、15/18、23/29 已标注。

## 现有成果

- `D:\Escherichia30636\计算机网络\题目汇总\计算机网络-题库-纯题目.pdf`：7 页，389,609 字节。
- `D:\Escherichia30636\计算机网络\题目汇总\计算机网络-题库-逐题翻译与解析.pdf`：22 页，1,137,032 字节。
- `D:\Escherichia30636\计算机网络\题目汇总\pdf\计算机网络-简答题精选-题干与解答.pdf`：3 页，216,356 字节（commit `2afb180` 新增，非本次构建产物）。
- git：HEAD `2afb180`；上述三份 PDF 均已跟踪，工作区无题库相关改动。
- 已核对：页数 7 / 22、65 条翻译、无溢出、页码存在；未做逐页人工校对。

## 未完成事项

- 无待办构建任务。
- 本会话后续为逐题答疑（Q14、Q20、Q35、Q36 等），未改动文件。

## 已知问题

- `_build\` 与 `_figs\` 已在 commit `2afb180` 中从工作区删除。需要重建时先从历史恢复：
  ```bash
  cd /d D:\Escherichia30636
  git checkout bfb89e0 -- "计算机网络/题目汇总/_build" "计算机网络/题目汇总/_figs"
  ```
  会带回构建脚本与 13 张配图；未获用户要求不要恢复或重建。
- 源 PDF 文本层中文损坏（U+FFFD），需用 `.doc`（Word COM，GBK 解码）或渲染页图。
- Read 工具不能直接渲染 PDF，需先用 PyMuPDF 转 PNG。
- 配图跨页会留白，需用 `<!--FIG-->` 或调小 `figw`。
- 重建命令（恢复源码后，会覆盖两份主 PDF）：
  ```bash
  cd /d D:\Escherichia30636\计算机网络\题目汇总
  D:\Applications\Anaconda3\python.exe _build\build.py
  ```
- `build.py` 含 `assert len(ITEMS) == 65`，增删题需同步修改。
