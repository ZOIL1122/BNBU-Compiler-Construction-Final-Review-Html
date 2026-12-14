# -*- coding: utf-8 -*-
"""
COMP3173 编译原理课程复习 HTML 统一模板渲染器
排版风格、配色系统与交互功能（主题切换、本页全文搜索、Word 风格五色重点涂色笔、
右侧可拖拽原版 PPT 对照分屏、图片灯箱、KaTeX 公式与离线回退）均参照《机器人导论》复习大全。
"""

from __future__ import annotations
import html
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

COURSE_NAV = [
    {
        "id": "index",
        "badge": "总目录",
        "title": "课程总览与知识依赖图",
        "file": "index.html",
        "source": "全课程 13 讲 + 补充材料",
        "pages": 435,
    },
    {"id": "lec01", "badge": "L01", "title": "编译器概论与工作阶段", "file": "Lec01_Introduction.html", "source": "Lec01 Introduction.pptx", "pages": 41},
    {"id": "lec02", "badge": "L02", "title": "词法分析：正则表达式与正则定义", "file": "Lec02_Regular_Expression.html", "source": "Lec02 Lexical Analysis - Regular Expression.pptx", "pages": 33},
    {"id": "lec03", "badge": "L03", "title": "词法分析：有限自动机与扫描器实现", "file": "Lec03_Finite_Automata.html", "source": "Lec03 Lexical Analysis - Finite Automata.pptx", "pages": 40},
    {"id": "lec04", "badge": "L04", "title": "语法分析：上下文无关文法与 PDA", "file": "Lec04_Context_Free_Grammar.html", "source": "Lec04 Syntax Analysis - Context-free.pptx", "pages": 25},
    {"id": "lec05", "badge": "L05", "title": "自顶向下分析：递归下降、左因子与消左递归", "file": "Lec05_Top_Down_Parsing.html", "source": "Lec05 Syntax Analysis - Top-Down Parsing.pptx", "pages": 29},
    {"id": "lec06", "badge": "L06", "title": "非递归预测分析：FIRST、FOLLOW 与 LL(1) 表", "file": "Lec06_Nonrecursive_Predictive_Parser.html", "source": "Lec06 Syntax Analysis - Nonrecursive Parser.pptx", "pages": 60},
    {"id": "lec07", "badge": "L07", "title": "自底向上分析与 LR 分析算法", "file": "Lec07_Bottom_Up_Parsing.html", "source": "Lec07 Syntax Analysis - Bottom-Up Parsing.pptx", "pages": 26},
    {"id": "lec08", "badge": "L08", "title": "SLR(1) 分析表构造与项目集 DFA", "file": "Lec08_SLR_Parser_Construction.html", "source": "Lec08 Syntax Analysis - SLR Parser Construction.pptx", "pages": 24},
    {"id": "lec09", "badge": "L09", "title": "其他自底向上分析：LR(0)、LR(1) 与 LALR(1)", "file": "Lec09_Other_Bottom_Up_Parsing.html", "source": "Lec09 Syntax Analysis - Other Bottom-Up Parsing.pptx", "pages": 11},
    {"id": "lec10", "badge": "L10", "title": "语义分析：语法制导翻译 (SDT/SDD)", "file": "Lec10_Syntax_Directed_Translation.html", "source": "Lec10 Semantic Analysis - Syntax-Directed Translation.pptx", "pages": 28},
    {"id": "lec11", "badge": "L11", "title": "语义分析：类型系统与类型检查 (Part 1)", "file": "Lec11_Type_System_Part1.html", "source": "Lec11 Semantic Analysis - Type System Part 1.pptx", "pages": 29},
    {"id": "lec12", "badge": "L12", "title": "语义分析：布尔、语句、函数类型检查 (Part 2)", "file": "Lec12_Type_System_Part2.html", "source": "Lec12 Semantic Analysis - Type System Part 2.pptx + Type Checking Example 2.pptx", "pages": 57},
    {"id": "lec13", "badge": "L13", "title": "中间代码生成（三地址码）与代码优化", "file": "Lec13_Intermediate_Code_Generation.html", "source": "Lec13 Intermediate Code Generation  Code Optimization.pptx", "pages": 32},
]


def tex_inline(tex: str) -> str:
    """生成行内数学公式容器（优先 KaTeX，断网自动回退）。"""
    return f'<span class="math-inline" data-tex="{html.escape(tex, quote=True)}">{html.escape(tex)}</span>'


def tex_display(tex: str) -> str:
    """生成块级数学公式容器（优先 KaTeX，断网自动回退）。"""
    return f'<div class="math-display" data-tex="{html.escape(tex, quote=True)}">{html.escape(tex)}</div>'


def apply_tex_markers(raw_html: str) -> str:
    """将 raw 字符串中的 [[M: ...]] 与 [[D: ...]] 标记替换为 KaTeX/回退公式 HTML，避免 f-string 花括号冲突。"""
    out = re.sub(r'\[\[D:\s*(.*?)\s*\]\]', lambda m: tex_display(m.group(1)), raw_html, flags=re.S)
    out = re.sub(r'\[\[M:\s*(.*?)\s*\]\]', lambda m: tex_inline(m.group(1)), out, flags=re.S)
    return out


def alert_box(kind: str, title: str, body_html: str) -> str:
    """生成 GitHub 风格提示框（note / tip / important / warning / caution）。"""
    return (
        f'<blockquote class="gh-alert-{kind}">'
        f'<div class="gh-alert-title">{title}</div>'
        f'{body_html}'
        f'</blockquote>'
    )


def code_block(lang_label: str, code_text: str) -> str:
    """生成深色代码/伪代码块，附一键复制按钮。"""
    return (
        f'<div class="code-wrap">'
        f'<div class="code-head"><span>{html.escape(lang_label)}</span>'
        f'<button type="button" class="copy-btn" onclick="copyCode(this)">复制代码</button></div>'
        f'<pre class="code-pre"><code>{html.escape(code_text.strip())}</code></pre>'
        f'</div>'
    )


def ppt_btn(deck_tag: str, slide_num: int, label: Optional[str] = None) -> str:
    """生成跳转至右侧原版 PPT 指定页码的快捷按钮。"""
    txt = label or f"📄 对照原版 PPT 第 {slide_num} 页"
    return (
        f'<button type="button" class="chap-ppt-btn" '
        f'onclick="openPptAt(\'{html.escape(deck_tag)}\', {slide_num})">{html.escape(txt)}</button>'
    )


def km_flow(steps: List[Tuple[str, str]]) -> str:
    """生成原模板风格的 .km-flow 知识流卡片链。"""
    cards = []
    for idx, (title, sub) in enumerate(steps, 1):
        if idx > 1:
            cards.append('<div class="km-arrow">→</div>')
        cards.append(
            f'<div class="km-card">'
            f'<div class="km-badge">{idx}</div>'
            f'<div><div class="km-title">{title}</div><div class="km-sub">{sub}</div></div>'
            f'</div>'
        )
    return f'<div class="km-flow">{"".join(cards)}</div>'


def answer_details(body_html: str, summary: str = "点击展开完整答案、逐步推导与检查点") -> str:
    """生成题答分离的折叠答案框（打印 PDF 时自动全部展开）。"""
    return (
        f'<details class="answer-box">'
        f'<summary>{html.escape(summary)}</summary>'
        f'<div class="answer-body">{body_html}</div>'
        f'</details>'
    )


def svg_figure(svg_inner: str, caption: str, width: int = 760, height: int = 320, viewbox: Optional[str] = None) -> str:
    """将内联 SVG 包装为自适应明暗主题且可点击放大的图示卡片。"""
    vb = viewbox or f"0 0 {width} {height}"
    svg_tag = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" '
        f'class="inline-svg" role="img" aria-label="{html.escape(caption, quote=True)}">'
        f'{svg_inner}</svg>'
    )
    return (
        f'<figure class="doc-figure">'
        f'<div class="svg-canvas">{svg_tag}</div>'
        f'<figcaption>{caption}</figcaption>'
        f'</figure>'
    )


def extract_subtoc(body_html: str) -> List[Dict[str, object]]:
    """从主体 HTML 中提取所有带 id 的 h2 / h3 标题以生成右侧小节导航。"""
    items: List[Dict[str, object]] = []
    pattern = re.compile(r'<h([23])\s+[^>]*id="([^"]+)"[^>]*>(.*?)</h\1>', re.S)
    for m in pattern.finditer(body_html):
        level = int(m.group(1))
        hid = m.group(2)
        raw_title = re.sub(r'<[^>]+>', '', m.group(3))
        clean_title = html.unescape(re.sub(r'\s+', ' ', raw_title)).strip()
        items.append({"id": hid, "level": level, "text": clean_title})
    return items


def build_ppt_decks_dict(decks: List[Dict[str, object]]) -> Dict[str, Dict[str, object]]:
    """构造传入前端 JS 的 PPT_DECKS 字典。"""
    out: Dict[str, Dict[str, object]] = {}
    for d in decks:
        tag = str(d["tag"])
        count = int(d["count"])
        slides = [f"images/Slides/{tag}/slide_{i:02d}.jpg" for i in range(1, count + 1)]
        out[tag] = {
            "id": tag,
            "label": str(d["label"]),
            "slides": slides,
        }
    return out


BASE_CSS = r"""
    :root {
      --bg: #f8fafc;
      --surface: #ffffff;
      --surface-2: #f1f5f9;
      --border: #e2e8f0;
      --text: #0f172a;
      --text-2: #334155;
      --muted: #64748b;
      --primary: #1d4ed8;
      --primary-soft: #eff6ff;
      --primary-border: #bfdbfe;
      --code-bg: #0f172a;
      --code-fg: #e2e8f0;
      --inline-code-bg: #f1f5f9;
      --inline-code-fg: #b91c1c;
      --shadow: 0 1px 3px rgba(15, 23, 42, .06), 0 1px 2px rgba(15, 23, 42, .04);
      --radius: 10px;
    }
    [data-theme="dark"] {
      --bg: #0b1120;
      --surface: #111827;
      --surface-2: #1e293b;
      --border: #263248;
      --text: #f1f5f9;
      --text-2: #cbd5e1;
      --muted: #94a3b8;
      --primary: #60a5fa;
      --primary-soft: rgba(59, 130, 246, .15);
      --primary-border: rgba(96, 165, 250, .35);
      --code-bg: #090d16;
      --code-fg: #e2e8f0;
      --inline-code-bg: #1e293b;
      --inline-code-fg: #fca5a5;
      --shadow: 0 2px 8px rgba(0, 0, 0, .35);
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      font-family: "Microsoft YaHei", "PingFang SC", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.75;
      font-size: 15px;
    }

    /* Top Header */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 50;
      height: 58px;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 0 16px;
      box-shadow: var(--shadow);
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }
    .brand-title {
      font-weight: 800;
      font-size: 15.5px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      color: var(--text);
      text-decoration: none;
    }
    .brand-title:hover { color: var(--primary); }
    .brand-sub {
      font-size: 11.5px;
      color: var(--muted);
      background: var(--surface-2);
      padding: 2px 9px;
      border-radius: 999px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 340px;
    }
    .top-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }
    .search-box {
      position: relative;
      width: 240px;
    }
    .search-box input {
      width: 100%;
      padding: 7px 12px 7px 32px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 13px;
      outline: none;
      transition: border-color .15s, background .15s;
    }
    .search-box input:focus {
      border-color: var(--primary);
      background: var(--surface);
    }
    .search-ico {
      position: absolute;
      left: 10px;
      top: 50%;
      transform: translateY(-50%);
      font-size: 13px;
      color: var(--muted);
      pointer-events: none;
    }
    .search-dropdown {
      position: absolute;
      top: calc(100% + 6px);
      right: 0;
      width: 440px;
      max-width: 92vw;
      max-height: 440px;
      overflow-y: auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      box-shadow: 0 12px 32px rgba(15, 23, 42, .22);
      display: none;
      z-index: 100;
    }
    .search-dropdown.open { display: block; }
    .search-hit {
      display: block;
      width: 100%;
      text-align: left;
      background: transparent;
      border: none;
      border-bottom: 1px solid var(--border);
      padding: 10px 12px;
      cursor: pointer;
      color: var(--text);
    }
    .search-hit:hover { background: var(--primary-soft); }
    .search-hit-sec {
      font-size: 11px;
      font-weight: 700;
      color: var(--primary);
      margin-bottom: 3px;
    }
    .search-hit-snip {
      font-size: 12.5px;
      color: var(--text-2);
      line-height: 1.45;
    }
    .search-hit mark {
      background: #fef08a;
      color: #713f12;
      padding: 0 2px;
      border-radius: 3px;
    }
    .tb-btn {
      padding: 6px 11px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-2);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      transition: all .15s;
    }
    .tb-btn:hover {
      border-color: var(--primary);
      color: var(--primary);
      background: var(--primary-soft);
    }
    .tb-btn.active {
      background: var(--primary);
      border-color: var(--primary);
      color: #ffffff;
    }

    /* Layout Shell */
    .shell {
      display: grid;
      grid-template-columns: 285px minmax(0, 1fr) 235px;
      min-height: calc(100vh - 58px);
    }
    .sidebar {
      position: sticky;
      top: 58px;
      height: calc(100vh - 58px);
      overflow-y: auto;
      background: var(--surface);
      border-right: 1px solid var(--border);
      padding: 14px 10px 28px;
    }
    .nav-group { margin-bottom: 16px; }
    .nav-group-title {
      font-size: 11.5px;
      font-weight: 800;
      color: var(--muted);
      padding: 4px 10px 6px;
      letter-spacing: .02em;
    }
    .nav-item {
      width: 100%;
      display: flex;
      align-items: flex-start;
      gap: 8px;
      text-align: left;
      text-decoration: none;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 8px;
      padding: 7px 9px;
      margin-bottom: 3px;
      cursor: pointer;
      color: var(--text-2);
      font-size: 12.8px;
      line-height: 1.38;
      transition: all .12s;
    }
    .nav-item:hover {
      background: var(--surface-2);
      color: var(--text);
    }
    .nav-item.active {
      background: var(--primary-soft);
      border-color: var(--primary-border);
      color: var(--primary);
      font-weight: 700;
    }
    .nav-badge {
      flex-shrink: 0;
      font-size: 10.5px;
      font-weight: 800;
      padding: 1px 6px;
      border-radius: 5px;
      margin-top: 1px;
    }
    .nav-badge-summary { background: #fef3c7; color: #92400e; }
    .nav-badge-lectures { background: #dbeafe; color: #1e40af; }
    [data-theme="dark"] .nav-badge-summary { background: rgba(245, 158, 11, .2); color: #fcd34d; }
    [data-theme="dark"] .nav-badge-lectures { background: rgba(59, 130, 246, .22); color: #93c5fd; }

    /* Right Mini-TOC */
    .subtoc {
      position: sticky;
      top: 58px;
      height: calc(100vh - 58px);
      overflow-y: auto;
      padding: 18px 14px 28px;
      border-left: 1px solid var(--border);
      background: var(--bg);
    }
    .subtoc-title {
      font-size: 11.5px;
      font-weight: 800;
      color: var(--muted);
      margin-bottom: 10px;
      text-transform: uppercase;
    }
    .subtoc a {
      display: block;
      text-decoration: none;
      color: var(--muted);
      font-size: 12.2px;
      line-height: 1.45;
      padding: 4px 6px;
      border-radius: 6px;
      margin-bottom: 2px;
      border-left: 2px solid transparent;
    }
    .subtoc a.lvl-3 { padding-left: 16px; font-size: 11.7px; }
    .subtoc a:hover {
      color: var(--primary);
      background: var(--primary-soft);
      border-left-color: var(--primary);
    }

    /* Main Content Area */
    .main {
      padding: 26px 32px 64px;
      max-width: 980px;
      width: 100%;
      margin: 0 auto;
      min-width: 0;
    }
    .chapter-sec {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 28px 34px 30px;
      box-shadow: var(--shadow);
    }
    .chap-meta {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 14px;
      padding-bottom: 10px;
      border-bottom: 1px dashed var(--border);
    }
    .chap-meta-left {
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
      flex-wrap: wrap;
    }
    .chap-badge {
      font-size: 12px;
      font-weight: 800;
      padding: 3px 10px;
      border-radius: 999px;
    }
    .chap-badge-summary { background: #fef3c7; color: #92400e; }
    .chap-badge-lectures { background: #dbeafe; color: #1e40af; }
    [data-theme="dark"] .chap-badge-summary { background: rgba(245, 158, 11, .2); color: #fcd34d; }
    [data-theme="dark"] .chap-badge-lectures { background: rgba(59, 130, 246, .22); color: #93c5fd; }
    .chap-file { font-size: 12px; color: var(--muted); font-family: Consolas, monospace; }

    /* Prose Typography */
    .prose h1 {
      font-size: 24px;
      line-height: 1.35;
      margin: 0 0 16px;
      padding-bottom: 10px;
      border-bottom: 2px solid var(--primary-border);
      color: var(--text);
    }
    .prose h2 {
      font-size: 19px;
      margin: 30px 0 12px;
      padding: 7px 12px;
      border-left: 4px solid var(--primary);
      background: var(--primary-soft);
      border-radius: 0 8px 8px 0;
      color: var(--text);
      scroll-margin-top: 72px;
    }
    .prose h3 {
      font-size: 16.5px;
      margin: 22px 0 10px;
      color: var(--primary);
      scroll-margin-top: 72px;
    }
    .prose h4 {
      font-size: 15px;
      margin: 18px 0 8px;
      color: var(--text);
    }
    .prose h5 {
      font-size: 14.2px;
      margin: 14px 0 6px;
      color: var(--text-2);
    }
    .prose p { margin: 0 0 11px; color: var(--text-2); }
    .prose ul, .prose ol { margin: 6px 0 12px; padding-left: 24px; color: var(--text-2); }
    .prose li { margin-bottom: 5px; }
    .prose strong { color: var(--text); }
    .prose hr { border: none; border-top: 1px solid var(--border); margin: 24px 0; }
    .prose code {
      font-family: "JetBrains Mono", Consolas, "Cascadia Code", monospace;
      font-size: 0.89em;
      background: var(--inline-code-bg);
      color: var(--inline-code-fg);
      padding: 1.5px 5px;
      border-radius: 4px;
    }
    .prose a { color: var(--primary); text-decoration: none; font-weight: 600; }
    .prose a:hover { text-decoration: underline; }

    /* Step Cards / Concept Layout */
    .concept-card {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
      margin: 14px 0 18px;
      background: var(--surface);
    }
    .source-tag {
      display: inline-block;
      font-size: 11.5px;
      font-weight: 700;
      color: var(--muted);
      background: var(--surface-2);
      border: 1px solid var(--border);
      padding: 2px 9px;
      border-radius: 999px;
      margin: 2px 6px 8px 0;
    }
    .supp-tag {
      display: inline-block;
      font-size: 11.5px;
      font-weight: 700;
      color: #6d28d9;
      background: #f5f3ff;
      border: 1px solid #ddd6fe;
      padding: 2px 9px;
      border-radius: 999px;
      margin: 2px 6px 8px 0;
    }
    [data-theme="dark"] .supp-tag {
      color: #c4b5fd;
      background: rgba(124, 58, 237, .18);
      border-color: rgba(167, 139, 250, .35);
    }

    /* Blockquotes & GitHub Alerts */
    .prose blockquote {
      margin: 14px 0;
      padding: 11px 16px;
      border-left: 4px solid var(--primary);
      background: var(--surface-2);
      border-radius: 0 8px 8px 0;
      color: var(--text-2);
    }
    .prose blockquote p:last-child { margin-bottom: 0; }
    .gh-alert-title { font-weight: 800; font-size: 13.5px; margin-bottom: 6px; }
    .gh-alert-warning { border-left-color: #d97706 !important; background: #fffbeb !important; }
    .gh-alert-warning .gh-alert-title { color: #b45309; }
    .gh-alert-caution { border-left-color: #dc2626 !important; background: #fef2f2 !important; }
    .gh-alert-caution .gh-alert-title { color: #b91c1c; }
    .gh-alert-important { border-left-color: #7c3aed !important; background: #f5f3ff !important; }
    .gh-alert-important .gh-alert-title { color: #6d28d9; }
    .gh-alert-tip { border-left-color: #16a34a !important; background: #f0fdf4 !important; }
    .gh-alert-tip .gh-alert-title { color: #15803d; }
    .gh-alert-note { border-left-color: #2563eb !important; background: #eff6ff !important; }
    .gh-alert-note .gh-alert-title { color: #1d4ed8; }
    [data-theme="dark"] .gh-alert-warning { background: rgba(217, 119, 6, .14) !important; }
    [data-theme="dark"] .gh-alert-caution { background: rgba(220, 38, 38, .14) !important; }
    [data-theme="dark"] .gh-alert-important { background: rgba(124, 58, 237, .14) !important; }
    [data-theme="dark"] .gh-alert-tip { background: rgba(22, 163, 74, .14) !important; }
    [data-theme="dark"] .gh-alert-note { background: rgba(37, 99, 235, .14) !important; }

    /* Tables */
    .table-wrap {
      overflow-x: auto;
      margin: 14px 0 18px;
      border: 1px solid var(--border);
      border-radius: 10px;
    }
    .prose table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13.5px;
      line-height: 1.55;
    }
    .prose th {
      background: var(--surface-2);
      color: var(--text);
      font-weight: 700;
      text-align: left;
      padding: 9px 12px;
      border-bottom: 2px solid var(--border);
      white-space: nowrap;
    }
    .prose td {
      padding: 8px 12px;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
      color: var(--text-2);
    }
    .prose tr:last-child td { border-bottom: none; }
    .prose tbody tr:hover { background: var(--primary-soft); }
    .conflict-cell { background: #fef2f2; color: #b91c1c; font-weight: 700; }
    [data-theme="dark"] .conflict-cell { background: rgba(220, 38, 38, .22); color: #fca5a5; }

    /* Code Blocks */
    .code-wrap {
      margin: 14px 0 16px;
      border-radius: 10px;
      overflow: hidden;
      border: 1px solid #1e293b;
      background: var(--code-bg);
    }
    .code-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 6px 12px;
      background: #1e293b;
      color: #cbd5e1;
      font-size: 11.5px;
      font-weight: 700;
    }
    .copy-btn {
      background: rgba(255, 255, 255, .1);
      color: #e2e8f0;
      border: 1px solid rgba(255, 255, 255, .2);
      border-radius: 5px;
      padding: 2px 9px;
      font-size: 11.5px;
      cursor: pointer;
    }
    .copy-btn:hover { background: rgba(255, 255, 255, .22); }
    .code-pre {
      margin: 0;
      padding: 13px 15px;
      overflow-x: auto;
      font-family: "JetBrains Mono", Consolas, monospace;
      font-size: 13px;
      line-height: 1.62;
      color: var(--code-fg);
    }
    .code-pre code {
      background: transparent;
      color: inherit;
      padding: 0;
      font-size: inherit;
    }

    /* Knowledge Map Native Flow */
    .km-flow {
      display: flex;
      flex-wrap: wrap;
      align-items: stretch;
      gap: 8px;
      margin: 16px 0 18px;
      padding: 14px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 10px;
    }
    .km-card {
      flex: 1 1 155px;
      display: flex;
      gap: 8px;
      background: var(--surface);
      border: 1px solid var(--primary-border);
      border-radius: 8px;
      padding: 9px 10px;
      box-shadow: var(--shadow);
    }
    .km-badge {
      flex-shrink: 0;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      background: var(--primary);
      color: #fff;
      font-size: 11.5px;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .km-title { font-size: 12.5px; font-weight: 800; color: var(--text); line-height: 1.35; }
    .km-sub { font-size: 11.5px; color: var(--muted); line-height: 1.35; margin-top: 2px; }
    .km-arrow {
      display: flex;
      align-items: center;
      font-size: 16px;
      font-weight: 900;
      color: var(--primary);
    }

    /* Answer Details (题答分离) */
    details.answer-box {
      border: 1px solid var(--primary-border);
      background: var(--surface-2);
      border-radius: 10px;
      margin: 10px 0 18px;
      overflow: hidden;
    }
    details.answer-box > summary {
      padding: 10px 14px;
      cursor: pointer;
      font-weight: 700;
      font-size: 13.5px;
      color: var(--primary);
      background: var(--primary-soft);
      list-style: none;
      display: flex;
      align-items: center;
      gap: 8px;
      user-select: none;
    }
    details.answer-box > summary::-webkit-details-marker { display: none; }
    details.answer-box > summary::before {
      content: "▶";
      font-size: 11px;
      transition: transform .15s;
    }
    details.answer-box[open] > summary::before {
      transform: rotate(90deg);
    }
    details.answer-box[open] > summary {
      border-bottom: 1px solid var(--primary-border);
    }
    .answer-body {
      padding: 14px 16px;
      background: var(--surface);
      color: var(--text-2);
    }

    /* Figures & Inline SVG */
    .doc-figure {
      margin: 16px 0 18px;
      padding: 12px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 10px;
      text-align: center;
      break-inside: avoid;
    }
    .svg-canvas {
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px;
      overflow-x: auto;
    }
    .inline-svg {
      max-width: 100%;
      height: auto;
      display: block;
      margin: 0 auto;
    }
    .zoomable-img {
      max-width: 100%;
      height: auto;
      border-radius: 6px;
      background: #ffffff;
      cursor: zoom-in;
      box-shadow: 0 1px 4px rgba(15, 23, 42, .08);
      transition: transform .15s;
    }
    .zoomable-img:hover { transform: scale(1.006); }
    .doc-figure figcaption {
      margin-top: 8px;
      font-size: 12.5px;
      color: var(--muted);
      line-height: 1.45;
    }

    /* Math Styling */
    .math-display {
      overflow-x: auto;
      margin: 12px 0;
      padding: 10px 14px;
      background: var(--surface-2);
      border-radius: 8px;
      text-align: center;
      font-size: 15.5px;
    }
    .math-inline { font-size: 1.02em; }
    .math-fallback .mfrac {
      display: inline-flex;
      flex-direction: column;
      align-items: center;
      vertical-align: middle;
      margin: 0 3px;
      font-size: 0.9em;
    }
    .math-fallback .mnum { border-bottom: 1px solid currentColor; padding: 0 4px; line-height: 1.25; }
    .math-fallback .mden { padding: 0 4px; line-height: 1.25; }

    /* Chapter Pager */
    .chap-pager {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-top: 28px;
      padding-top: 16px;
      border-top: 1px solid var(--border);
      flex-wrap: wrap;
    }
    .pager-spacer { flex: 1; }
    .pager-btn {
      display: inline-block;
      text-decoration: none;
      padding: 9px 14px;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
    }
    .pager-btn:hover {
      border-color: var(--primary);
      color: var(--primary);
      background: var(--primary-soft);
    }

    /* Index Grid Cards */
    .lec-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 14px;
      margin: 16px 0 22px;
    }
    .lec-card {
      display: flex;
      flex-direction: column;
      gap: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
      box-shadow: var(--shadow);
      text-decoration: none;
      transition: border-color .15s, transform .12s;
    }
    .lec-card:hover {
      border-color: var(--primary);
      transform: translateY(-2px);
      text-decoration: none;
    }
    .lec-card-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 12px;
      font-weight: 800;
      color: var(--primary);
    }
    .lec-card-title {
      font-size: 15px;
      font-weight: 800;
      color: var(--text);
      line-height: 1.38;
    }
    .lec-card-desc {
      font-size: 12.5px;
      color: var(--text-2);
      line-height: 1.5;
    }
    .lec-card-foot {
      margin-top: auto;
      font-size: 11.5px;
      color: var(--muted);
    }

    /* Lightbox Modal */
    .lightbox {
      position: fixed;
      inset: 0;
      z-index: 200;
      background: rgba(2, 6, 23, .88);
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .lightbox.open { display: flex; }
    .lightbox img {
      max-width: 95vw;
      max-height: 84vh;
      background: #ffffff;
      border-radius: 8px;
      box-shadow: 0 18px 48px rgba(0, 0, 0, .55);
      cursor: zoom-out;
    }
    .lightbox-cap {
      color: #e2e8f0;
      font-size: 13.5px;
      margin-top: 12px;
      max-width: 90vw;
      text-align: center;
    }
    .lightbox-close {
      position: fixed;
      top: 16px;
      right: 22px;
      background: rgba(255, 255, 255, .15);
      color: #ffffff;
      border: 1px solid rgba(255, 255, 255, .3);
      border-radius: 8px;
      padding: 6px 14px;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
    }
    .search-flash { animation: flashBg 2.2s ease; }
    @keyframes flashBg {
      0%, 25% { background: #fef08a; color: #111827; }
      100% { background: transparent; }
    }

    /* Word-Style Highlighter Marks */
    .hl-mark {
      padding: 1px 4px;
      border-radius: 4px;
      cursor: pointer;
      box-decoration-break: clone;
      -webkit-box-decoration-break: clone;
      transition: filter .12s, outline-color .12s;
    }
    .hl-mark:hover {
      filter: brightness(1.08);
      outline: 2px solid rgba(15, 23, 42, .35);
    }
    [data-theme="dark"] .hl-mark:hover {
      outline: 2px solid rgba(255, 255, 255, .45);
    }
    .hl-mark.hl-green, .hl-mark.hl-green * { background: #15803d !important; color: #ffffff !important; font-weight: 600; }
    [data-theme="dark"] .hl-mark.hl-green, [data-theme="dark"] .hl-mark.hl-green * { background: #166534 !important; color: #f8fafc !important; }
    .hl-mark.hl-teal, .hl-mark.hl-teal * { background: #0f766e !important; color: #ffffff !important; font-weight: 600; }
    .hl-mark.hl-red, .hl-mark.hl-red * { background: #b91c1c !important; color: #ffffff !important; font-weight: 600; }
    .hl-mark.hl-purple, .hl-mark.hl-purple * { background: #6d28d9 !important; color: #ffffff !important; font-weight: 600; }
    .hl-mark.hl-yellow, .hl-mark.hl-yellow * { background: #fde047 !important; color: #0f172a !important; }
    .prose code .hl-mark { padding: 0 3px; border-radius: 3px; }

    /* Floating Word-Style Selection Toolbar */
    .hl-toolbar {
      position: fixed;
      z-index: 160;
      display: none;
      align-items: center;
      gap: 6px;
      padding: 6px 10px;
      background: #0f172a;
      color: #f8fafc;
      border: 1px solid #334155;
      border-radius: 999px;
      box-shadow: 0 10px 28px rgba(2, 6, 23, .38);
      transform: translate(-50%, -100%);
      white-space: nowrap;
      user-select: none;
    }
    .hl-toolbar.open { display: flex; }
    .hl-toolbar-sep { width: 1px; height: 18px; background: #334155; margin: 0 2px; }
    .hl-swatch {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 4px 9px;
      border-radius: 999px;
      border: 1.5px solid rgba(255, 255, 255, .28);
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
      color: #ffffff;
      transition: transform .1s, border-color .1s;
    }
    .hl-swatch:hover { transform: scale(1.06); border-color: #ffffff; }
    .hl-sw-green { background: #15803d; }
    .hl-sw-teal { background: #0f766e; }
    .hl-sw-red { background: #b91c1c; }
    .hl-sw-purple { background: #6d28d9; }
    .hl-sw-yellow { background: #fde047; color: #0f172a; }
    .hl-sw-erase { background: rgba(255, 255, 255, .12); color: #e2e8f0; border-color: rgba(255, 255, 255, .2); }
    .hl-sw-erase:hover { background: #dc2626; color: #ffffff; }

    /* Highlights Drawer Panel */
    .hl-drawer {
      position: fixed;
      top: 58px;
      right: 0;
      width: 360px;
      max-width: 92vw;
      height: calc(100vh - 58px);
      z-index: 140;
      background: var(--surface);
      border-left: 1px solid var(--border);
      box-shadow: -8px 0 32px rgba(2, 6, 23, .22);
      display: flex;
      flex-direction: column;
      transform: translateX(105%);
      transition: transform .22s ease;
    }
    .hl-drawer.open { transform: translateX(0); }
    .hl-drawer-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
      font-weight: 800;
      font-size: 14px;
    }
    .hl-drawer-body {
      flex: 1;
      overflow-y: auto;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .hl-drawer-foot {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      padding: 10px 12px;
      border-top: 1px solid var(--border);
      background: var(--surface-2);
    }
    .hl-card {
      flex-shrink: 0;
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 9px 11px;
      background: var(--surface-2);
      cursor: pointer;
      transition: border-color .12s;
    }
    .hl-card:hover { border-color: var(--primary); }
    .hl-card-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      margin-bottom: 5px;
      font-size: 11px;
      font-weight: 700;
      color: var(--muted);
    }
    .hl-dot {
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      margin-right: 5px;
      vertical-align: middle;
    }
    .hl-card-txt { font-size: 12.8px; color: var(--text); line-height: 1.48; word-break: break-word; }
    .hl-del-btn { background: transparent; border: none; color: var(--muted); cursor: pointer; font-size: 14px; font-weight: 800; padding: 0 4px; border-radius: 4px; }
    .hl-del-btn:hover { background: #fee2e2; color: #b91c1c; }

    /* Side-by-Side Continuous Original PPT Pane */
    .chap-ppt-btn {
      padding: 3px 10px;
      border-radius: 999px;
      border: 1px solid var(--primary-border);
      background: var(--primary-soft);
      color: var(--primary);
      font-size: 11.5px;
      font-weight: 700;
      cursor: pointer;
      white-space: nowrap;
      transition: all .14s;
      margin: 2px 4px;
    }
    .chap-ppt-btn:hover { background: var(--primary); color: #ffffff; }
    .tb-btn-ppt { border-color: #15803d; color: #15803d; background: rgba(21, 128, 61, .08); }
    [data-theme="dark"] .tb-btn-ppt { border-color: #4ade80; color: #4ade80; background: rgba(74, 222, 128, .12); }
    .tb-btn-ppt:hover, .tb-btn-ppt.active { background: #15803d; border-color: #15803d; color: #ffffff; }

    .ppt-resizer {
      display: none;
      width: 6px;
      cursor: col-resize;
      background: var(--border);
      position: sticky;
      top: 58px;
      height: calc(100vh - 58px);
      z-index: 30;
      transition: background .15s;
    }
    .ppt-resizer:hover, .ppt-resizer.dragging { background: var(--primary); }
    .ppt-pane {
      display: none;
      flex-direction: column;
      position: sticky;
      top: 58px;
      height: calc(100vh - 58px);
      background: var(--surface-2);
      border-left: 1px solid var(--border);
      min-width: 0;
      overflow: hidden;
    }
    .ppt-head {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 9px 12px;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      flex-shrink: 0;
      flex-wrap: wrap;
    }
    .ppt-select {
      flex: 1 1 180px;
      min-width: 0;
      padding: 5px 8px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 12.5px;
      font-weight: 700;
      outline: none;
      cursor: pointer;
    }
    .ppt-select:focus { border-color: var(--primary); }
    .ppt-jump-wrap { display: flex; align-items: center; gap: 4px; font-size: 12px; color: var(--muted); white-space: nowrap; }
    .ppt-jump-input {
      width: 48px;
      padding: 4px 6px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 12px;
      font-weight: 700;
      text-align: center;
      outline: none;
    }
    .ppt-jump-input:focus { border-color: var(--primary); }
    .ppt-scroll { position: relative; flex: 1; min-height: 0; overflow-y: auto; padding: 14px 14px 56px; display: block; }
    .ppt-slide-card {
      display: block;
      width: 100%;
      margin-bottom: 16px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      box-shadow: var(--shadow);
      scroll-margin-top: 12px;
    }
    .ppt-slide-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 6px 12px;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      border-radius: 10px 10px 0 0;
      font-size: 11.5px;
      font-weight: 700;
      color: var(--muted);
    }
    .ppt-slide-num { color: var(--primary); font-weight: 800; }
    .ppt-slide-img {
      display: block;
      width: 100%;
      height: auto;
      background: #ffffff;
      border-radius: 0 0 10px 10px;
      box-shadow: none;
    }

    /* Split-Screen & Desktop Collapsible Sidebar States */
    [data-sb="hidden"] .shell { grid-template-columns: 0px minmax(0, 1fr) 235px; }
    [data-sb="hidden"] .sidebar { width: 0; padding: 0; border-right: none; overflow: hidden; }
    [data-ppt="open"] .subtoc { display: none !important; }
    [data-ppt="open"] .shell { grid-template-columns: 225px minmax(320px, 1fr) 6px var(--ppt-w, 46vw); }
    [data-ppt="open"][data-sb="hidden"] .shell { grid-template-columns: 0px minmax(320px, 1fr) 6px var(--ppt-w, 49vw); }
    [data-ppt="open"] .ppt-resizer { display: block; }
    [data-ppt="open"] .ppt-pane { display: flex; }
    [data-ppt="open"] .main { max-width: none; padding: 20px 22px 64px; }
    [data-ppt="open"] .chapter-sec { padding: 22px 24px 26px; }

    /* Responsive */
    #sidebar-toggle { display: inline-block; }
    @media (max-width: 1220px) {
      .shell { grid-template-columns: 260px minmax(0, 1fr); }
      [data-sb="hidden"] .shell { grid-template-columns: 0px minmax(0, 1fr); }
      .subtoc { display: none; }
      [data-ppt="open"] .shell { grid-template-columns: 215px minmax(280px, 1fr) 6px var(--ppt-w, 46vw); }
      [data-ppt="open"][data-sb="hidden"] .shell { grid-template-columns: 0px minmax(280px, 1fr) 6px var(--ppt-w, 49vw); }
    }
    @media (max-width: 860px) {
      .brand-sub { display: none; }
      .search-box { width: 150px; }
      .shell, [data-ppt="open"] .shell, [data-sb="hidden"] .shell, [data-ppt="open"][data-sb="hidden"] .shell { grid-template-columns: 1fr; }
      .sidebar {
        position: fixed;
        left: 0;
        top: 58px;
        width: 285px;
        z-index: 80;
        transform: translateX(-100%);
        transition: transform .2s;
        box-shadow: 4px 0 24px rgba(0, 0, 0, .2);
      }
      .sidebar.open { transform: translateX(0); width: 285px; padding: 14px 10px 28px; border-right: 1px solid var(--border); }
      .ppt-resizer { display: none !important; }
      [data-ppt="open"] .ppt-pane {
        position: fixed;
        right: 0;
        top: 58px;
        width: 92vw;
        z-index: 95;
        box-shadow: -8px 0 32px rgba(0, 0, 0, .3);
      }
      .main { padding: 14px 12px 48px; }
      .chapter-sec { padding: 18px 16px; }
    }

    /* Print / Export PDF */
    @media print {
      .topbar, .sidebar, .subtoc, .chap-pager, .copy-btn, .lightbox, .hl-toolbar, .hl-drawer, .ppt-pane, .ppt-resizer, .chap-ppt-btn { display: none !important; }
      .hl-mark { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
      .shell { display: block; }
      .main { max-width: none; padding: 0; }
      .chapter-sec { box-shadow: none; border: none; padding: 0; }
      .doc-figure, .code-wrap, .table-wrap { break-inside: avoid; }
      details.answer-box > * { display: block !important; }
    }
"""


BASE_JS = r"""
    let pptOpen = false;
    let activePptDeck = DEFAULT_PPT_DECK;

    function syncPptButton() {
      const btn = document.getElementById('ppt-btn');
      if (!btn) return;
      const deck = PPT_DECKS[activePptDeck];
      if (deck && deck.slides) {
        btn.textContent = pptOpen ? `📊 关闭 PPT (${deck.slides.length}页)` : `📊 原版 PPT (${deck.slides.length}页)`;
      }
    }

    function renderPptDeck(deckId, slideNum) {
      const deck = PPT_DECKS[deckId] || PPT_DECKS[DEFAULT_PPT_DECK];
      if (!deck) return;
      activePptDeck = deck.id;
      const sel = document.getElementById('ppt-select');
      if (sel) sel.value = deck.id;
      const total = deck.slides.length;
      document.getElementById('ppt-total').textContent = String(total);
      const jumpInput = document.getElementById('ppt-jump');
      jumpInput.max = String(total);
      jumpInput.value = String(slideNum || 1);

      const container = document.getElementById('ppt-scroll');
      container.innerHTML = deck.slides.map((src, i) => {
        const num = i + 1;
        const cap = `${deck.label} — 第 ${num} / ${total} 页`;
        const loadAttr = num <= 8 ? 'loading="eager"' : 'loading="lazy"';
        return `<div class="ppt-slide-card" id="ppt-slide-${num}">` +
               `<div class="ppt-slide-bar"><span class="ppt-slide-num">第 ${num} / ${total} 页</span><span>点击图片全屏放大</span></div>` +
               `<img src="${src}" ${loadAttr} width="1280" height="720" class="zoomable-img ppt-slide-img" alt="${escapeHtml(cap)}" data-caption="${escapeHtml(cap)}" />` +
               `</div>`;
      }).join('');
      if (slideNum && slideNum > 1) {
        setTimeout(() => jumpPptSlide(slideNum), 60);
      } else {
        container.scrollTop = 0;
      }
      syncPptButton();
    }

    function findVisibleMainAnchor() {
      const main = document.querySelector('main.main');
      if (!main) return null;
      const topBarLimit = 68;
      const candidates = main.querySelectorAll('h1, h2, h3, h4, p, li, .concept-card, .table-wrap, .svg-card, pre, .gh-alert, details, .km-flow');
      let best = null;
      let bestDist = Infinity;
      for (const el of candidates) {
        if (el.offsetParent === null) continue;
        const rect = el.getBoundingClientRect();
        if (rect.height <= 0 || rect.bottom <= topBarLimit) continue;
        const dist = Math.abs(rect.top - topBarLimit);
        if (rect.top <= topBarLimit + 40 && rect.bottom > topBarLimit + 10) {
          return { el, top: rect.top };
        }
        if (dist < bestDist) {
          bestDist = dist;
          best = { el, top: rect.top };
        }
      }
      return best;
    }

    function preserveMainScroll(mutatorFn) {
      const savedScrollY = window.scrollY;
      const anchor = findVisibleMainAnchor();
      mutatorFn();
      void document.body.offsetHeight;
      if (savedScrollY <= 12) {
        window.scrollTo({ top: savedScrollY, behavior: 'instant' });
        return;
      }
      if (anchor && anchor.el && document.body.contains(anchor.el)) {
        const newTop = anchor.el.getBoundingClientRect().top;
        const delta = newTop - anchor.top;
        if (Math.abs(delta) > 1) {
          window.scrollBy({ top: delta, behavior: 'instant' });
        }
      }
    }

    function openPptAt(deckId, slideNum) {
      const targetDeck = (deckId && PPT_DECKS[deckId]) ? deckId : activePptDeck;
      const needRender = !pptOpen || activePptDeck !== targetDeck || document.getElementById('ppt-scroll').children.length === 0;
      preserveMainScroll(() => {
        pptOpen = true;
        document.documentElement.setAttribute('data-ppt', 'open');
        const btn = document.getElementById('ppt-btn');
        if (btn) btn.classList.add('active');
      });
      if (needRender) {
        renderPptDeck(targetDeck, slideNum || 1);
      } else if (slideNum) {
        jumpPptSlide(slideNum);
      }
      syncPptButton();
    }

    function closePptPane() {
      preserveMainScroll(() => {
        pptOpen = false;
        document.documentElement.setAttribute('data-ppt', 'closed');
        const btn = document.getElementById('ppt-btn');
        if (btn) btn.classList.remove('active');
      });
      syncPptButton();
    }

    function togglePptPane() {
      if (pptOpen) closePptPane();
      else openPptAt(activePptDeck, 1);
    }

    function selectPptDeck(deckId) {
      renderPptDeck(deckId, 1);
    }

    function jumpPptSlide(val) {
      const deck = PPT_DECKS[activePptDeck];
      if (!deck) return;
      const n = Math.max(1, Math.min(deck.slides.length, parseInt(val, 10) || 1));
      document.getElementById('ppt-jump').value = String(n);
      const scroller = document.getElementById('ppt-scroll');
      const card = document.getElementById(`ppt-slide-${n}`);
      if (card && scroller) {
        scroller.scrollTo({ top: Math.max(0, card.offsetTop - 10), behavior: 'smooth' });
      }
    }

    function initPptResizer() {
      const resizer = document.getElementById('ppt-resizer');
      if (!resizer) return;
      let dragging = false;
      resizer.addEventListener('mousedown', (e) => {
        dragging = true;
        resizer.classList.add('dragging');
        document.body.style.userSelect = 'none';
        document.body.style.cursor = 'col-resize';
        e.preventDefault();
      });
      document.addEventListener('mousemove', (e) => {
        if (!dragging) return;
        const w = Math.max(300, Math.min(window.innerWidth * 0.72, window.innerWidth - e.clientX));
        document.documentElement.style.setProperty('--ppt-w', `${Math.round(w)}px`);
      });
      document.addEventListener('mouseup', () => {
        if (!dragging) return;
        dragging = false;
        resizer.classList.remove('dragging');
        document.body.style.userSelect = '';
        document.body.style.cursor = '';
      });
    }

    function renderSubToc() {
      const box = document.getElementById('subtoc-links');
      if (!box) return;
      if (!SUBTOC_LIST.length) {
        box.innerHTML = '<div style="font-size:12px;color:var(--muted)">本页无次级目录</div>';
        return;
      }
      box.innerHTML = SUBTOC_LIST.map(it =>
        `<a href="#${it.id}" class="lvl-${it.level}">${escapeHtml(it.text)}</a>`
      ).join('');
    }

    function printPage() {
      document.querySelectorAll('details.answer-box').forEach(d => d.setAttribute('open', 'open'));
      window.print();
    }

    function toggleTheme() {
      const cur = document.documentElement.getAttribute('data-theme');
      const nxt = cur === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', nxt);
      document.getElementById('theme-btn').textContent = nxt === 'dark' ? '☀️ 浅色' : '🌙 深色';
      try { localStorage.setItem('cc_review_theme', nxt); } catch (e) {}
    }

    function toggleSidebar() {
      if (window.innerWidth <= 860) {
        document.getElementById('sidebar').classList.toggle('open');
      } else {
        preserveMainScroll(() => {
          const cur = document.documentElement.getAttribute('data-sb');
          document.documentElement.setAttribute('data-sb', cur === 'hidden' ? 'open' : 'hidden');
        });
      }
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    }

    function copyCode(btn) {
      const pre = btn.closest('.code-wrap').querySelector('pre');
      const txt = pre ? pre.innerText : '';
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(() => {
          const old = btn.textContent;
          btn.textContent = '已复制';
          setTimeout(() => btn.textContent = old, 1400);
        });
      }
    }

    function openLightbox(src, cap) {
      const lb = document.getElementById('lightbox');
      document.getElementById('lb-img').src = src;
      document.getElementById('lb-cap').textContent = cap || '';
      lb.classList.add('open');
    }
    function closeLightbox(ev) {
      if (!ev || ev.target.id === 'lightbox' || ev.target.id === 'lb-img' || ev.target.classList.contains('lightbox-close')) {
        document.getElementById('lightbox').classList.remove('open');
      }
    }

    document.addEventListener('click', (e) => {
      const img = e.target.closest('.zoomable-img');
      if (img) {
        openLightbox(img.getAttribute('src'), img.getAttribute('data-caption') || img.getAttribute('alt'));
        return;
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        closeLightbox();
        hideHlToolbar();
        document.getElementById('hl-drawer').classList.remove('open');
        document.getElementById('search-results').classList.remove('open');
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        document.getElementById('global-search').focus();
      }
      if (e.altKey && document.getElementById('hl-toolbar').classList.contains('open')) {
        const map = { '1': 'green', '2': 'teal', '3': 'red', '4': 'purple', '5': 'yellow' };
        if (map[e.key]) {
          e.preventDefault();
          applyHighlight(map[e.key]);
        }
      }
    });

    // ==================== Full-Page Instant Search ====================
    const searchInput = document.getElementById('global-search');
    const searchBox = document.getElementById('search-results');
    let searchIndex = null;

    function buildSearchIndex() {
      if (searchIndex) return searchIndex;
      searchIndex = [];
      const sec = document.querySelector('.chapter-sec');
      if (!sec) return searchIndex;
      let idx = 0;
      sec.querySelectorAll('h2, h3, h4, p, li, td, pre').forEach(node => {
        const txt = node.innerText.replace(/\s+/g, ' ').trim();
        if (txt.length < 2) return;
        if (!node.id) node.id = `sr-b${++idx}`;
        let heading = '本讲正文';
        const h2 = node.closest('.prose') ? null : null;
        searchIndex.push({ nodeId: node.id, text: txt, lower: txt.toLowerCase(), tag: node.tagName });
      });
      return searchIndex;
    }

    searchInput.addEventListener('input', () => {
      const q = searchInput.value.trim().toLowerCase();
      if (!q) {
        searchBox.classList.remove('open');
        searchBox.innerHTML = '';
        return;
      }
      const idx = buildSearchIndex();
      const hits = [];
      for (let i = 0; i < idx.length && hits.length < 30; i++) {
        const pos = idx[i].lower.indexOf(q);
        if (pos !== -1) hits.push({ item: idx[i], pos });
      }
      if (!hits.length) {
        searchBox.innerHTML = '<div style="padding:14px;font-size:13px;color:var(--muted);text-align:center">未找到匹配内容</div>';
        searchBox.classList.add('open');
        return;
      }
      const escRe = new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
      searchBox.innerHTML = hits.map(h => {
        const s = h.item.text;
        const st = Math.max(0, h.pos - 24);
        const en = Math.min(s.length, h.pos + q.length + 48);
        const rawSnip = (st > 0 ? '…' : '') + s.slice(st, en) + (en < s.length ? '…' : '');
        const safeSnip = escapeHtml(rawSnip).replace(escRe, m => `<mark>${m}</mark>`);
        return `<button type="button" class="search-hit" onclick="jumpHit('${h.item.nodeId}')">` +
               `<div class="search-hit-sec">${escapeHtml(PAGE_SHORT_TITLE)} · ${escapeHtml(h.item.tag)}</div>` +
               `<div class="search-hit-snip">${safeSnip}</div></button>`;
      }).join('');
      searchBox.classList.add('open');
    });

    function jumpHit(nodeId) {
      searchBox.classList.remove('open');
      const target = document.getElementById(nodeId);
      if (!target) return;
      const det = target.closest('details.answer-box');
      if (det) det.setAttribute('open', 'open');
      target.scrollIntoView({ behavior: 'smooth', block: 'center' });
      target.classList.add('search-flash');
      setTimeout(() => target.classList.remove('search-flash'), 2200);
    }

    document.addEventListener('click', (e) => {
      if (!e.target.closest('.search-box')) searchBox.classList.remove('open');
    });

    // ==================== KaTeX + Compiler Theory Offline Fallback ====================
    function fallbackTexToHtml(tex) {
      let s = escapeHtml(tex);
      const syms = [
        [/\\varepsilon/g, 'ε'], [/\\epsilon/g, 'ε'], [/\\emptyset/g, '∅'],
        [/\\times/g, '×'], [/\\cdot/g, '·'], [/\\bullet/g, '•'],
        [/\\approx/g, '≈'], [/\\pm/g, '±'],
        [/\\le(?![a-z])/g, '≤'], [/\\ge(?![a-z])/g, '≥'], [/\\neq/g, '≠'],
        [/\\cup/g, '∪'], [/\\cap/g, '∩'], [/\\setminus/g, '∖'],
        [/\\subseteq/g, '⊆'], [/\\subset/g, '⊂'], [/\\notin/g, '∉'], [/\\in(?![a-z])/g, '∈'],
        [/\\forall/g, '∀'], [/\\exists/g, '∃'], [/\\neg/g, '¬'], [/\\land/g, '∧'], [/\\lor/g, '∨'],
        [/\\vdash/g, '⊢'], [/\\models/g, '⊨'],
        [/\\implies/g, '⇒'], [/\\Rightarrow/g, '⇒'], [/\\iff/g, '⇔'], [/\\Leftrightarrow/g, '⇔'],
        [/\\to(?![a-z])/g, '→'], [/\\rightarrow/g, '→'], [/\\leftarrow/g, '←'],
        [/\\uparrow/g, '↑'], [/\\downarrow/g, '↓'],
        [/\\Sigma/g, 'Σ'], [/\\Gamma/g, 'Γ'], [/\\Delta/g, 'Δ'], [/\\delta/g, 'δ'],
        [/\\alpha/g, 'α'], [/\\beta/g, 'β'], [/\\gamma/g, 'γ'], [/\\lambda/g, 'λ'],
        [/\\mu/g, 'μ'], [/\\Omega/g, 'Ω'], [/\\pi/g, 'π'], [/\\theta/g, 'θ'], [/\\omega/g, 'ω'],
        [/\\mathcal\{P\}/g, '𝒫'], [/\\mathcal\{L\}/g, 'ℒ'],
        [/\\ldots/g, '…'], [/\\cdots/g, '⋯'], [/\\dots/g, '…'],
        [/\\mid/g, '|'], [/\\{/g, '{'], [/\\}/g, '}'],
        [/\\left/g, ''], [/\\right/g, ''],
        [/\\,|\\;|\\:|\\!/g, ' '], [/\\ /g, ' '],
      ];
      syms.forEach(([re, rep]) => { s = s.replace(re, rep); });
      s = s.replace(/\\(?:text|mathbf|mathrm|textbf|mathit|operatorname|mathsf)\{([^}]+)\}/g, '$1');
      s = s.replace(/\\overline\{([^}]+)\}/g, '<span style="text-decoration:overline">$1</span>');
      s = s.replace(/\\sqrt\{([^}]+)\}/g, '√($1)');
      for (let k = 0; k < 3; k++) {
        s = s.replace(/\\d?frac\{([^{}]+)\}\{([^{}]+)\}/g, '<span class="mfrac"><span class="mnum">$1</span><span class="mden">$2</span></span>');
      }
      s = s.replace(/\^\{([^}]+)\}/g, '<sup>$1</sup>').replace(/\^([0-9a-zA-Z*+′]+)/g, '<sup>$1</sup>');
      s = s.replace(/_\{([^}]+)\}/g, '<sub>$1</sub>').replace(/_([0-9a-zA-Z′]+)/g, '<sub>$1</sub>');
      s = s.replace(/\\/g, '');
      return s;
    }

    function renderAllMath() {
      const hasKatex = (typeof window.katex !== 'undefined' && typeof window.katex.render === 'function');
      document.querySelectorAll('.math-display, .math-inline').forEach(el => {
        const tex = el.getAttribute('data-tex');
        if (!tex) return;
        const isDisplay = el.classList.contains('math-display');
        if (hasKatex) {
          try {
            window.katex.render(tex, el, { displayMode: isDisplay, throwOnError: false });
            return;
          } catch (err) {}
        }
        el.classList.add('math-fallback');
        el.innerHTML = fallbackTexToHtml(tex);
      });
    }

    // ==================== Word-Style Highlighter Engine ====================
    const HL_STORAGE_KEY = 'cc_review_hl_' + PAGE_ID;
    const HL_COLOR_HEX = {
      green: '#15803d',
      teal: '#0f766e',
      red: '#b91c1c',
      purple: '#6d28d9',
      yellow: '#eab308'
    };
    let savedHighlights = [];
    let activeRange = null;
    let activeMarkId = null;

    function initHighlightBlocks() {
      const sec = document.querySelector('.chapter-sec');
      if (!sec) return;
      let idx = 0;
      sec.querySelectorAll('.prose h1, .prose h2, .prose h3, .prose h4, .prose h5, .prose p, .prose li, .prose td, .prose th, .prose figcaption').forEach(el => {
        el.setAttribute('data-hl-blk', `${PAGE_ID}-hb${++idx}`);
      });
    }

    function getHighlightableTextNodes(blk) {
      const nodes = [];
      const walker = document.createTreeWalker(blk, NodeFilter.SHOW_TEXT, {
        acceptNode(n) {
          if (!n.nodeValue) return NodeFilter.FILTER_REJECT;
          const p = n.parentElement;
          if (!p) return NodeFilter.FILTER_REJECT;
          if (p.closest('.katex-mathml, .code-head, .copy-btn, button, script, style')) return NodeFilter.FILTER_REJECT;
          if (p.closest('[data-hl-blk]') !== blk) return NodeFilter.FILTER_REJECT;
          return NodeFilter.FILTER_ACCEPT;
        }
      });
      let cur;
      while ((cur = walker.nextNode())) nodes.push(cur);
      return nodes;
    }

    function positionHlToolbar(rect) {
      const tb = document.getElementById('hl-toolbar');
      tb.classList.add('open');
      const halfW = Math.max(190, tb.offsetWidth / 2);
      const cx = Math.min(window.innerWidth - halfW - 10, Math.max(halfW + 10, rect.left + rect.width / 2));
      let top = rect.top - 10;
      if (top < 108) {
        tb.style.transform = 'translate(-50%, 0%)';
        top = rect.bottom + 10;
      } else {
        tb.style.transform = 'translate(-50%, -100%)';
      }
      tb.style.left = `${cx}px`;
      tb.style.top = `${top}px`;
    }

    function hideHlToolbar() {
      document.getElementById('hl-toolbar').classList.remove('open');
      activeRange = null;
      activeMarkId = null;
    }

    function unwrapMark(mark) {
      const parent = mark.parentNode;
      if (!parent) return;
      while (mark.firstChild) parent.insertBefore(mark.firstChild, mark);
      parent.removeChild(mark);
      parent.normalize();
    }

    function wrapTextNodeSlice(textNode, s, e, hlId, color) {
      if (s < 0) s = 0;
      if (e > textNode.nodeValue.length) e = textNode.nodeValue.length;
      if (s >= e) return null;
      let target = textNode;
      if (s > 0) {
        target = target.splitText(s);
        e -= s;
      }
      if (e < target.nodeValue.length) {
        target.splitText(e);
      }
      const p = target.parentNode;
      if (p && p.classList && p.classList.contains('hl-mark')) {
        if (target.previousSibling) {
          const beforeMark = p.cloneNode(false);
          while (p.firstChild && p.firstChild !== target) beforeMark.appendChild(p.firstChild);
          p.parentNode.insertBefore(beforeMark, p);
        }
        if (target.nextSibling) {
          const afterMark = p.cloneNode(false);
          while (target.nextSibling) afterMark.appendChild(target.nextSibling);
          p.parentNode.insertBefore(afterMark, p.nextSibling);
        }
        p.className = `hl-mark hl-${color}`;
        p.setAttribute('data-color', color);
        p.setAttribute('data-hl-id', hlId);
        return p;
      }
      const mark = document.createElement('mark');
      mark.className = `hl-mark hl-${color}`;
      mark.setAttribute('data-hl-id', hlId);
      mark.setAttribute('data-color', color);
      p.insertBefore(mark, target);
      mark.appendChild(target);
      return mark;
    }

    function saveHighlightsToDisk() {
      try { localStorage.setItem(HL_STORAGE_KEY, JSON.stringify(savedHighlights)); } catch (e) {}
      renderHlDrawer();
    }

    function applyHighlight(color) {
      if (activeMarkId) {
        document.querySelectorAll(`mark.hl-mark[data-hl-id="${activeMarkId}"]`).forEach(m => {
          m.className = `hl-mark hl-${color}`;
          m.setAttribute('data-color', color);
        });
        const rec = savedHighlights.find(h => h.id === activeMarkId);
        if (rec) rec.color = color;
        saveHighlightsToDisk();
        hideHlToolbar();
        return;
      }
      if (!activeRange) return;
      const prose = document.querySelector('.chapter-sec .prose');
      if (!prose) return;
      const slices = [];
      const walker = document.createTreeWalker(prose, NodeFilter.SHOW_TEXT, {
        acceptNode(n) {
          if (!n.nodeValue) return NodeFilter.FILTER_REJECT;
          const p = n.parentElement;
          if (!p || p.closest('.katex-mathml, .code-head, .copy-btn, button, script, style')) return NodeFilter.FILTER_REJECT;
          if (!activeRange.intersectsNode(n)) return NodeFilter.FILTER_REJECT;
          return NodeFilter.FILTER_ACCEPT;
        }
      });
      let n;
      while ((n = walker.nextNode())) {
        let s = (n === activeRange.startContainer) ? activeRange.startOffset : 0;
        let e = (n === activeRange.endContainer) ? activeRange.endOffset : n.nodeValue.length;
        if (s < e) {
          const blk = n.parentElement.closest('[data-hl-blk]');
          slices.push({ node: n, s, e, blk });
        }
      }
      if (!slices.length) { hideHlToolbar(); return; }

      const blkBounds = new Map();
      slices.forEach(sl => {
        if (!sl.blk) return;
        const blkId = sl.blk.getAttribute('data-hl-blk');
        const allNodes = getHighlightableTextNodes(sl.blk);
        let acc = 0;
        for (const tn of allNodes) {
          if (tn === sl.node) {
            const absS = acc + sl.s;
            const absE = acc + sl.e;
            const prev = blkBounds.get(blkId);
            if (!prev) blkBounds.set(blkId, { blk: sl.blk, blkId, start: absS, end: absE });
            else {
              prev.start = Math.min(prev.start, absS);
              prev.end = Math.max(prev.end, absE);
            }
            break;
          }
          acc += tn.nodeValue.length;
        }
      });

      const segs = [];
      blkBounds.forEach(info => {
        const fullTxt = getHighlightableTextNodes(info.blk).map(t => t.nodeValue).join('');
        const exact = fullTxt.slice(info.start, info.end);
        if (exact.trim()) segs.push({ blkId: info.blkId, start: info.start, end: info.end, exact });
      });

      const hlId = 'hl-' + Date.now() + '-' + Math.random().toString(36).slice(2, 6);
      const quoteText = slices.map(sl => sl.node.nodeValue.slice(sl.s, sl.e)).join('').replace(/\s+/g, ' ').trim();
      slices.forEach(sl => wrapTextNodeSlice(sl.node, sl.s, sl.e, hlId, color));

      if (quoteText) {
        savedHighlights.unshift({ id: hlId, secTitle: PAGE_SHORT_TITLE, color, text: quoteText.slice(0, 160), segs });
        saveHighlightsToDisk();
      }
      const sel = window.getSelection();
      if (sel) sel.removeAllRanges();
      hideHlToolbar();
    }

    function eraseHighlight() {
      if (activeMarkId) {
        removeHighlightById(activeMarkId);
        hideHlToolbar();
        return;
      }
      if (!activeRange) return;
      const toRemoveIds = new Set();
      document.querySelectorAll('mark.hl-mark').forEach(m => {
        try {
          if (activeRange.intersectsNode(m)) {
            const id = m.getAttribute('data-hl-id');
            if (id) toRemoveIds.add(id);
            unwrapMark(m);
          }
        } catch (err) {}
      });
      if (toRemoveIds.size) {
        savedHighlights = savedHighlights.filter(h => !toRemoveIds.has(h.id));
        saveHighlightsToDisk();
      }
      const sel = window.getSelection();
      if (sel) sel.removeAllRanges();
      hideHlToolbar();
    }

    function removeHighlightById(hlId) {
      document.querySelectorAll(`mark.hl-mark[data-hl-id="${hlId}"]`).forEach(m => unwrapMark(m));
      savedHighlights = savedHighlights.filter(h => h.id !== hlId);
      saveHighlightsToDisk();
    }

    function applySegmentToDom(seg, hlId, color) {
      const blk = document.querySelector(`[data-hl-blk="${seg.blkId}"]`);
      if (!blk) return;
      const nodes = getHighlightableTextNodes(blk);
      const fullTxt = nodes.map(t => t.nodeValue).join('');
      let start = seg.start;
      let end = seg.end;
      if (seg.exact && fullTxt.slice(start, end) !== seg.exact) {
        const found = fullTxt.indexOf(seg.exact);
        if (found === -1) return;
        start = found;
        end = found + seg.exact.length;
      }
      const targets = [];
      let acc = 0;
      for (const tn of nodes) {
        const len = tn.nodeValue.length;
        const ns = Math.max(start, acc);
        const ne = Math.min(end, acc + len);
        if (ns < ne) targets.push({ node: tn, s: ns - acc, e: ne - acc });
        acc += len;
      }
      targets.forEach(t => wrapTextNodeSlice(t.node, t.s, t.e, hlId, color));
    }

    function restoreAllHighlights() {
      try {
        const raw = localStorage.getItem(HL_STORAGE_KEY);
        if (!raw) { renderHlDrawer(); return; }
        const parsed = JSON.parse(raw);
        if (!Array.isArray(parsed)) return;
        savedHighlights = parsed;
        [...savedHighlights].reverse().forEach(h => {
          (h.segs || []).forEach(seg => applySegmentToDom(seg, h.id, h.color || 'green'));
        });
      } catch (e) {}
      renderHlDrawer();
    }

    function renderHlDrawer() {
      document.getElementById('hl-count').textContent = String(savedHighlights.length);
      const body = document.getElementById('hl-drawer-body');
      if (!savedHighlights.length) {
        body.innerHTML = '<div style="padding:20px 10px;text-align:center;font-size:13px;color:var(--muted);line-height:1.7">本讲还没有标记任何重点。<br/><strong>用法：</strong>在正文中用鼠标框选任意文字，松开后在弹出工具栏点击<strong>「深绿重点」</strong>（或其它颜色）即可涂色并自动保存！</div>';
        return;
      }
      body.innerHTML = savedHighlights.map(h => {
        const dotCol = HL_COLOR_HEX[h.color] || '#15803d';
        return `<div class="hl-card" onclick="jumpToHighlight('${h.id}')">` +
               `<div class="hl-card-top"><span><span class="hl-dot" style="background:${dotCol}"></span>${escapeHtml(h.secTitle || PAGE_SHORT_TITLE)}</span>` +
               `<button type="button" class="hl-del-btn" title="删除此条标记" onclick="event.stopPropagation();removeHighlightById('${h.id}')">×</button></div>` +
               `<div class="hl-card-txt">${escapeHtml(h.text)}</div></div>`;
      }).join('');
    }

    function toggleHlDrawer() {
      document.getElementById('hl-drawer').classList.toggle('open');
    }

    function jumpToHighlight(hlId) {
      const el = document.querySelector(`mark.hl-mark[data-hl-id="${hlId}"]`);
      if (el) {
        const det = el.closest('details.answer-box');
        if (det) det.setAttribute('open', 'open');
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        el.style.outline = '3px solid #f59e0b';
        setTimeout(() => { el.style.outline = ''; }, 1600);
      }
    }

    function exportHighlights() {
      const blob = new Blob([JSON.stringify(savedHighlights, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `CC_${PAGE_ID}_重点标记备份.json`;
      a.click();
      URL.revokeObjectURL(a.href);
    }

    function importHighlights(ev) {
      const file = ev.target.files && ev.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const arr = JSON.parse(String(reader.result || '[]'));
          if (!Array.isArray(arr)) return;
          document.querySelectorAll('mark.hl-mark').forEach(m => unwrapMark(m));
          savedHighlights = arr;
          [...savedHighlights].reverse().forEach(h => {
            (h.segs || []).forEach(seg => applySegmentToDom(seg, h.id, h.color || 'green'));
          });
          saveHighlightsToDisk();
        } catch (err) {
          alert('导入失败：JSON 文件格式不正确。');
        }
      };
      reader.readAsText(file);
      ev.target.value = '';
    }

    function clearAllHighlights() {
      if (!savedHighlights.length) return;
      if (!confirm(`确定清空本页全部 ${savedHighlights.length} 条重点标记吗？`)) return;
      document.querySelectorAll('mark.hl-mark').forEach(m => unwrapMark(m));
      savedHighlights = [];
      saveHighlightsToDisk();
    }

    document.addEventListener('mouseup', (e) => {
      if (e.target.closest('#hl-toolbar') || e.target.closest('#hl-drawer') || e.target.closest('.topbar')) return;
      setTimeout(() => {
        const sel = window.getSelection();
        if (sel && !sel.isCollapsed && sel.rangeCount > 0) {
          const range = sel.getRangeAt(0);
          const txt = sel.toString().trim();
          const stEl = range.startContainer.nodeType === 1 ? range.startContainer : range.startContainer.parentElement;
          const enEl = range.endContainer.nodeType === 1 ? range.endContainer : range.endContainer.parentElement;
          if (txt.length > 0 && stEl && enEl && stEl.closest('.prose') && enEl.closest('.prose')) {
            activeRange = range.cloneRange();
            activeMarkId = null;
            const rect = range.getBoundingClientRect();
            if (rect.width > 0 || rect.height > 0) {
              positionHlToolbar(rect);
              return;
            }
          }
        }
        const clickedMark = e.target.closest('mark.hl-mark');
        if (clickedMark) {
          activeMarkId = clickedMark.getAttribute('data-hl-id');
          activeRange = null;
          positionHlToolbar(clickedMark.getBoundingClientRect());
          return;
        }
        hideHlToolbar();
      }, 15);
    });

    window.addEventListener('scroll', () => {
      if (document.getElementById('hl-toolbar').classList.contains('open')) hideHlToolbar();
    }, { passive: true });

    window.addEventListener('DOMContentLoaded', () => {
      try {
        const saved = localStorage.getItem('cc_review_theme');
        if (saved === 'dark') {
          document.documentElement.setAttribute('data-theme', 'dark');
          document.getElementById('theme-btn').textContent = '☀️ 浅色';
        }
      } catch (e) {}
      initHighlightBlocks();
      initPptResizer();
      renderSubToc();
      syncPptButton();
      let tries = 0;
      const poll = setInterval(() => {
        tries++;
        if (typeof window.katex !== 'undefined' || tries >= 12) {
          clearInterval(poll);
          renderAllMath();
          restoreAllHighlights();
        }
      }, 100);
    });
"""


def render_page(
    *,
    page_id: str,
    badge: str,
    short_title: str,
    full_title: str,
    source_desc: str,
    body_html: str,
    ppt_decks: List[Dict[str, object]],
    prev_page: Optional[Tuple[str, str]] = None,
    next_page: Optional[Tuple[str, str]] = None,
    out_path: Path,
) -> None:
    """渲染单讲复习 HTML（或总目录页）并写入磁盘。"""
    body_html = apply_tex_markers(body_html)
    subtoc_list = extract_subtoc(body_html)
    decks_dict = build_ppt_decks_dict(ppt_decks)
    default_deck = str(ppt_decks[0]["tag"]) if ppt_decks else ""
    total_slides = sum(int(d["count"]) for d in ppt_decks)

    # 左侧全课程导航
    nav_index = COURSE_NAV[0]
    nav_lecs = COURSE_NAV[1:]

    def nav_link_html(item: Dict[str, object], is_summary: bool) -> str:
        active_cls = " active" if item["id"] == page_id else ""
        badge_cls = "nav-badge-summary" if is_summary else "nav-badge-lectures"
        return (
            f'<a class="nav-item{active_cls}" href="{html.escape(str(item["file"]))}">'
            f'<span class="nav-badge {badge_cls}">{html.escape(str(item["badge"]))}</span>'
            f'<span class="nav-text">{html.escape(str(item["title"]))}</span>'
            f'</a>'
        )

    sidebar_html = (
        '<div class="nav-group">\n'
        '  <div class="nav-group-title">一、总目录与知识路线</div>\n'
        f'  {nav_link_html(nav_index, True)}\n'
        '</div>\n'
        '<div class="nav-group">\n'
        '  <div class="nav-group-title">二、分讲精讲讲义（13 讲 · 435 页）</div>\n'
        + "\n  ".join(nav_link_html(it, False) for it in nav_lecs)
        + "\n</div>"
    )

    # 上下讲翻页栏
    pager_left = (
        f'<a class="pager-btn" href="{html.escape(prev_page[0])}">← 上一讲：{html.escape(prev_page[1])}</a>'
        if prev_page else ''
    )
    pager_right = (
        f'<a class="pager-btn pager-next" href="{html.escape(next_page[0])}">下一讲：{html.escape(next_page[1])} →</a>'
        if next_page else ''
    )
    pager_html = f'<div class="chap-pager">{pager_left}<div class="pager-spacer"></div>{pager_right}</div>'

    # 原版 PPT 选择器与顶栏按钮
    ppt_options = "".join(
        f'<option value="{html.escape(str(d["tag"]))}">{html.escape(str(d["label"]))}（{d["count"]} 页）</option>'
        for d in ppt_decks
    )
    ppt_top_btn = (
        f'<button type="button" id="ppt-btn" class="tb-btn tb-btn-ppt" '
        f'onclick="togglePptPane()" title="在右侧整页展开原版 PPT 对照复习">📊 原版 PPT ({total_slides}页)</button>'
        if ppt_decks else ''
    )

    badge_style = "chap-badge-summary" if page_id == "index" else "chap-badge-lectures"
    meta_ppt_btn = (
        ppt_btn(default_deck, 1, f"📊 分屏对照原版 PPT（共 {total_slides} 页）")
        if ppt_decks else ''
    )

    page_html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light" data-ppt="closed" data-sb="open">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(full_title)} · COMP3173 编译原理复习</title>
  <!-- Online KaTeX (auto-falls back cleanly offline via built-in JS formatter) -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <style>{BASE_CSS}
  </style>
</head>
<body>
  <!-- ==================== TOPBAR ==================== -->
  <header class="topbar">
    <div class="brand">
      <button type="button" id="sidebar-toggle" class="tb-btn" onclick="toggleSidebar()">☰ 目录</button>
      <a class="brand-title" href="index.html">COMP3173 编译原理</a>
      <span class="brand-sub">{html.escape(badge)} · {html.escape(short_title)}</span>
    </div>
    <div class="top-actions">
      <div class="search-box">
        <span class="search-ico">🔍</span>
        <input id="global-search" type="search" placeholder="本页搜索 (Ctrl+K)..." autocomplete="off" />
        <div id="search-results" class="search-dropdown"></div>
      </div>
      <button type="button" id="hl-drawer-btn" class="tb-btn" onclick="toggleHlDrawer()" title="查看、跳转或备份本页涂色重点">🖍️ 重点 (<span id="hl-count">0</span>)</button>
      <button type="button" class="tb-btn" onclick="printPage()" title="打印或另存为 PDF（自动展开答案）">打印/PDF</button>
      <button type="button" id="theme-btn" class="tb-btn" onclick="toggleTheme()">🌙 深色</button>
      {ppt_top_btn}
    </div>
  </header>

  <!-- ==================== MAIN 3-COLUMN SHELL ==================== -->
  <div class="shell">
    <!-- LEFT SIDEBAR: Course Navigation -->
    <aside id="sidebar" class="sidebar" aria-label="课程章节导航">
      {sidebar_html}
    </aside>

    <!-- CENTER CONTENT: Lecture Review Body -->
    <main class="main" id="main-content">
      <article class="chapter-sec" id="sec-{html.escape(page_id)}">
        <div class="chap-meta">
          <div class="chap-meta-left">
            <span class="chap-badge {badge_style}">{html.escape(badge)}</span>
            <span class="chap-file">{html.escape(source_desc)}</span>
          </div>
          {meta_ppt_btn}
        </div>
        <div class="prose">
          {body_html}
        </div>
        {pager_html}
      </article>
    </main>

    <!-- RIGHT MINI-TOC: Current Page Sections -->
    <aside class="subtoc" id="subtoc" aria-label="本讲小节导航">
      <div class="subtoc-title">本讲小节导航</div>
      <div id="subtoc-links"></div>
    </aside>

    <!-- RESIZER + ORIGINAL PPT SIDE PANE -->
    <div id="ppt-resizer" class="ppt-resizer" title="左右拖动调节原版 PPT 宽度"></div>
    <aside id="ppt-pane" class="ppt-pane" aria-label="原版 PPT 整页对照栏">
      <div class="ppt-head">
        <select id="ppt-select" class="ppt-select" onchange="selectPptDeck(this.value)" aria-label="选择原版 PPT 讲次">
          {ppt_options}
        </select>
        <div class="ppt-jump-wrap">
          <span>跳至第</span>
          <input id="ppt-jump" class="ppt-jump-input" type="number" min="1" value="1" onchange="jumpPptSlide(this.value)" onkeydown="if(event.key==='Enter')jumpPptSlide(this.value)" />
          <span>/ <span id="ppt-total">0</span> 页</span>
        </div>
        <button type="button" class="tb-btn" onclick="closePptPane()" title="关闭右侧原版 PPT">✕ 关闭</button>
      </div>
      <div id="ppt-scroll" class="ppt-scroll"></div>
    </aside>
  </div>

  <!-- ==================== FLOATING HIGHLIGHT TOOLBAR ==================== -->
  <div id="hl-toolbar" class="hl-toolbar" onmousedown="event.preventDefault()">
    <button type="button" class="hl-swatch hl-sw-green" onclick="applyHighlight('green')" title="主推深绿重点 (Alt+1)">深绿重点</button>
    <button type="button" class="hl-swatch hl-sw-teal" onclick="applyHighlight('teal')" title="深青考点 (Alt+2)">深青</button>
    <button type="button" class="hl-swatch hl-sw-red" onclick="applyHighlight('red')" title="深红必背 (Alt+3)">深红</button>
    <button type="button" class="hl-swatch hl-sw-purple" onclick="applyHighlight('purple')" title="深紫公式 (Alt+4)">深紫</button>
    <button type="button" class="hl-swatch hl-sw-yellow" onclick="applyHighlight('yellow')" title="经典明黄 (Alt+5)">明黄</button>
    <span class="hl-toolbar-sep"></span>
    <button type="button" class="hl-swatch hl-sw-erase" onclick="eraseHighlight()" title="清除选中或点击的重点标记">✕ 擦除</button>
  </div>

  <!-- ==================== HIGHLIGHTS DRAWER ==================== -->
  <aside id="hl-drawer" class="hl-drawer" aria-label="我的重点列表">
    <div class="hl-drawer-head">
      <span>🖍️ 本讲涂色重点（自动保存）</span>
      <button type="button" class="tb-btn" onclick="toggleHlDrawer()">关闭</button>
    </div>
    <div id="hl-drawer-body" class="hl-drawer-body"></div>
    <div class="hl-drawer-foot">
      <button type="button" class="tb-btn" onclick="exportHighlights()">导出备份</button>
      <button type="button" class="tb-btn" onclick="document.getElementById('hl-import-file').click()">导入恢复</button>
      <input id="hl-import-file" type="file" accept=".json" style="display:none" onchange="importHighlights(event)" />
      <button type="button" class="tb-btn" style="margin-left:auto;color:#dc2626" onclick="clearAllHighlights()">清空全部</button>
    </div>
  </aside>

  <!-- ==================== IMAGE LIGHTBOX ==================== -->
  <div id="lightbox" class="lightbox" onclick="closeLightbox(event)">
    <button type="button" class="lightbox-close" onclick="closeLightbox()">关闭 (Esc)</button>
    <img id="lb-img" src="" alt="" />
    <div id="lb-cap" class="lightbox-cap"></div>
  </div>

  <!-- ==================== PAGE SCRIPTS ==================== -->
  <script>
    const PAGE_ID = {json.dumps(page_id, ensure_ascii=False)};
    const PAGE_SHORT_TITLE = {json.dumps(short_title, ensure_ascii=False)};
    const SUBTOC_LIST = {json.dumps(subtoc_list, ensure_ascii=False)};
    const PPT_DECKS = {json.dumps(decks_dict, ensure_ascii=False)};
    const DEFAULT_PPT_DECK = {json.dumps(default_deck, ensure_ascii=False)};
{BASE_JS}
  </script>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page_html, encoding="utf-8")
