"""Generate Lec07, Lec08, and Lec09 review HTML files with live algo_verifier outputs."""

from __future__ import annotations

import html
from pathlib import Path
import sys
from typing import Dict, List, Sequence, Tuple

BUILD_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BUILD_DIR))

from template_shell import (
    alert_box,
    answer_details,
    code_block,
    km_flow,
    ppt_btn,
    render_page,
    svg_figure,
)
import algo_verifier as av

OUT_ROOT = BUILD_DIR.parent


def _fmt_lr_item(prod: Tuple[str, List[str]], dot: int) -> str:
    lhs, rhs = prod
    parts = [] if rhs == ["ε"] else list(rhs)
    parts.insert(dot, "•")
    rhs_str = " ".join(parts)
    return f"{lhs} → {rhs_str}"


def _fmt_lr1_item(prod: Tuple[str, List[str]], dot: int, la: str) -> str:
    return f"[{_fmt_lr_item(prod, dot)}, {la}]"


def _render_trace_table(
    rows: Sequence[Tuple[int, str, str, str, str, str]],
    highlight_err: bool = False,
) -> str:
    trs: List[str] = []
    for step_no, st_s, sym_s, rem_s, act, reason in rows:
        cls = ' style="background:rgba(248,81,73,0.12)"' if (highlight_err and "Error" in act) else ""
        trs.append(
            f"<tr{cls}><td>{step_no}</td>"
            f"<td><code>{html.escape(st_s)}</code></td>"
            f"<td><code>{html.escape(sym_s)}</code></td>"
            f"<td><code>{html.escape(rem_s)}</code></td>"
            f"<td><code>{html.escape(act)}</code></td>"
            f"<td>{html.escape(reason)}</td></tr>"
        )
    return (
        '<div class="table-wrap"><table>'
        "<thead><tr><th>步骤</th><th>状态栈（底→顶）</th><th>符号栈（底→顶）</th>"
        "<th>剩余输入</th><th>动作</th><th>查表依据与弹栈/GOTO 细节</th></tr></thead>"
        f"<tbody>{''.join(trs)}</tbody></table></div>"
    )


def _render_lr_table_html(
    states_count: int,
    ts_cols: Sequence[str],
    nts_cols: Sequence[str],
    action: Dict[Tuple[int, str], List[str] | str],
    goto_tbl: Dict[Tuple[int, str], int],
    conflict_cells: Dict[Tuple[int, str], str] | None = None,
) -> str:
    conflict_cells = conflict_cells or {}
    th_ts = "".join(f"<th><code>{html.escape(t)}</code></th>" for t in ts_cols)
    th_nts = "".join(f"<th><code>{html.escape(nt)}</code></th>" for nt in nts_cols)
    rows_html: List[str] = []
    for i in range(states_count):
        tds = [f"<td><strong>{i}</strong></td>"]
        for t in ts_cols:
            raw_acts = action.get((i, t), [])
            acts_list = raw_acts if isinstance(raw_acts, list) else ([raw_acts] if raw_acts else [])
            if (i, t) in conflict_cells:
                tds.append(
                    f'<td style="background:rgba(248,81,73,0.16);color:#cf222e;font-weight:700">'
                    f"<code>{html.escape(conflict_cells[(i, t)])}</code></td>"
                )
            elif len(acts_list) > 1:
                tds.append(
                    f'<td style="background:rgba(248,81,73,0.16);color:#cf222e;font-weight:700">'
                    f"<code>{html.escape('/'.join(acts_list))}</code></td>"
                )
            else:
                val = acts_list[0] if acts_list else ""
                style = ' style="font-weight:700;color:#1a7f37"' if val == "acc" else ""
                tds.append(f"<td{style}><code>{html.escape(val)}</code></td>")
        for nt in nts_cols:
            v = goto_tbl.get((i, nt))
            tds.append(f"<td><code>{v if v is not None else ''}</code></td>")
        rows_html.append(f"<tr>{''.join(tds)}</tr>")
    return (
        '<div class="table-wrap"><table>'
        f'<thead><tr><th rowspan="2">状态</th>'
        f'<th colspan="{len(ts_cols)}">ACTION（终结符 + $）</th>'
        f'<th colspan="{len(nts_cols)}">GOTO（非终结符）</th></tr>'
        f"<tr>{th_ts}{th_nts}</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table></div>"
    )


# ==============================================================================
# LEC 07: BOTTOM-UP PARSING
# ==============================================================================
def build_lec07() -> None:
    prods = [
        ("E'", ["E"]),
        ("E", ["E", "+", "T"]),
        ("E", ["T"]),
        ("T", ["T", "*", "F"]),
        ("T", ["F"]),
        ("F", ["(", "E", ")"]),
        ("F", ["id"]),
    ]
    nts = ["E'", "E", "T", "F"]
    ts = ["(", "id", "+", "*", ")"]
    states, trans, follow, action, goto_tbl, item_rhs = av.build_slr_table(prods, nts, ts, "E")
    ok_expr, tr_expr = av.trace_lr(prods, action, goto_tbl, item_rhs, ["id", "+", "id", "*", "id"])
    assert ok_expr and len(tr_expr) == 14
    ok_err, tr_err = av.trace_lr(prods, action, goto_tbl, item_rhs, ["id", "+", "*", "id"])
    assert not ok_err

    # Epsilon reduction demo using Lec08/Lec07 helper grammar S'->S, S->Ab, A->aA|eps
    eps_prods = [("S'", ["S"]), ("S", ["A", "b"]), ("A", ["a", "A"]), ("A", ["ε"])]
    eps_states, eps_trans, eps_follow, eps_act, eps_goto, eps_rhs = av.build_slr_table(
        eps_prods, ["S'", "S", "A"], ["a", "b"], "S"
    )
    ok_b, tr_b = av.trace_lr(eps_prods, eps_act, eps_goto, eps_rhs, ["b"])
    assert ok_b

    expr_tbl_html = _render_lr_table_html(
        len(states), ["id", "+", "*", "(", ")", "$"], ["E", "T", "F"], action, goto_tbl
    )
    trace_expr_html = _render_trace_table(tr_expr)
    trace_err_html = _render_trace_table(tr_err, highlight_err=True)
    trace_b_html = _render_trace_table(tr_b)

    svg_abb_tree = svg_figure(
        r"""
<defs>
  <marker id="arr7" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <path d="M0,0 L8,3 L0,6 z" fill="#64748b"/>
  </marker>
</defs>
<!-- Step 1: reduce b -> A -->
<g transform="translate(15,20)">
  <rect x="0" y="0" width="120" height="175" rx="8" fill="none" stroke="#94a3b8" stroke-dasharray="4 3"/>
  <text x="60" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="#2563eb">① r(A→b)</text>
  <circle cx="60" cy="60" r="16" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
  <text x="60" y="65" text-anchor="middle" font-size="13" font-weight="700">A</text>
  <line x1="60" y1="76" x2="60" y2="112" stroke="#64748b" stroke-width="1.5"/>
  <text x="60" y="132" text-anchor="middle" font-size="14" font-weight="700" fill="#0f766e">b</text>
  <text x="60" y="160" text-anchor="middle" font-size="11" fill="#64748b">step 3</text>
</g>
<!-- Step 2: reduce A b c -> A -->
<g transform="translate(155,20)">
  <rect x="0" y="0" width="145" height="175" rx="8" fill="none" stroke="#94a3b8" stroke-dasharray="4 3"/>
  <text x="72" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="#2563eb">② r(A→Abc)</text>
  <circle cx="72" cy="52" r="15" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
  <text x="72" y="57" text-anchor="middle" font-size="13" font-weight="700">A</text>
  <line x1="63" y1="64" x2="36" y2="95" stroke="#64748b" stroke-width="1.5"/>
  <line x1="72" y1="67" x2="72" y2="95" stroke="#64748b" stroke-width="1.5"/>
  <line x1="81" y1="64" x2="108" y2="95" stroke="#64748b" stroke-width="1.5"/>
  <circle cx="36" cy="108" r="13" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="36" y="112" text-anchor="middle" font-size="12">A</text>
  <text x="72" y="112" text-anchor="middle" font-size="13" fill="#0f766e">b</text>
  <text x="108" y="112" text-anchor="middle" font-size="13" fill="#0f766e">c</text>
  <line x1="36" y1="121" x2="36" y2="139" stroke="#64748b" stroke-width="1.5"/>
  <text x="36" y="152" text-anchor="middle" font-size="13" fill="#0f766e">b</text>
  <text x="95" y="162" text-anchor="middle" font-size="11" fill="#64748b">step 6</text>
</g>
<!-- Step 3: reduce A b c -> A (2nd) -->
<g transform="translate(320,20)">
  <rect x="0" y="0" width="175" height="225" rx="8" fill="none" stroke="#94a3b8" stroke-dasharray="4 3"/>
  <text x="87" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="#2563eb">③ 再次 r(A→Abc)</text>
  <circle cx="95" cy="48" r="14" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
  <text x="95" y="53" text-anchor="middle" font-size="12" font-weight="700">A</text>
  <line x1="85" y1="59" x2="56" y2="85" stroke="#64748b" stroke-width="1.5"/>
  <line x1="95" y1="62" x2="95" y2="85" stroke="#64748b" stroke-width="1.5"/>
  <line x1="105" y1="59" x2="134" y2="85" stroke="#64748b" stroke-width="1.5"/>
  <circle cx="56" cy="96" r="13" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="56" y="100" text-anchor="middle" font-size="12">A</text>
  <text x="95" y="100" text-anchor="middle" font-size="13" fill="#0f766e">b</text>
  <text x="134" y="100" text-anchor="middle" font-size="13" fill="#0f766e">c</text>
  <line x1="48" y1="107" x2="28" y2="132" stroke="#64748b" stroke-width="1.5"/>
  <line x1="56" y1="109" x2="56" y2="132" stroke="#64748b" stroke-width="1.5"/>
  <line x1="64" y1="107" x2="84" y2="132" stroke="#64748b" stroke-width="1.5"/>
  <circle cx="28" cy="143" r="12" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="28" y="147" text-anchor="middle" font-size="11">A</text>
  <text x="56" y="147" text-anchor="middle" font-size="12" fill="#0f766e">b</text>
  <text x="84" y="147" text-anchor="middle" font-size="12" fill="#0f766e">c</text>
  <line x1="28" y1="155" x2="28" y2="174" stroke="#64748b" stroke-width="1.5"/>
  <text x="28" y="188" text-anchor="middle" font-size="12" fill="#0f766e">b</text>
  <text x="120" y="210" text-anchor="middle" font-size="11" fill="#64748b">step 9 (+B→d step 11)</text>
</g>
<!-- Step 4: final S -> a A B e -->
<g transform="translate(515,20)">
  <rect x="0" y="0" width="230" height="225" rx="8" fill="none" stroke="#16a34a" stroke-width="1.6"/>
  <text x="115" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="#16a34a">④ 最终 r(S→aABe)</text>
  <circle cx="115" cy="46" r="15" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="115" y="51" text-anchor="middle" font-size="13" font-weight="700">S</text>
  <line x1="102" y1="54" x2="32" y2="85" stroke="#64748b" stroke-width="1.5"/>
  <line x1="109" y1="60" x2="88" y2="85" stroke="#64748b" stroke-width="1.5"/>
  <line x1="121" y1="60" x2="152" y2="85" stroke="#64748b" stroke-width="1.5"/>
  <line x1="128" y1="54" x2="198" y2="85" stroke="#64748b" stroke-width="1.5"/>
  <text x="32" y="102" text-anchor="middle" font-size="13" font-weight="700" fill="#0f766e">a</text>
  <circle cx="88" cy="96" r="13" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="88" y="100" text-anchor="middle" font-size="12">A</text>
  <circle cx="152" cy="96" r="13" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
  <text x="152" y="100" text-anchor="middle" font-size="12">B</text>
  <text x="198" y="102" text-anchor="middle" font-size="13" font-weight="700" fill="#0f766e">e</text>
  <line x1="152" y1="109" x2="152" y2="132" stroke="#64748b" stroke-width="1.5"/>
  <text x="152" y="146" text-anchor="middle" font-size="12" fill="#0f766e">d</text>
  <line x1="80" y1="107" x2="55" y2="132" stroke="#64748b" stroke-width="1.5"/>
  <line x1="88" y1="109" x2="88" y2="132" stroke="#64748b" stroke-width="1.5"/>
  <line x1="96" y1="107" x2="118" y2="132" stroke="#64748b" stroke-width="1.5"/>
  <circle cx="55" cy="143" r="11" fill="#eff6ff" stroke="#2563eb"/>
  <text x="55" y="147" text-anchor="middle" font-size="11">A</text>
  <text x="88" y="147" text-anchor="middle" font-size="12" fill="#0f766e">b</text>
  <text x="118" y="147" text-anchor="middle" font-size="12" fill="#0f766e">c</text>
  <line x1="55" y1="154" x2="36" y2="175" stroke="#64748b" stroke-width="1.2"/>
  <line x1="55" y1="154" x2="55" y2="175" stroke="#64748b" stroke-width="1.2"/>
  <line x1="55" y1="154" x2="74" y2="175" stroke="#64748b" stroke-width="1.2"/>
  <text x="36" y="188" text-anchor="middle" font-size="11">A→b</text>
  <text x="55" y="188" text-anchor="middle" font-size="11" fill="#0f766e">b</text>
  <text x="74" y="188" text-anchor="middle" font-size="11" fill="#0f766e">c</text>
  <text x="115" y="212" text-anchor="middle" font-size="11" fill="#16a34a">左到右读叶子：a b b c b c d e</text>
</g>
""",
        "图 7-1：abbcbcde 自底向上归约时语法树从叶子向树根逐层合并的生长过程（整合精讲稿 4.3 节）",
        width=760,
        height=260,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h2 id="lec07-obj">1. 学习目标与本讲路线图 """ + ppt_btn("Lec07", 2) + r"""</h2>
<p><em>来源说明：整合 <code>Lec07 Syntax Analysis - Bottom-Up Parsing.pptx</code>（共 26 页）及补充精讲 <code>Lec07_Bottom-Up_Parsing_详细中文精讲.md</code>（以 【补充讲解】 与双出处注明）。</em></p>
<ul>
  <li>理解 <strong>自底向上分析（Bottom-Up Parsing）</strong> 如何把“从叶子归约到树根”等同于<strong>逆向最右推导（Reverse of Rightmost Derivation）</strong>。</li>
  <li>掌握 <strong>Shift（移进）</strong>、<strong>Reduce（归约）</strong>、<strong>Handle（句柄）</strong> 三个核心概念，能够独立推演 <code>abbcbcde</code> 的完整 Shift-Reduce 序列与树生长过程。</li>
  <li>掌握 <strong>LR(k)</strong> 的名称含义、LR 栈配置格式 [[M: \langle 0 X_1 S_1 \dots X_m S_m \mid a_i \dots a_n \$ \rangle]] 与为什么栈中必须同时保存状态号。</li>
  <li>能够严格按照<strong>【使用阶段】LR 分析驱动程序</strong>，查给定的 <code>ACTION / GOTO</code> 表手算任意输入串（含 <code>id + id * id$</code> 14 步与含 <code>ε</code> 产生式的零弹栈归约）。</li>
</ul>
""" + km_flow([
            ("1. Shift-Reduce 直觉", "叶子→树根 = 逆最右推导"),
            ("2. 句柄 Handle 困境", "仅看栈顶 b 不足以决定归约"),
            ("3. LR(k) 状态压缩", "状态号编码历史上下文"),
            ("4. ACTION/GOTO 查表", "sN 移进 | rK 归约+弹 2r+GOTO"),
            ("5. 完整跑通 Trace", "id+id*id$ 与 ε 产生式特例"),
        ]) + r"""

<!-- ==================== MODULE 2: 前置知识与衔接 ==================== -->
<h2 id="lec07-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li><strong>衔接 <a href="Lec04_Context_Free_Grammar.html">Lec04</a>（最右推导与语法树）</strong>：回顾最右推导每次展开最右非终结符；自底向上恰好把它<strong>倒放</strong>过来。</li>
  <li><strong>衔接 <a href="Lec05_Top_Down_Parsing.html">Lec05</a> &amp; <a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06</a>（为什么转换路线）</strong>：在 <a href="Lec05_Top_Down_Parsing.html#lec05-limits">Lec05 3.5 节</a> 我们看到，LL(1) 为了消除左递归强行将 <code>E → E+T</code> 改为右递归，破坏了减法/除法的左结合树结构；而 LR 自底向上天生允许左递归，直接保留自然优先级与结合性。</li>
</ul>

<!-- ==================== MODULE 3: 主体精讲 ==================== -->
<h2 id="lec07-body">3. 核心原理与 LR 驱动算法精讲</h2>

<h3 id="lec07-sr">3.1 Shift-Reduce 分析、Handle 与逆向最右推导（Slide 3–7 &amp; 精讲稿 2–4 章） """ + ppt_btn("Lec07", 3) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：给定输入 token 流与 CFG，如何在不回溯的情况下，从叶子（token）开始逐步合并父节点，最终还原出唯一根符号 [[M: S]]？</p>
  <p><strong>2. 直觉理解与三大概念（Slide 3–5）</strong>：</p>
  <ul>
    <li><strong>Shift（移进）</strong>：把输入流当前第一个 token 读入分析栈，并推进输入指针（对应在草地上放下一片新叶子）。</li>
    <li><strong>Reduce（归约）</strong>：当栈顶凑齐某条产生式 [[M: A \to \beta]] 的完整右部 [[M: \beta]] 时，把栈顶的 [[M: \beta]] 替换为左部 [[M: A]]（相当于为这几个孩子节点戴上共同的父节点 [[M: A]]）。<strong>注意：Reduce 不消费任何输入 token！</strong></li>
    <li><strong>Handle（句柄）</strong>：不是“栈顶长得很像某个产生式右部就一定能立刻归约”。<strong>Handle</strong> 特指在当前右句型中，<strong>恰好处于“逆向最右推导下一步应当被收缩”的那个特定右部 [[M: \beta]] 及其产生式</strong>。判断“何时移进、何时对哪条规则归约”正是 LR 状态机的使命！</li>
  </ul>
  <p><strong>3. 为什么是“逆向最右推导”（Slide 4 &amp; Slide 19–22）？</strong><br/>
  因为我们在分析表达式时，总是先把最左边完整出现的子串归约为非终结符；把归约过程从最后一步倒着往回看，每一次“把一个非终结符展开成右部”都是发生在当时最右侧（所有尚未替换的非终结符中最靠右）的那一个——这正是<strong>最右推导（Rightmost Derivation）</strong>！以 <code>id + id * id</code> 为例：</p>
  [[D: \begin{aligned}
  E &\Rightarrow_{rm} E + \underline{T} \Rightarrow_{rm} E + T * \underline{F} \Rightarrow_{rm} E + \underline{T} * id \Rightarrow_{rm} E + \underline{F} * id \Rightarrow_{rm} \underline{E} + id * id \\
    &\Rightarrow_{rm} \underline{T} + id * id \Rightarrow_{rm} \underline{F} + id * id \Rightarrow_{rm} id + id * id
  \end{aligned}]]
  <p>把上面箭头反过来读，就是下一小节 14 步追踪执行的全部归约顺序：<code>F→id</code>、<code>T→F</code>、<code>F→id</code>、<code>F→id</code>、<code>T→T*F</code>、<code>E→E+T</code>！</p>
</div>

<p><strong>4. 具体例子：Slide 5–6 <code>abbcbcde</code> 完整手工 Shift-Reduce 与生长树（精讲稿 4.2–4.3 节）</strong> """ + ppt_btn("Lec07", 5) + r"""</p>
<p>文法：<code>S → a A B e</code>，<code>A → A b c | b</code>，<code>B → d</code>。输入串：<code>a b b c b c d e</code>（先做最右推导检验：<code>S ⇒ aABe ⇒ aAde ⇒ aAbcde ⇒ aAbcbcde ⇒ abbcbcde</code>）。</p>
<div class="table-wrap"><table>
  <thead><tr><th>步骤</th><th>栈（左底→右顶）</th><th>剩余输入</th><th>动作</th><th>说明与为什么不能乱归约</th></tr></thead>
  <tbody>
    <tr><td>0</td><td><code>ε</code></td><td><code>abbcbcde</code></td><td>初始化</td><td>初始空栈。</td></tr>
    <tr><td>1</td><td><code>a</code></td><td><code>bbcbcde</code></td><td>shift</td><td>读入 <code>a</code>。</td></tr>
    <tr><td>2</td><td><code>ab</code></td><td><code>bcbcde</code></td><td>shift</td><td>读入第一个 <code>b</code>（栈顶出现 <code>b</code>）。</td></tr>
    <tr><td>3</td><td><code>aA</code></td><td><code>bcbcde</code></td><td>reduce <code>A → b</code></td><td>关键！此处后面还是 <code>b</code>，首个 <code>b</code> 必须立起最内层 <code>A</code>，否则后面凑不成 <code>Abc</code>。</td></tr>
    <tr><td>4</td><td><code>aAb</code></td><td><code>cbcde</code></td><td>shift</td><td>读入第二个 <code>b</code>（栈顶又是 <code>b</code>！）。</td></tr>
    <tr><td>5</td><td><code>aAbc</code></td><td><code>bcde</code></td><td>shift</td><td><strong>辨析难点</strong>：此处栈顶虽也是 <code>b</code>，但前面已有 <code>A</code> 且下一个是 <code>c</code>，故<strong>不能归约 <code>A→b</code></strong>，必须继续移进 <code>c</code>！</td></tr>
    <tr><td>6</td><td><code>aA</code></td><td><code>bcde</code></td><td>reduce <code>A → A b c</code></td><td>凑齐完整句柄 <code>A b c</code>，合并为第一层递归 <code>A</code>。</td></tr>
    <tr><td>7–9</td><td><code>aAb</code> → <code>aAbc</code> → <code>aA</code></td><td><code>de</code></td><td>shift, shift, reduce</td><td>重复移进 <code>b, c</code> 再归约 <code>A → A b c</code>，合并第二层递归 <code>A</code>。</td></tr>
    <tr><td>10–11</td><td><code>aAd</code> → <code>aAB</code></td><td><code>e</code></td><td>shift, reduce <code>B → d</code></td><td>读入 <code>d</code> 并归约为 <code>B</code>。</td></tr>
    <tr><td>12–13</td><td><code>aABe</code> → <code>S</code></td><td><code>ε</code></td><td>shift, reduce <code>S → aABe</code></td><td>读入 <code>e</code> 并整条归约为根符号 <code>S</code>，分析成功！</td></tr>
  </tbody>
</table></div>
""" + svg_abb_tree + r"""

<h3 id="lec07-lrk">3.2 LR(k) 名称含义、优势与不可逾越的边界（Slide 8–9） """ + ppt_btn("Lec07", 8) + r"""</h3>
<ul>
  <li><strong>L</strong>：<strong>Left-to-right</strong> scan，从左到右扫描输入。</li>
  <li><strong>R</strong>：<strong>Reverse of a rightmost derivation</strong>，按逆向最右推导顺序执行归约。</li>
  <li><strong>(k)</strong>：每次查表最多向前偷看 <strong>k 个 lookahead token</strong>（工程默认 <code>k = 1</code>；当 <code>k = 0</code> 叫 <strong>LR(0)</strong>，详见 Lec08–09）。</li>
  <li><strong>四大工程优势（Slide 8）</strong>：① 几乎能分析所有实际编程语言 CFG；② 是已知最强大的无回溯确定性 shift-reduce 分析方法；③ 时间复杂度严格线性 [[M: O(n)]]（只比手工略慢一点，比 LL(k) 支持的文法类严格更大）；④ 天生兼容左递归且报错位置极其精准。</li>
  <li><strong>【边界】并非所有 CFG 都是 LR 文法（Slide 9）</strong>：如果某状态与前瞻符号交叉的表中同时填入两个合法动作，就会发生<strong>冲突（Conflict）</strong>：① <strong>Shift-Reduce 冲突</strong>（既可移进又可归约）；② <strong>Reduce-Reduce 冲突</strong>（可用两条不同产生式归约）。遇到冲突说明文法二义，或当前制表算法（如 LR(0)/SLR）能力不足（将在 <a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a> 彻底展开）。</li>
</ul>

<h3 id="lec07-config">3.3 LR 双栈/单栈配置格式与状态号的本质（Slide 10–13） """ + ppt_btn("Lec07", 10) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 正式配置（Configuration）记号（Slide 11）</strong>：</p>
  [[D: \langle\;\underbrace{0\;\; X_1 S_1\;\; X_2 S_2\;\; \dots\;\; X_m S_m}_{\text{分析栈（顶在右）}}\quad\big|\quad \underbrace{a_i\;\; a_{i+1}\;\; \dots\;\; a_n\;\; \$}_{\text{尚未读入的输入流}}\;\rangle]]
  <ul>
    <li><strong><code>0</code></strong>：初始状态，永远垫在栈底。</li>
    <li><strong><code>Xⱼ Sⱼ</code></strong>：每一个已识别的文法符号 [[M: X_j]]（终结符或非终结符）后面紧跟一个到达状态号 [[M: S_j]]。实际代码通常拆成平行的“状态栈”与“符号栈”，方便弹栈计数。</li>
    <li><strong>当前状态 [[M: S_m]]</strong>：永远取栈最顶端的状态号。</li>
    <li><strong>当前前瞻符号（lookahead）[[M: a_i]]</strong>：输入缓冲区最左端尚未消费的第一个 token（可能为结束符 <code>$</code>）。</li>
  </ul>
  <p><strong>2. 为什么栈里一定要存状态号（Slide 10 / 精讲稿 6.2 节）？</strong><br/>
  若栈里只放符号（如 <code>a A b</code>），每次决定动作都得回头扫描整条栈来回忆前缀历史。把自动机状态号 <code>Sⱼ</code> 压在栈顶后，<strong>状态号相当于前缀历史的无损压缩摘要</strong>——只需 O(1) 时间查看“栈顶状态 [[M: S_m]] + 前瞻符号 [[M: a_i]]”，即可直接查表决策！</p>
</div>

<h3 id="lec07-table">3.4 LR 分析表结构与标准使用阶段算法（Slide 12–18） """ + ppt_btn("Lec07", 12) + r"""</h3>
<div class="concept-card">
  <p><em>注：本讲聚焦<strong>【使用阶段】</strong>（给定表如何分析输入），构造阶段的 <code>CLOSURE/GOTO/FOLLOW</code> 算法在 <a href="Lec08_SLR_Parser_Construction.html">Lec08</a> 完整展开。</em></p>
  <p><strong>1. 算法规范（7 要素）</strong>：</p>
  <ul>
    <li><strong>输入</strong>：LR 分析表（<code>ACTION</code> + <code>GOTO</code>）、编号产生式 <code>1..p</code>、带末尾 <code>$</code> 的 token 串。</li>
    <li><strong>输出</strong>：<code>Accept</code> + 逆向最右推导归约序列（或精准 <code>Syntax Error</code>）。</li>
    <li><strong>初始化</strong>：状态栈压入 <code>[0]</code>，符号栈置空（或对齐占位 <code>-</code>），输入指针指向第一个 token。</li>
    <li><strong>每步迭代规则（令栈顶状态为 [[M: s]]，当前输入符号为 [[M: a]]，查 [[M: \text{ACTION}[s, a]]]）</strong>：
      <ol>
        <li><strong><code>sN</code>（Shift [[M: N]]）</strong>：把 [[M: a]] 压入符号栈，把状态 [[M: N]] 压入状态栈，<strong>输入指针前移一格</strong>（消费 [[M: a]]）。</li>
        <li><strong><code>rK</code>（Reduce by rule [[M: K: A \to \beta]]，设 [[M: |\beta| = r]]）</strong>：
          ① 从符号栈弹出 [[M: r]] 个符号，从状态栈弹出 [[M: r]] 个状态（合记栈共弹出 [[M: 2r]] 项）；
          ② 查看弹栈后露出的<strong>新栈顶状态 [[M: s_{\text{old}}]]</strong>；
          ③ 查 <strong><code>GOTO[s_old, A] = N</code></strong>；
          ④ 把产生式左部 [[M: A]] 压入符号栈，把 [[M: N]] 压入状态栈；
          ⑤ <strong>输入指针保持不动！</strong></li>
        <li><strong><code>acc</code>（Accept）</strong>：返回分析成功，终止循环。</li>
        <li><strong>空白（Error）</strong>：立即报告语法错误并停机。</li>
      </ol>
    </li>
    <li><strong>正确性验证</strong>：检查最终符号栈仅剩开始符号 [[M: S]]（增广文法下是移入或归约出 [[M: S]] 到达接受态）、剩余输入仅为 <code>$</code>，且归约序列逆序拼回刚好是从 [[M: S]] 出发的最右推导。</li>
  </ul>
</div>

<p><strong>【补充重要特例】遇到 <code>ε</code> 产生式（[[M: A \to \varepsilon]]）归约时栈怎么变？</strong><br/>
很多同学背死公式“弹栈然后露出旧状态”，一遇到 <code>A → ε</code> 就误多弹了一个状态！记住本质：<strong>右部长度 [[M: |\varepsilon| = 0]]</strong>！因此：</p>
<ul>
  <li>符号栈弹出 <code>0</code> 个符号，状态栈弹出 <code>0</code> 个状态（<strong>栈完全不动</strong>，露出状态就是当前的栈顶状态 [[M: s_{\text{top}}]]！）；</li>
  <li>直接查 <code>GOTO[s_top, A] = N</code>，然后把 <code>A</code> 与 <code>N</code> 压栈即可！</li>
  <li>例如下文实算小例 <code>S'→S, S→Ab, A→aA|ε</code> 输入 <code>b$</code> 时：Step 0 状态栈 <code>0</code> 面对 <code>b</code> 触发 <code>r3(A→ε)</code>，<strong>0 个出栈</strong>，直接查 <code>GOTO[0, A] = 2</code>，栈变为 <code>0 2 / A</code>！</li>
</ul>

<h3 id="lec07-trace">3.5 完整实算追踪：id + id * id$（Slide 15 &amp; 19–25） """ + ppt_btn("Lec07", 19) + r"""</h3>
<p>产生式编号（Slide 14）：(1) <code>E → E + T</code>，(2) <code>E → T</code>，(3) <code>T → T * F</code>，(4) <code>T → F</code>，(5) <code>F → ( E )</code>，(6) <code>F → id</code>（增广 0 号为 <code>E' → E</code>）。</p>
""" + expr_tbl_html + r"""
<p><strong>输入 <code>id + id * id$</code> 14 步完整运行轨迹（<code>algo_verifier.py</code> 100% 验算）：</strong></p>
""" + trace_expr_html + r"""

<p><strong>【出错输入追踪】错误串 <code>id + * id$</code> 精准定位报错：</strong></p>
""" + trace_err_html + r"""

<p><strong>【<code>ε</code> 产生式零弹栈特例追踪】文法 <code>S'→S, S→Ab, A→aA|ε</code> 对输入 <code>b$</code> 的归约演示：</strong></p>
""" + answer_details(trace_b_html, "点击展开含 ε 产生式的 0 弹栈归约 4 步轨迹") + r"""

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec07-pitfalls">4. 易错点与错误诊断（整合精讲稿第 11 章）</h2>
<ol>
  <li><strong>Reduce 后用错旧状态查 GOTO</strong>：必须弹出 <code>|β|</code> 项后，用<strong>露出的栈顶状态 <code>s_old</code></strong> 查 <code>GOTO[s_old, A]</code>，绝不能用弹栈前的状态！</li>
  <li><strong>把 <code>r3</code> 当成跳转到状态 3</strong>：<code>r3</code> 中的 <code>3</code> 是<strong>产生式编号 #3</strong>；只有 <code>s3</code> 与 <code>GOTO=3</code> 里的 <code>3</code> 才是<strong>自动机状态号 I₃</strong>！</li>
  <li><strong>Reduce 时错误消费输入符号</strong>：只有 <code>Shift</code> 才吃掉输入 token；<code>Reduce</code> 只是在已读栈内容上建立父节点，下一个 lookahead 保持完全不变。</li>
  <li><strong><code>ε</code> 产生式多弹了一层状态</strong>：<code>A → ε</code> 的右部长度为 <code>0</code>，弹 0 项，直接用当前栈顶查 <code>GOTO[s_top, A]</code>。</li>
  <li><strong>误以为“读完输入 <code>$</code> 就自动 Accept”</strong>：只有当 <code>ACTION[s_top, $] == acc</code> 时才算接受（例如到 <code>$</code> 时若栈为 <code>0 E 1 + 6</code>，<code>ACTION[6, $]</code> 为空白，依然报错）。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法与标准作答步骤 ==================== -->
<h2 id="lec07-method">5. 解题方法与标准 10 步手算作答步骤</h2>
<ol>
  <li>明确写出全部产生式编号（<code>r1, r2, ...</code>）与右部长度 <code>|β|</code>。</li>
  <li>输入串末尾务必补上结束符 <code>$</code>。</li>
  <li>初始化：状态栈写 <code>0</code>，符号栈留空（或写 <code>-</code>）。</li>
  <li>每一行先圈出<strong>状态栈最右端状态 [[M: s]]</strong> 与<strong>剩余输入最左端 token [[M: a]]</strong>。</li>
  <li>查 <code>ACTION[s, a]</code>（注意别拿非终结符去查 ACTION，也别拿 token 去查 GOTO）。</li>
  <li>若为 <code>sN</code>：把 [[M: a]] 压入符号栈，<code>N</code> 压入状态栈，去掉输入中的 [[M: a]]。</li>
  <li>若为 <code>rK (A → β)</code>：符号栈、状态栈各弹 <code>|β|</code> 个；读取新栈顶状态 <code>s_old</code>。</li>
  <li>查 <code>N = GOTO[s_old, A]</code>，压入 <code>A</code> 和 <code>N</code>，<strong>输入不变</strong>，并在“依据”栏写明 <code>rK, 弹 r 对, GOTO[s_old,A]=N</code>。</li>
  <li>若为 <code>acc</code>：宣布接受，停机。</li>
  <li><strong>答案核对</strong>：把所有归约规则从下往上倒着串一遍，验证它确实构成了对输入串的一条合法最右推导！</li>
</ol>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec07-quiz">6. 自测与练习（题答分离，整合精讲稿 13 章）</h2>

<p><strong>练习 1（单步 Shift 与 Reduce 对比）</strong>：已知表达式 LR 表，当前栈为 <code>0 E 1 + 6</code>，输入为 <code>id * id $</code>，执行一步；接着设再经过几步到达 <code>0 E 1 + 6 id 5</code>，输入为 <code>* id $</code>，执行下一步并写明依据。</p>
""" + answer_details(r"""
<ul>
  <li><strong>第一步</strong>：栈顶状态 <code>6</code>，lookahead <code>id</code>，查表得 <code>ACTION[6, id] = s5</code> → 移进 <code>id</code> 并消费，栈变为 <code>0 E 1 + 6 id 5</code>，剩余输入 <code>* id $</code>。</li>
  <li><strong>第二步</strong>：栈顶状态 <code>5</code>，lookahead <code>*</code>，查表得 <code>ACTION[5, *] = r6</code>（<code>F → id</code>，右部长度 1）→ 弹出 <code>(id, 5)</code> 露出旧状态 <code>6</code>，查 <code>GOTO[6, F] = 3</code> → 栈变为 <code>0 E 1 + 6 F 3</code>，剩余输入仍为 <code>* id $</code>（<strong>未消费 <code>*</code></strong>）。</li>
</ul>
""") + r"""

<p><strong>练习 2（为什么乘法能先于加法归约）</strong>：在分析 <code>id + id * id$</code> 的第 7 步时，栈为 <code>0 E 1 + 6 T 9</code>，栈顶明明已经有了完整的产生式右部 <code>E + T</code>，为何不按 <code>r1 (E → E + T)</code> 归约？</p>
""" + answer_details(r"""
<p>当前状态为 <code>9</code>，lookahead 为 <code>*</code>。查表得到 <code>ACTION[9, *] = s7</code> 而不是 <code>r1</code>（SLR 只在 <code>FOLLOW(E) = {+, ), $}</code> 时才归约 <code>E → E+T</code>，而 <code>* ∉ FOLLOW(E)</code>！）。分析器被迫先移进 <code>*</code>，把 <code>T * F</code> 归约完成后才归约加法，从而用表项精准实现了 <code>*</code> 高于 <code>+</code> 的运算优先级。</p>
""") + r"""

<p><strong>练习 3（语法错误现场定位）</strong>：如果当前栈顶状态为 <code>6</code>，下一个 token 为 <code>)</code>，查表发现 <code>ACTION[6, )]</code> 为空白，请说明语法层面发生了什么错误。</p>
""" + answer_details(r"""
<p>状态 <code>6</code> 代表刚刚在输入中看到了 <code>E + • T</code>（加号后面正等待一个操作数 <code>T</code>），此时直接遇到右括号 <code>)</code> 属于缺少右操作数（例如 <code>(id + )</code>），为非法表达式前缀，因此表项留空并触发 Syntax Error。</p>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec07-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>要素</th><th>核心公式 / 口诀</th></tr></thead>
  <tbody>
    <tr><td>核心等式</td><td>自底向上归约序列 ＝ <strong>最右推导的逆序</strong>。</td></tr>
    <tr><td>双查表口诀</td><td>“<strong>栈顶状态 + lookahead</strong> 查 <code>ACTION</code>；<strong>弹 <code>|β|</code> 后旧状态 + LHS</strong> 查 <code>GOTO</code>。”</td></tr>
    <tr><td>四种表项</td><td><code>sN</code>（压入 token+N，输入前进）；<code>rK</code>（弹 <code>|β|</code> 项，查 GOTO，输入不动）；<code>acc</code>；空白 Error。</td></tr>
    <tr><td><code>ε</code> 归约口诀</td><td>右部长度 <code>0</code>，<strong>弹 0 项</strong>，直接用当前栈顶查 <code>GOTO[s_top, A]</code>。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec07-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec04_Context_Free_Grammar.html">Lec04</a>–<a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06</a></strong>：接过自顶向下分析未能优雅处理的左递归问题，引出强大的 Shift-Reduce LR 家族。</li>
  <li><strong>下启 <a href="Lec08_SLR_Parser_Construction.html">Lec08</a> &amp; <a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a></strong>：Lec08 将亲手构造本讲所用的 12 状态 <code>ACTION/GOTO</code> 表；Lec09 比较 LR(0)、SLR(1)、LALR(1) 与 LR(1)。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 26</td><td>Cover / Outline / End</td><td>目标与路线图覆盖。</td></tr>
    <tr><td>Slide 3–7</td><td>Bottom-Up Parsing / Reduction / Handle / Shift-reduce</td><td>对应 3.1 节：Shift/Reduce/Handle 定义、逆最右推导及 <code>abbcbcde</code> 全轨迹 + 生长树图 7-1。</td></tr>
    <tr><td>Slide 8–9</td><td>LR Parsers / Advantages / Limitations</td><td>对应 3.2 节：LR(k) 含义、4 大优点与 S-R / R-R 冲突边界。</td></tr>
    <tr><td>Slide 10–13</td><td>Stack / LR Configuration / Parsing Table</td><td>对应 3.3–3.4 节：状态栈压缩意义、配置格式、ACTION/GOTO 结构。</td></tr>
    <tr><td>Slide 14–18</td><td>Algorithm / Grammar Numbering / Error Note</td><td>对应 3.4 节：完整 7 要素 LR 驱动算法，补充 <code>ε</code> 归约零弹栈规则。</td></tr>
    <tr><td>Slide 19–25</td><td>Parsing Trace of id+id*id</td><td>对应 3.5 节：14 步验算完整表 + 错误串 <code>id+*id$</code> + 逆向推导对照。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="lec07",
        badge="Lec07",
        short_title="自底向上分析与 LR(k) 驱动运行",
        full_title="Lecture 07 自底向上语法分析（Bottom-Up & LR 运行）",
        source_desc="Lec07 Syntax Analysis - Bottom-Up Parsing.pptx（26 页）+ 精讲补充稿",
        body_html=body,
        ppt_decks=[{"tag": "Lec07", "label": "Lec07 · Bottom-Up Parsing", "count": 26}],
        prev_page=("Lec06_Nonrecursive_Predictive_Parser.html", "Lec06 FIRST、FOLLOW 与 LL(1) 表"),
        next_page=("Lec08_SLR_Parser_Construction.html", "Lec08 SLR(1) 分析表构造"),
        out_path=OUT_ROOT / "Lec07_Bottom_Up_Parsing.html",
    )


# ==============================================================================
# LEC 08: SLR(1) PARSER CONSTRUCTION
# ==============================================================================
def build_lec08() -> None:
    prods = [
        ("E'", ["E"]),
        ("E", ["E", "+", "T"]),
        ("E", ["T"]),
        ("T", ["T", "*", "F"]),
        ("T", ["F"]),
        ("F", ["(", "E", ")"]),
        ("F", ["id"]),
    ]
    nts = ["E'", "E", "T", "F"]
    ts = ["(", "id", "+", "*", ")"]
    states, trans, follow, action, goto_tbl, item_rhs = av.build_slr_table(prods, nts, ts, "E")

    # Build explicit state construction table from algo_verifier
    state_rows: List[str] = []
    # Reverse map: which state transitions produced state i first
    born_from: Dict[int, str] = {0: "初始：<code>closure({[E' → •E]})</code>"}
    for (src, sym), dst in sorted(trans.items(), key=lambda x: (x[1], x[0][0])):
        if dst not in born_from:
            born_from[dst] = f"首次生成：<code>goto(I<sub>{src}</sub>, {html.escape(sym)})</code>"
    for i, st in enumerate(states):
        items_str = "<br/>".join(f"<code>{html.escape(_fmt_lr_item(prods[p], d))}</code>" for p, d in sorted(st))
        out_edges = ", ".join(
            f"<code>{html.escape(sym)}→I<sub>{dst}</sub></code>"
            for (src, sym), dst in sorted(trans.items())
            if src == i
        ) or "<em>无出边（纯归约/接受态）</em>"
        state_rows.append(
            f"<tr><td><strong>I<sub>{i}</sub></strong></td><td>{born_from[i]}</td>"
            f"<td>{items_str}</td><td>{out_edges}</td></tr>"
        )
    states_tbl_html = (
        '<div class="table-wrap"><table>'
        "<thead><tr><th>状态</th><th>生成来源</th><th>完整 LR(0) 项目集</th><th>GOTO 转移出边</th></tr></thead>"
        f"<tbody>{''.join(state_rows)}</tbody></table></div>"
    )

    slr_tbl_html = _render_lr_table_html(
        len(states), ["id", "+", "*", "(", ")", "$"], ["E", "T", "F"], action, goto_tbl
    )

    # Second example: epsilon grammar S'->S, S->Ab, A->aA|eps
    eps_prods = [("S'", ["S"]), ("S", ["A", "b"]), ("A", ["a", "A"]), ("A", ["ε"])]
    eps_states, eps_trans, eps_follow, eps_act, eps_goto, eps_rhs = av.build_slr_table(
        eps_prods, ["S'", "S", "A"], ["a", "b"], "S"
    )
    ok_ab, tr_ab = av.trace_lr(eps_prods, eps_act, eps_goto, eps_rhs, ["a", "b"])
    ok_err_ba, tr_err_ba = av.trace_lr(eps_prods, eps_act, eps_goto, eps_rhs, ["b", "a"])
    assert ok_ab and not ok_err_ba

    eps_state_rows = []
    for i, st in enumerate(eps_states):
        items_str = "; ".join(f"<code>{html.escape(_fmt_lr_item(eps_prods[p], d))}</code>" for p, d in sorted(st))
        outs = ", ".join(f"<code>{sym}→I<sub>{dst}</sub></code>" for (src, sym), dst in sorted(eps_trans.items()) if src == i) or "—"
        eps_state_rows.append(f"<tr><td><strong>I<sub>{i}</sub></strong></td><td>{items_str}</td><td>{outs}</td></tr>")
    eps_states_html = (
        '<div class="table-wrap"><table>'
        "<thead><tr><th>状态</th><th>LR(0) 项目集</th><th>出边</th></tr></thead>"
        f"<tbody>{''.join(eps_state_rows)}</tbody></table></div>"
    )
    eps_tbl_html = _render_lr_table_html(
        len(eps_states), ["a", "b", "$"], ["S", "A"], eps_act, eps_goto
    )

    # High-precision 12-state DFA SVG matching Slide 18-19
    svg_dfa12 = svg_figure(
        r"""
<defs>
  <marker id="arr8" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <path d="M0,0 L8,3 L0,6 z" fill="#475569"/>
  </marker>
</defs>
<!-- Nodes: I0 top center, left branch E->I1->+->I6->T->I9, mid T->I2->*->I7->F->I10, F->I3, ( -> I4 -> E -> I8 -> ) -> I11, id -> I5 -->
<!-- I0 -->
<circle cx="380" cy="40" r="21" fill="#dbeafe" stroke="#2563eb" stroke-width="2.4"/>
<text x="380" y="45" text-anchor="middle" font-size="13" font-weight="700">I₀</text>
<!-- I1 -->
<circle cx="110" cy="115" r="20" fill="#dcfce7" stroke="#16a34a" stroke-width="2.2"/>
<text x="110" y="120" text-anchor="middle" font-size="13" font-weight="700">I₁</text>
<text x="110" y="148" text-anchor="middle" font-size="10" fill="#15803d">$→acc</text>
<!-- I2 -->
<circle cx="260" cy="115" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="260" y="120" text-anchor="middle" font-size="13" font-weight="700">I₂</text>
<!-- I3 -->
<circle cx="380" cy="115" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="380" y="120" text-anchor="middle" font-size="13" font-weight="700">I₃</text>
<!-- I4 -->
<circle cx="515" cy="115" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="515" y="120" text-anchor="middle" font-size="13" font-weight="700">I₄</text>
<!-- I5 -->
<circle cx="670" cy="115" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="670" y="120" text-anchor="middle" font-size="13" font-weight="700">I₅</text>
<!-- I6 -->
<circle cx="110" cy="215" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="110" y="220" text-anchor="middle" font-size="13" font-weight="700">I₆</text>
<!-- I7 -->
<circle cx="260" cy="215" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="260" y="220" text-anchor="middle" font-size="13" font-weight="700">I₇</text>
<!-- I8 -->
<circle cx="515" cy="215" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="515" y="220" text-anchor="middle" font-size="13" font-weight="700">I₈</text>
<!-- I9 -->
<circle cx="110" cy="315" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="110" y="320" text-anchor="middle" font-size="13" font-weight="700">I₉</text>
<!-- I10 -->
<circle cx="260" cy="315" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="260" y="320" text-anchor="middle" font-size="13" font-weight="700">I₁₀</text>
<!-- I11 -->
<circle cx="645" cy="315" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="645" y="320" text-anchor="middle" font-size="13" font-weight="700">I₁₁</text>

<!-- Edges from I0 -->
<line x1="360" y1="45" x2="132" y2="108" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="228" y="68" font-size="12" font-weight="700" fill="#1d4ed8">E</text>
<line x1="364" y1="53" x2="278" y2="104" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="305" y="75" font-size="12" font-weight="700" fill="#1d4ed8">T</text>
<line x1="380" y1="61" x2="380" y2="93" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="387" y="82" font-size="12" font-weight="700" fill="#1d4ed8">F</text>
<line x1="398" y1="51" x2="496" y2="105" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="455" y="73" font-size="12" font-weight="700" fill="#0f766e">(</text>
<line x1="401" y1="45" x2="648" y2="108" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="530" y="68" font-size="12" font-weight="700" fill="#0f766e">id</text>

<!-- Vertical spine transitions -->
<line x1="110" y1="135" x2="110" y2="193" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="97" y="170" font-size="12" font-weight="700" fill="#0f766e">+</text>
<line x1="260" y1="134" x2="260" y2="193" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="247" y="170" font-size="12" font-weight="700" fill="#0f766e">*</text>
<line x1="515" y1="134" x2="515" y2="193" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="523" y="170" font-size="12" font-weight="700" fill="#1d4ed8">E</text>
<line x1="110" y1="234" x2="110" y2="293" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="97" y="268" font-size="12" font-weight="700" fill="#1d4ed8">T</text>
<line x1="260" y1="234" x2="260" y2="293" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="247" y="268" font-size="12" font-weight="700" fill="#1d4ed8">F</text>
<line x1="531" y1="227" x2="628" y2="302" stroke="#475569" stroke-width="1.5" marker-end="url(#arr8)"/>
<text x="588" y="258" font-size="12" font-weight="700" fill="#0f766e">)</text>

<!-- Cross / reuse transitions -->
<!-- I4 self-loop on ( -->
<path d="M530,101 C560,72 560,152 532,127" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="558" y="118" font-size="12" font-weight="700" fill="#0f766e">(</text>
<!-- I4 -> I2 (T), I3 (F), I5 (id) -->
<path d="M498,125 Q380,175 279,125" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="382" y="160" font-size="11" font-weight="700" fill="#1d4ed8">T</text>
<line x1="496" y1="115" x2="402" y2="115" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="448" y="109" font-size="11" font-weight="700" fill="#1d4ed8">F</text>
<line x1="534" y1="115" x2="648" y2="115" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="595" y="109" font-size="11" font-weight="700" fill="#0f766e">id</text>
<!-- I6 -> I3 (F), I4 ((), I5 (id) -->
<line x1="128" y1="208" x2="361" y2="124" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="200" y="175" font-size="11" font-weight="700" fill="#1d4ed8">F</text>
<path d="M128,220 Q340,248 498,128" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="330" y="218" font-size="11" font-weight="700" fill="#0f766e">(</text>
<path d="M126,227 Q420,305 660,136" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="415" y="256" font-size="11" font-weight="700" fill="#0f766e">id</text>
<!-- I7 -> I4 ((), I5 (id) -->
<path d="M278,207 Q400,192 500,129" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="392" y="190" font-size="11" font-weight="700" fill="#0f766e">(</text>
<path d="M279,220 Q495,280 666,137" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr8)"/>
<text x="480" y="240" font-size="11" font-weight="700" fill="#0f766e">id</text>
<!-- I8 -> I6 (+) -->
<path d="M500,229 Q300,375 125,229" fill="none" stroke="#475569" stroke-width="1.4" marker-end="url(#arr8)"/>
<text x="320" y="315" font-size="12" font-weight="700" fill="#0f766e">+</text>
<!-- I9 -> I7 (*) -->
<path d="M129,310 Q200,280 245,230" fill="none" stroke="#475569" stroke-width="1.4" marker-end="url(#arr8)"/>
<text x="195" y="286" font-size="12" font-weight="700" fill="#0f766e">*</text>
<!-- Legend -->
<text x="15" y="362" font-size="11" fill="#475569">图例：蓝圈=仅移进/跳转态；绿圈 I₁=含接受项；橙圈=含完成归约项 (I₂,I₃,I₅,I₉,I₁₀,I₁₁)。22 条边与 Slide 18 完全一致。</text>
""",
        "图 8-1：表达式文法 12 状态 LR(0) 项目集自动机 DFA（22 条转移边与 Lec08 Slide 18-19 完全对齐）",
        width=760,
        height=378,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h2 id="lec08-obj">1. 学习目标与本讲路线图 """ + ppt_btn("Lec08", 2) + r"""</h2>
<ul>
  <li>掌握<strong>增广文法（Augmented Grammar）</strong> [[M: G']] 的引入原因，以及 <strong>LR(0) 项目（Item）</strong> 中圆点 <code>•</code> 的语义（内核项 vs 闭包项、完成项 vs 接受项）。</li>
  <li>能够手工正确计算 <strong><code>CLOSURE(I)</code></strong> 和 <strong><code>GOTO(I, X)</code></strong>，完整构建并绘制 12 状态 LR(0) 项目集族 DFA。</li>
  <li>掌握 <strong>SLR(1) 构表四条规则</strong>（为什么归约只在 <code>FOLLOW(A)</code> 中填表），解释每个非空与空白表项的依据。</li>
  <li>能够完整构造含 <code>ε</code> 产生式文法的 SLR(1) 分析表并追踪输入。</li>
</ul>
""" + km_flow([
            ("1. 增广文法 G'", "新增 S'→S 与产生式编号"),
            ("2. CLOSURE(I)", "圆点在非终结符前自动展开"),
            ("3. GOTO(I, X)", "圆点越过 X 再求闭包"),
            ("4. 构造 DFA I₀..I₁₁", "复用已有状态直到无新集"),
            ("5. SLR(1) 填表", "移进 + FOLLOW 归约 + acc + GOTO"),
        ]) + r"""

<!-- ==================== MODULE 2: 前置知识与衔接 ==================== -->
<h2 id="lec08-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li><strong>依赖 <a href="Lec06_Nonrecursive_Predictive_Parser.html#lec06-follow">Lec06（FOLLOW 集合）</a></strong>：SLR(1) 在决定“面对哪几个终结符才敢执行归约 <code>A → α •</code>”时，直接查询 <code>FOLLOW(A)</code>！表达式文法的 <code>FOLLOW(E)={+,),$}</code>，<code>FOLLOW(T)={+,*,),$}</code>，<code>FOLLOW(F)={+,*,),$}</code>。</li>
  <li><strong>衔接 <a href="Lec07_Bottom_Up_Parsing.html">Lec07</a></strong>：Lec07 学会了“拿到表如何跑”；本讲完成整个【构造阶段】——从原始文法算出那张 12 行 SLR(1) 表！</li>
</ul>

<!-- ==================== MODULE 3: 主体精讲 ==================== -->
<h2 id="lec08-body">3. 核心原理与 SLR(1) 构造算法精讲</h2>

<h3 id="lec08-items">3.1 增广文法与 LR(0) 项目（Slide 3–6） """ + ppt_btn("Lec08", 3) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 为什么一定要构造增广文法 [[M: G']]（Slide 4–5）？</strong><br/>
  如果原开始符号 [[M: E]] 还出现在某些产生式右部（例如 <code>F → (E)</code>），当分析器看到一个归约到 <code>E</code> 的瞬间，很难立刻分清这是“全串已经结束”还是“括号里的局部子表达式”。因此，新建唯一只出现在最顶层左部的 <strong>[[M: E' \to E]]</strong>！分析器的接受条件变成极其清晰的单一时刻：<strong>当且仅当栈内归约出完整的 [[M: E]] 且准备用 [[M: E' \to E]] 归约、而输入恰好来到 <code>$</code> 时，宣布 <code>Accept</code>！</strong></p>
  <p><strong>2. LR(0) 项目（LR(0) Item）的正式定义（Slide 6）</strong>：<br/>
  一条产生式右部的某个位置插上一个圆点 <code>•</code>，即构成一个 <strong>LR(0) 项目</strong>。圆点把右部分成两段：</p>
  [[D: A \to \underbrace{\alpha}_{\text{已在栈顶匹配}}\bullet\;\underbrace{\beta}_{\text{期待随后输入/归约出来}}]]
  <ul>
    <li><strong>初始/预期项目</strong>（如 <code>E → • E + T</code>）：右部还一点都没读到；</li>
    <li><strong>推进中项目</strong>（如 <code>E → E • + T</code>）：已读出前缀 <code>E</code>，正期待下一个看到 <code>+ T</code>；</li>
    <li><strong>完成项目（Complete / Reduce Item）</strong>（如 <code>F → id •</code>）：圆点已走到末尾，说明右部全部在栈顶凑齐，具备归约资格；</li>
    <li><strong><code>ε</code> 产生式特殊写法（Slide 6）</strong>：对于 <code>A → ε</code>，其唯一项目写为 <strong><code>A → •</code></strong>（一出现就已经是完成项目！）。</li>
    <li><strong>内核项（Kernel）与非内核项（Non-kernel）【补充重要区分】</strong>：除增广起始项 <code>E' → • E</code> 外，凡圆点不在最左端的项都是内核项；由闭包展开产生的圆点在最左端项（不含 <code>E'→•E</code>）叫非内核项。<strong>内核项唯一决定一个状态的等价性！</strong></li>
  </ul>
</div>

<h3 id="lec08-closure-goto">3.2 CLOSURE 与 GOTO 原语算法（Slide 7–14） """ + ppt_btn("Lec08", 7) + r"""</h3>
<div class="concept-card">
  <p><strong>1. <code>CLOSURE(I)</code> 算法（Slide 8–10）：把当前预期全部展开</strong></p>
  <ul>
    <li><strong>要解决的问题</strong>：如果目前期待读入一个非终结符 [[M: B]]（即存在项目 [[M: A \to \alpha \bullet B \beta]]），那么接下来输入端到底可能直接迎面看到哪些以 [[M: B]] 开头展开的终结符前缀？</li>
    <li><strong>步骤</strong>：
      <ol>
        <li>初始化：将集合 [[M: I]] 中的全部初始项目放入 [[M: \text{CLOSURE}(I)]]；</li>
        <li>循环扩展：只要 [[M: \text{CLOSURE}(I)]] 中存在项目 [[M: A \to \alpha \bullet B \beta]]，且 [[M: B]] 为非终结符，就把文法中所有 [[M: B]] 作左部的初始项目 [[M: B \to \bullet \gamma]] 全部加入 [[M: \text{CLOSURE}(I)]]；</li>
        <li>终止条件：当某轮扫遍全部项目都再无新项目可加入时停止（有限产生式必终止）。</li>
      </ol>
    </li>
    <li><strong>具体展开示例 [[M: I_0 = \text{CLOSURE}(\{E' \to \bullet E\})]]（Slide 10）</strong>：
      <ul>
        <li>初始放入 <code>E' → •E</code>（圆点在 <code>E</code> 前）⇒ 扩展加入 <code>E → •E+T</code>, <code>E → •T</code>；</li>
        <li>新项目 <code>E → •T</code>（圆点在 <code>T</code> 前）⇒ 继续触发扩展加入 <code>T → •T*F</code>, <code>T → •F</code>；</li>
        <li>新项目 <code>T → •F</code>（圆点在 <code>F</code> 前）⇒ 触发扩展加入 <code>F → •(E)</code>, <code>F → •id</code>；</li>
        <li>此时所有项目圆点后分别是 <code>E, T, F, (, id</code>，对应的展开式都已在集合中，到达不动点，共 7 项！</li>
      </ul>
    </li>
  </ul>
  <p><strong>2. <code>GOTO(I, X)</code> 算法（Slide 11–14）：吃掉符号 X 后的状态转移</strong></p>
  <ul>
    <li><strong>规则</strong>：给定项目集 [[M: I]] 和任意文法符号 [[M: X \in N \cup T]]，收集 [[M: I]] 中所有圆点紧贴着 [[M: X]] 的项目 [[M: A \to \alpha \bullet X \beta]]，把它们的圆点向后推过 [[M: X]] 变为 [[M: A \to \alpha X \bullet \beta]] 组成集合 [[M: J]]，再计算 <strong>[[M: \text{GOTO}(I, X) = \text{CLOSURE}(J)]]</strong>（若 [[M: J]] 为空则无转移边）。</li>
  </ul>
</div>
""" + alert_box("warning", "原课件勘误（Lec08 Slide 13）", "<p>Slide 13 原 PPT 公式文本中因数学公式编辑器脱漏，<code>F → •(E)</code> 被渲染成了缺少括号的 <code>F → •E</code>（而在 Slide 18/19 的图表里均正确写为 <code>F → (•E)</code> 和 <code>F → •(E)</code>）。本讲复习资料均以正确的 <code>F → •(E)</code> 为准。</p>") + r"""

<h3 id="lec08-dfa">3.3 【构造阶段完整实算 1】12 状态项目集族与 DFA（Slide 14–19） """ + ppt_btn("Lec08", 15) + r"""</h3>
<p>从 <code>C = { I₀ }</code> 出发，不断对尚未展开的状态尝试所有出现在圆点后的符号 <code>X</code>，若所得非空项目集已存在（看内核项即知！）则直接连回旧状态，否则赋予新编号 <code>Iₖ</code>。下面展示由 <code>algo_verifier.py</code> 严格对齐 Slide 18–19 生成的 12 个状态明细及 DFA 图：</p>
""" + states_tbl_html + svg_dfa12 + r"""

<h3 id="lec08-slr-table">3.4 SLR(1) 分析表构表四规则与全表核验（Slide 20–23） """ + ppt_btn("Lec08", 20) + r"""</h3>
<div class="concept-card">
  <p><strong>SLR(1) 构表规则（按每条状态 [[M: I_i]] 逐一扫描）：</strong></p>
  <ol>
    <li><strong>移进规则（Shift）</strong>：若 [[M: A \to \alpha \bullet a \beta \in I_i]]（其中 [[M: a]] 为<strong>终结符</strong>），且 [[M: \text{GOTO}(I_i, a) = I_j]]，则置 <strong>[[M: \text{ACTION}[i, a] = s_j]]</strong>。</li>
    <li><strong>归约规则（Reduce，SLR 的灵魂所在！）</strong>：若完成项目 [[M: A \to \alpha \bullet \in I_i]]（且 [[M: A \neq S']]），设其在原产生式编号为 [[M: k]]，则<strong>只对所有 [[M: a \in \text{FOLLOW}(A)]]</strong> 置 <strong>[[M: \text{ACTION}[i, a] = r_k]]</strong>。（<em>为什么不能整行乱填？如状态 <code>I₂</code> 同时含完成项 <code>E→T•</code> 和移进项 <code>T→T•*F</code>：因为 <code>* ∉ FOLLOW(E)={+,),$}</code>，故 <code>ACTION[2,*]=s7</code> 而 <code>ACTION[2,+]=r2</code>，完美错开冲突！</em>）</li>
    <li><strong>接受规则（Accept）</strong>：若 [[M: S' \to S \bullet \in I_i]]，则置 <strong>[[M: \text{ACTION}[i, \$] = \text{acc}]]</strong>。</li>
    <li><strong>GOTO 规则</strong>：对每个非终结符 [[M: A]]，若 [[M: \text{GOTO}(I_i, A) = I_j]]，则置 <strong>[[M: \text{GOTO}[i, A] = j]]</strong>。</li>
    <li><strong>空表项</strong>：其余未填入的格子全部代表 <code>Syntax Error</code>。若出现任何格子的多重赋值，则宣布该文法<strong>不是 SLR(1) 文法</strong>。</li>
  </ol>
</div>
<p><strong>逐行对照核验表（共 12 行，已与 <a href="Lec07_Bottom_Up_Parsing.html#lec07-trace">Lec07</a> 运行表完全对齐）：</strong></p>
""" + slr_tbl_html + r"""

<h3 id="lec08-eps-example">3.5 【构造+使用完整实算 2】含 ε 产生式 SLR(1) 实战 """ + ppt_btn("Lec08", 6) + r"""</h3>
<p><strong>【补充强化例题】</strong>考虑含 <code>ε</code> 产生式的文法：(1) <code>S → A b</code>，(2) <code>A → a A</code>，(3) <code>A → ε</code>（增广 0 号 <code>S' → S</code>）。注意 <code>A → ε</code> 的项目写为 <code>A → •</code>，一经闭包产生就立即成为完成项目！</p>
<ol>
  <li><strong>求 FOLLOW</strong>：<code>FOLLOW(S) = {$}</code>；由 <code>S → Ab</code> 与 <code>A → aA</code> 得 <code>FOLLOW(A) = {b}</code>。</li>
  <li><strong>构造 6 状态 DFA（<code>algo_verifier.py</code> 实算）</strong>：</li>
</ol>
""" + eps_states_html + r"""
<p><strong>分析表与冲突检查</strong>：观察 <code>I₀</code>（含 <code>A→•</code> 与 <code>A→•aA</code>）和 <code>I₃</code>（同上）：移进在 <code>a</code> 列写 <code>s3</code>，归约 <code>r3(A→ε)</code> 只写在 <code>FOLLOW(A)={b}</code> 列！<code>a</code> 与 <code>b</code> 互不相交，因此<strong>无任何冲突，是合法 SLR(1) 文法</strong>！</p>
""" + eps_tbl_html + r"""
<p><strong>【使用阶段】追踪正确串 <code>ab$</code> 与错误串 <code>ba$</code>：</strong></p>
""" + _render_trace_table(tr_ab) + r"""
<p><strong>错误串 <code>ba$</code> 在 Step 2 精准拦截：</strong></p>
""" + _render_trace_table(tr_err_ba, highlight_err=True) + r"""

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec08-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong><code>CLOSURE</code> 展开只做一层忘了迭代</strong>：如 <code>E'→•E</code> 展开了 <code>E→•T</code> 后就停手，忘了 <code>T</code> 还能继续展开出 <code>F</code> 甚至 <code>id</code> 和 <code>(</code>。口诀：<strong>“只要圆点紧挨非终结符，展开到死为止！”</strong></li>
  <li><strong>把非内核项算漏导致错判为“新状态”</strong>：判断新状态是否已存在时，<strong>只比对整个集合（或内核项）</strong>。例如 <code>GOTO(I₆, ()</code> 得到内核 <code>F→(•E)</code>，经闭包展开刚好就是已有状态 <code>I₄</code>，千万别另开 <code>I₁₂</code>！</li>
  <li><strong>归约 <code>r_k</code> 忘了查 <code>FOLLOW(A)</code> 或错把 <code>E'→E•</code> 也当普通归约</strong>：<code>E'→E•</code> 只在 <code>$</code> 列填 <code>acc</code>；其他完成项只填在 <code>FOLLOW(LHS)</code> 列！</li>
  <li><strong>处理 <code>A → ε</code> 时忘了生成 <code>A → •</code></strong>：因为没有圆点可移动，它绝对不能从别的项目移进得到，<strong>只能通过 <code>CLOSURE</code> 出现，且在出现它的每个状态（如 <code>I₀, I₃</code>）都要把 <code>r3</code> 填入 <code>FOLLOW(A)</code> 列！</strong></li>
</ol>

<!-- ==================== MODULE 5: 解题方法与标准作答步骤 ==================== -->
<h2 id="lec08-method">5. 解题方法与标准作答步骤</h2>
<ol>
  <li><strong>增广与编号</strong>：写 <code>0: S' → S</code> 并为原产生式顺序编号 <code>1..p</code>。</li>
  <li><strong>算 FOLLOW</strong>：提前用 Lec06 规则把所有非终结符的 <code>FOLLOW</code> 集算准确。</li>
  <li><strong>造 I₀ 与工作队列</strong>：算出 <code>I₀ = closure({S'→•S})</code>，按广度优先列出每个状态在所有圆点后符号 <code>X</code> 的 <code>goto</code>，每次写明“核项 → 闭包后 → 新态/复用态 Iₖ”。</li>
  <li><strong>逐状态填表</strong>：移进填终结符列 <code>s_j</code>；<code>GOTO</code> 填非终结符列 <code>j</code>；完成项填 <code>FOLLOW(LHS)</code> 列 <code>r_k</code>；<code>S'→S•</code> 填 <code>$</code> 列 <code>acc</code>。</li>
  <li><strong>双格复查</strong>：核对是否存在同一格内同时出现 <code>s_j</code> 与 <code>r_k</code>（S-R 冲突）或两个不同 <code>r_k</code>（R-R 冲突）。</li>
</ol>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec08-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（Slide 12 原题计算闭包）</strong>：在表达式文法中，手动计算 <code>closure({[E → E • + T]})</code> 与 <code>closure({[E → E + • T]})</code>，为什么结果大小截然不同？</p>
""" + answer_details(r"""
<ul>
  <li><code>closure({[E → E • + T]})</code>：圆点后面是<strong>终结符 <code>+</code></strong>，不是非终结符，没有任何规则可展开，因此结果就是它自己这 1 项：<code>{E → E • + T}</code>。</li>
  <li><code>closure({[E → E + • T]})</code>：圆点后面是<strong>非终结符 <code>T</code></strong>，依次触发展开 <code>T</code> 的产生式 <code>T→•T*F | •F</code>，进而又因 <code>•F</code> 触发 <code>F→•(E) | •id</code>，共得到 5 个项目（即状态 <code>I₆</code>）。</li>
</ul>
""") + r"""

<p><strong>练习 2（辨析转移复用）</strong>：在表达式自动机中，为什么 <code>GOTO(I₆, F)</code> 会回到老状态 <code>I₃</code>，而 <code>GOTO(I₇, F)</code> 却产生新状态 <code>I₁₀</code>？</p>
""" + answer_details(r"""
<p><code>I₆</code> 中圆点在 <code>F</code> 前的项目是 <code>T → • F</code>，移动圆点后内核为 <code>{T → F •}</code>，这正是 <code>I₃</code>！而 <code>I₇</code> 中圆点在 <code>F</code> 前的项目是 <code>T → T * • F</code>，移动圆点后内核为 <code>{T → T * F •}</code>，此前从未出现过，故创建新状态 <code>I₁₀</code>。</p>
""") + r"""

<p><strong>练习 3（为什么 SLR Table 没有在 I₂ 发生冲突）</strong>：<code>I₂ = {E → T •, T → T • * F}</code> 既有完成项又有移进项 <code>*</code>，为什么它仍然不构成冲突？</p>
""" + answer_details(r"""
<p><code>E → T •</code> 按 SLR(1) 规则只把 <code>r2</code> 填入 <code>FOLLOW(E) = {+, ), $}</code> 三列；而移进项只把 <code>s7</code> 填入 <code>*</code> 列。由于 <code>* ∉ FOLLOW(E)</code>，两类表项所在列彻底错开，不发生任何重叠！（在 Lec09 你会看到 LR(0) 会在此格冲突，正是 <code>FOLLOW(E)</code> 救了 <code>I₂</code>。）</p>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec08-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>操作 / 对象</th><th>核心要点</th></tr></thead>
  <tbody>
    <tr><td>增广文法 <code>S'→S</code></td><td>唯一标记“全串完毕可以接受”的顶层界碑，只出现一次 <code>acc</code>。</td></tr>
    <tr><td><code>CLOSURE(I)</code></td><td>看到 <code>•B</code>（B∈N），就反复把所有 <code>B→•γ</code> 拉进来，直到闭合成不动点。</td></tr>
    <tr><td><code>GOTO(I, X)</code></td><td><code>closure({A→αX•β | A→α•Xβ ∈ I})</code>，用内核项比对决定复用还是新建。</td></tr>
    <tr><td><code>SLR(1)</code> 归约条件</td><td>仅当 <code>a ∈ FOLLOW(A)</code> 时，在 <code>ACTION[i, a]</code> 填 <code>r(A→α)</code>。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec08-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06</a> &amp; <a href="Lec07_Bottom_Up_Parsing.html">Lec07</a></strong>：把 Lec06 的 <code>FOLLOW</code> 与 Lec07 预置的表连接成自动构表闭环。</li>
  <li><strong>下启 <a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a></strong>：SLR(1) 虽然消除了表达式文法的冲突，但在面对指针语法等上下文敏感左值时仍然会力不从心，从而引出 LR(1) 与 LALR(1)。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 24</td><td>Cover / Outline / End</td><td>路线图留痕。</td></tr>
    <tr><td>Slide 3–6</td><td>SLR(1) Overview / Augmented Grammar / LR(0) Items</td><td>对应 3.1 节：增广文法作用、项目记号及 <code>A→•</code>。</td></tr>
    <tr><td>Slide 7–14</td><td>Closure / Goto / Examples</td><td>对应 3.2 节：CLOSURE/GOTO 算法、Slide 12 练习及 Slide 13 勘误 <code>F→•(E)</code>。</td></tr>
    <tr><td>Slide 15–19</td><td>Construct Set of Items / 12-State DFA</td><td>对应 3.3 节：12 状态逐行明细表 + 图 8-1 22 边完整 SVG DFA。</td></tr>
    <tr><td>Slide 20–23</td><td>SLR Parsing Table Construction</td><td>对应 3.4–3.5 节：构表四规则、12 状态表全检与额外 <code>ε</code> 产生式完整实战。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="lec08",
        badge="Lec08",
        short_title="SLR(1) 分析表构造与 LR(0) DFA",
        full_title="Lecture 08 SLR(1) 分析器与 LR(0) 自动机构造",
        source_desc="Lec08 Syntax Analysis - SLR Parser Construction.pptx（共 24 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec08", "label": "Lec08 · SLR Construction", "count": 24}],
        prev_page=("Lec07_Bottom_Up_Parsing.html", "Lec07 自底向上分析"),
        next_page=("Lec09_Other_Bottom_Up_Parsing.html", "Lec09 LR(0)、LR(1) 与 LALR(1)"),
        out_path=OUT_ROOT / "Lec08_SLR_Parser_Construction.html",
    )


# ==============================================================================
# LEC 09: LR(0), LR(1), LALR(1)
# ==============================================================================
def build_lec09() -> None:
    # 1) LR(0) expression conflict table (Slide 3)
    expr_prods = [
        ("E'", ["E"]),
        ("E", ["E", "+", "T"]),
        ("E", ["T"]),
        ("T", ["T", "*", "F"]),
        ("T", ["F"]),
        ("F", ["(", "E", ")"]),
        ("F", ["id"]),
    ]
    states_expr, _, action_lr0_raw, goto_lr0_expr, _ = av.build_lr0_table(
        expr_prods, ["E'", "E", "T", "F"], ["(", "id", "+", "*", ")"]
    )
    assert len(action_lr0_raw[(2, "*")]) > 1 and len(action_lr0_raw[(9, "*")]) > 1
    lr0_expr_tbl_html = _render_lr_table_html(
        len(states_expr), ["id", "+", "*", "(", ")", "$"], ["E", "T", "F"],
        action_lr0_raw, goto_lr0_expr
    )

    # 2) Conflict-free LR(0) grammar: S'->S, S->(L)|a, L->L,S|S
    cf_prods = [
        ("S'", ["S"]),
        ("S", ["(", "L", ")"]),
        ("S", ["a"]),
        ("L", ["L", ",", "S"]),
        ("L", ["S"]),
    ]
    cf_states, cf_trans, cf_act, cf_goto, cf_rhs = av.build_lr0_table(
        cf_prods, ["S'", "S", "L"], ["(", ")", "a", ","]
    )
    assert len(cf_states) == 9
    assert all(len(v) <= 1 for v in cf_act.values())
    ok_cf, tr_cf = av.trace_lr(cf_prods, cf_act, cf_goto, cf_rhs, ["(", "a", ",", "a", ")"])
    assert ok_cf

    cf_state_rows = []
    for i, st in enumerate(cf_states):
        items_s = "; ".join(f"<code>{html.escape(_fmt_lr_item(cf_prods[p], d))}</code>" for p, d in sorted(st))
        outs = ", ".join(f"<code>{html.escape(sym)}→I<sub>{dst}</sub></code>" for (src, sym), dst in sorted(cf_trans.items()) if src == i) or "—"
        cf_state_rows.append(f"<tr><td><strong>I<sub>{i}</sub></strong></td><td>{items_s}</td><td>{outs}</td></tr>")
    cf_states_html = (
        '<div class="table-wrap"><table>'
        "<thead><tr><th>状态</th><th>LR(0) 项目集</th><th>转移边</th></tr></thead>"
        f"<tbody>{''.join(cf_state_rows)}</tbody></table></div>"
    )
    cf_tbl_html = _render_lr_table_html(len(cf_states), ["(", ")", "a", ",", "$"], ["S", "L"], cf_act, cf_goto)
    cf_trace_html = _render_trace_table(tr_cf)

    # 3) Pointer grammar Slide 4-8: S'->S, S->L=R|R, L->*R|id, R->L
    ptr_prods = [
        ("S'", ["S"]),
        ("S", ["L", "=", "R"]),
        ("S", ["R"]),
        ("L", ["*", "R"]),
        ("L", ["id"]),
        ("R", ["L"]),
    ]
    ptr_states_slr, ptr_trans_slr, ptr_follow, ptr_act_slr, ptr_goto_slr, _ = av.build_slr_table(
        ptr_prods, ["S'", "S", "L", "R"], ["=", "*", "id"], "S"
    )
    assert len(ptr_act_slr.get((2, "="), [])) > 1, "Expected SLR conflict at (2, '=')"

    ptr_lr1_states, ptr_lr1_trans, ptr_lr1_act, ptr_lr1_goto = av.build_lr1_automaton(
        ptr_prods, ["S'", "S", "L", "R"], ["=", "*", "id"]
    )
    assert len(ptr_lr1_states) == 14
    assert all(len(v) <= 1 for v in ptr_lr1_act.values()), "LR(1) should have no conflicts"

    # Summarize key split LR(1) states showing how LR(1) separates R->L•,$ from R->L•,=
    lr1_key_rows = []
    for i, st in enumerate(ptr_lr1_states):
        items_s = "<br/>".join(f"<code>{html.escape(_fmt_lr1_item(ptr_prods[p], d, la))}</code>" for p, d, la in sorted(st))
        outs = ", ".join(f"<code>{html.escape(sym)}→I<sub>{dst}</sub></code>" for (src, sym), dst in sorted(ptr_lr1_trans.items()) if src == i) or "—"
        lr1_key_rows.append(f"<tr><td><strong>I<sub>{i}</sub></strong></td><td>{items_s}</td><td>{outs}</td></tr>")
    lr1_states_html = (
        '<div class="table-wrap"><table>'
        "<thead><tr><th>LR(1) 状态</th><th>完整项目集 [项目, 前瞻]</th><th>出边</th></tr></thead>"
        f"<tbody>{''.join(lr1_key_rows)}</tbody></table></div>"
    )

    # SVG 1: 9-state conflict-free LR(0) DFA
    svg_cf_dfa = svg_figure(
        r"""
<defs>
  <marker id="arr9" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <path d="M0,0 L8,3 L0,6 z" fill="#475569"/>
  </marker>
</defs>
<circle cx="80" cy="115" r="21" fill="#dbeafe" stroke="#2563eb" stroke-width="2.4"/>
<text x="80" y="120" text-anchor="middle" font-size="13" font-weight="700">I₀</text>

<circle cx="210" cy="50" r="19" fill="#dcfce7" stroke="#16a34a" stroke-width="2.2"/>
<text x="210" y="55" text-anchor="middle" font-size="13" font-weight="700">I₁</text>
<text x="210" y="24" text-anchor="middle" font-size="10" fill="#15803d">acc ($)</text>

<circle cx="210" cy="120" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="210" y="125" text-anchor="middle" font-size="13" font-weight="700">I₂</text>

<circle cx="210" cy="195" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="210" y="200" text-anchor="middle" font-size="13" font-weight="700">I₃</text>

<circle cx="375" cy="120" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="375" y="125" text-anchor="middle" font-size="13" font-weight="700">I₄</text>

<circle cx="375" cy="195" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="375" y="200" text-anchor="middle" font-size="13" font-weight="700">I₅</text>

<circle cx="525" cy="55" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="525" y="60" text-anchor="middle" font-size="13" font-weight="700">I₆</text>

<circle cx="525" cy="155" r="19" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="525" y="160" text-anchor="middle" font-size="13" font-weight="700">I₇</text>

<circle cx="675" cy="155" r="19" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="675" y="160" text-anchor="middle" font-size="13" font-weight="700">I₈</text>

<!-- edges from I0 -->
<line x1="99" y1="104" x2="189" y2="59" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="135" y="74" font-size="12" font-weight="700" fill="#1d4ed8">S</text>
<line x1="101" y1="116" x2="188" y2="119" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="145" y="112" font-size="12" font-weight="700" fill="#0f766e">(</text>
<line x1="98" y1="127" x2="189" y2="184" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="135" y="170" font-size="12" font-weight="700" fill="#0f766e">a</text>

<!-- from I2 -->
<line x1="229" y1="120" x2="353" y2="120" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="292" y="113" font-size="12" font-weight="700" fill="#1d4ed8">L</text>
<line x1="227" y1="130" x2="355" y2="185" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="295" y="152" font-size="12" font-weight="700" fill="#1d4ed8">S</text>
<path d="M221,102 C250,68 250,152 225,134" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr9)"/>
<text x="252" y="96" font-size="12" font-weight="700" fill="#0f766e">(</text>
<line x1="210" y1="139" x2="210" y2="173" stroke="#475569" stroke-width="1.4" marker-end="url(#arr9)"/>
<text x="197" y="160" font-size="12" font-weight="700" fill="#0f766e">a</text>

<!-- from I4 -->
<line x1="393" y1="112" x2="504" y2="63" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="445" y="79" font-size="12" font-weight="700" fill="#0f766e">)</text>
<line x1="393" y1="125" x2="504" y2="151" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="448" y="131" font-size="12" font-weight="700" fill="#0f766e">,</text>

<!-- from I7 -->
<line x1="544" y1="155" x2="653" y2="155" stroke="#475569" stroke-width="1.5" marker-end="url(#arr9)"/>
<text x="598" y="147" font-size="12" font-weight="700" fill="#1d4ed8">S</text>
<path d="M510,171 C435,245 315,240 227,134" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr9)"/>
<text x="435" y="215" font-size="12" font-weight="700" fill="#0f766e">(</text>
<path d="M518,174 C450,260 300,260 225,209" fill="none" stroke="#475569" stroke-width="1.3" marker-end="url(#arr9)"/>
<text x="365" y="246" font-size="12" font-weight="700" fill="#0f766e">a</text>
""",
        "图 9-1：无冲突 LR(0) 经典文法 S'→S, S→(L)|a, L→L,S|S 的 9 状态完整 DFA",
        width=760,
        height=265,
    )

    # SVG 2: Grammar hierarchy
    svg_hier = svg_figure(
        r"""
<ellipse cx="380" cy="145" rx="345" ry="130" fill="#f8fafc" stroke="#94a3b8" stroke-width="2" stroke-dasharray="6 4"/>
<text x="380" y="34" text-anchor="middle" font-size="13" font-weight="700" fill="#475569">全部上下文无关文法 (CFG，含二义与非确定性文法)</text>

<ellipse cx="380" cy="155" rx="285" ry="102" fill="#eff6ff" stroke="#2563eb" stroke-width="2.2"/>
<text x="380" y="72" text-anchor="middle" font-size="13" font-weight="700" fill="#1d4ed8">LR(1) 文法 ≈ 全部确定性 CFG (DCFG)</text>

<ellipse cx="380" cy="165" rx="220" ry="78" fill="#dcfce7" stroke="#16a34a" stroke-width="2.2"/>
<text x="380" y="104" text-anchor="middle" font-size="12.5" font-weight="700" fill="#15803d">LALR(1)（合并同心核，实用工具 Yacc/Bison 默认）</text>

<ellipse cx="340" cy="175" rx="145" ry="52" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="340" y="140" text-anchor="middle" font-size="12" font-weight="700" fill="#b45309">SLR(1)（查 FOLLOW 归约）</text>

<ellipse cx="290" cy="185" rx="72" ry="27" fill="#fee2e2" stroke="#dc2626" stroke-width="2"/>
<text x="290" y="190" text-anchor="middle" font-size="12" font-weight="700" fill="#b91c1c">LR(0)</text>

<ellipse cx="485" cy="175" rx="88" ry="38" fill="rgba(168,85,247,0.12)" stroke="#9333ea" stroke-width="2" stroke-dasharray="4 3"/>
<text x="485" y="179" text-anchor="middle" font-size="12" font-weight="700" fill="#7e22ce">LL(1)</text>
<text x="485" y="196" text-anchor="middle" font-size="10.5" fill="#7e22ce">(与 LR(0)/SLR 有重叠且真含于 LR(1))</text>
""",
        "图 9-2：自顶向下与自底向上文法类严格包含关系：LR(0) ⊂ SLR(1) ⊂ LALR(1) ⊂ LR(1)，且 LL(1) ⊂ LR(1)",
        width=760,
        height=290,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h2 id="lec09-obj">1. 学习目标与本讲路线图 """ + ppt_btn("Lec09", 1) + r"""</h2>
<ul>
  <li>掌握 <strong>LR(0)</strong> 的无前瞻整行归约规则，并能够独立验证经典无冲突 LR(0) 文法 <code>S'→S, S→(L)|a, L→L,S|S</code> 与冲突事例。</li>
  <li>深刻理解 <strong>SLR(1) 为什么依然会在指针文法 <code>S→L=R|R</code> 上产生 Shift-Reduce 冲突</strong>（因为全局 <code>FOLLOW(R)</code> 太粗糙，分不清当前 <code>L</code> 出现在 <code>=</code> 左边还是 <code>*</code> 后面）。</li>
  <li>掌握 <strong>LR(1) 项目 <code>[A→α•β, a]</code></strong>、带前瞻传播的 <code>CLOSURE₁ / GOTO₁</code> 算法，并看懂指针文法的 14 状态无冲突自动机。</li>
  <li>理解 <strong>LALR(1) 同心核合并</strong> <code>[A→α•β, a|b]</code> 的动机、为何极大缩小状态表却几乎不损能力，以及可能产生 Reduce-Reduce 冲突的边界。</li>
</ul>
""" + km_flow([
            ("1. LR(0) 极端简化", "省略 FOLLOW，整行填 rk（仅极简文法无冲突）"),
            ("2. SLR(1) 漏洞", "指针文法 I₂ 遇 = 发生 S-R 冲突"),
            ("3. LR(1) 精确制导", "把允许的前瞻符绑定进每个项目里"),
            ("4. LALR(1) 折中", "合并同心核，压缩状态数且不新造 S-R"),
            ("5. 四家族全横向对比", "能力排序：LR(0) ⊂ SLR ⊂ LALR ⊂ LR(1)"),
        ]) + r"""

<!-- ==================== MODULE 2: 前置知识与衔接 ==================== -->
<h2 id="lec09-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li><strong>上承 <a href="Lec08_SLR_Parser_Construction.html">Lec08（LR(0) 项目集 DFA 与 SLR 填表）</a></strong>：Lec08 只用到了 LR(0) 项目集 DFA；本讲看清楚“用同一张 DFA 可以按 LR(0) 填，也可以按 SLR(1) 填”，而要彻底解决 SLR(1) 的盲区，就必须升级项目集本身。</li>
</ul>

<!-- ==================== MODULE 3: 主体精讲 ==================== -->
<h2 id="lec09-body">3. LR 四大家族演进全精讲</h2>

<h3 id="lec09-lr0">3.1 LR(0) 构表规则：表达式冲突 vs 真正无冲突 LR(0) 正例（Slide 2–3） """ + ppt_btn("Lec09", 2) + r"""</h3>
<div class="concept-card">
  <p><strong>1. LR(0) 构表规则（Slide 2）</strong>：直接复用 Lec08 的 LR(0) DFA，移进、accept、GOTO 与 SLR 完全相同；唯一区别在<strong>归约规则</strong>：<strong>彻底省略 <code>FOLLOW</code> 集合！只要 [[M: A \to \alpha \bullet \in I_i]]（且 [[M: A \neq S']]），就把 <code>r_k</code> 填满状态 [[M: I_i]] 的整行所有终结符和 <code>$</code> 列！</strong></p>
  <p><strong>2. 这就是名称里 <code>(0)</code> 的真正含义</strong>：归约决策不向前看 0 个输入符号（哪怕接下来是合法的 <code>*</code> 也盲目归约！只有当前格子需决策 <code>shift</code> 还是 <code>error</code> 时才用输入列区分布局）。因此，只要任何一个状态同时包含<strong>完成项</strong>和<strong>任意移进项</strong>（或 2 个完成项），LR(0) 就立刻爆发冲突！</p>
  <p><strong>3. Slide 3 反例验证：表达式文法在 LR(0) 下直接炸掉的两个格子</strong>：<br/>
  观察下文表格中<strong>状态 <code>I₂</code></strong>（含完成项 <code>E→T•</code> 和移进项 <code>T→T•*F</code>）与<strong>状态 <code>I₉</code></strong>（含 <code>E→E+T•</code> 和 <code>T→T•*F</code>）：由于 <code>r2</code> 和 <code>r1</code> 被强制填满整行，在 <code>*</code> 列上与原有的移进项 <code>s7</code> 迎面相撞，产生两处 <strong>Shift-Reduce 冲突 <code>s7/r2</code> 与 <code>s7/r1</code></strong>！</p>
</div>
""" + lr0_expr_tbl_html + r"""

<p><strong>【补充完整正例】真正无冲突的 LR(0) 文法：<code>S'→S</code>，(1) <code>S→(L)</code>，(2) <code>S→a</code>，(3) <code>L→L,S</code>，(4) <code>L→S</code></strong>（<code>algo_verifier.py</code> 实算，9 个状态全无冲突）：</p>
""" + cf_states_html + svg_cf_dfa + cf_tbl_html + r"""
<p><strong>用上面 LR(0) 表跑通输入串 <code>(a,a)$</code> 的双栈轨迹：</strong></p>
""" + answer_details(cf_trace_html, "点击展开 (a,a)$ 在无冲突 LR(0) 表上的 12 步完整双栈运行轨迹") + r"""

<h3 id="lec09-slr-conflict">3.2 SLR(1) 的阿喀琉斯之踵：指针赋值文法冲突（Slide 4–6） """ + ppt_btn("Lec09", 4) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 为什么 SLR(1) 还会冲突（Slide 4）？</strong><br/>
  考察下面这段简化的 C 语言指针左值赋值文法（本身是<strong>完全无二义</strong>的）：</p>
  [[D: (0)\; S' \to S,\quad (1)\; S \to L = R,\quad (2)\; S \to R,\quad (3)\; L \to * R,\quad (4)\; L \to \text{id},\quad (5)\; R \to L]]
  <ul>
    <li>构造 <code>I₀ = closure({S'→•S}) = {S'→•S, S→•L=R, S→•R, L→•*R, L→•id, R→•L}</code>。</li>
    <li>计算 <code>GOTO(I₀, L)</code>：得到状态 <strong><code>I₂ = {S → L • = R, R → L •}</code></strong>！</li>
    <li>问题来了：在 SLR(1) 中，<code>R → L •</code> 看的是全局集合 <code>FOLLOW(R)</code>。由于存在产生式 <code>S → L = R</code>，所以全局上 <code>FOLLOW(R)</code> 会传承 <code>FOLLOW(S) = {$}</code>；<strong>同时 <code>L → *R</code> 又让 <code>*R</code> 在作为左值时（<code>S → L = R</code>）后面可以出现 <code>=</code>，于是 <code>= ∈ FOLLOW(L)</code>，再经过 <code>R → L</code> 或 <code>L→*R</code> 传给 <code>FOLLOW(R) = {=, $}</code>！</strong></li>
    <li>结果在 <code>I₂</code> 遇到 <code>=</code> 时：既能移进（<code>S → L • = R</code> 需要吃掉 <code>=</code>），<code>=</code> 又恰好躺在全局 <code>FOLLOW(R)</code> 里允许触发归约 <code>r5(R → L)</code>——于是 <strong><code>ACTION[2, =]</code> 爆发 Shift-Reduce 冲突！</strong></li>
  </ul>
  <p><strong>2. 深刻本质剖析（Slide 5–6）</strong>：为什么全局 <code>FOLLOW(R)</code> 在误导分析器？</p>
  <ul>
    <li>从 <code>I₀</code> 刚刚读完开头第一个 <code>L</code> 进入 <code>I₂</code> 时，<strong>栈底根本没有任何前缀 <code>*</code></strong>！当前如果看到 <code>=</code>，这必定是顶层赋值号左边 <code>S → L = R</code>，<strong>绝不可能是先规约成 <code>R</code>（如果把 <code>L</code> 归约为 <code>R</code>，后面还能跟 <code>=</code> 吗？完全不存在 <code>R = ...</code> 这种句子！因此在这种情况下 <code>r5</code> 是非法的！）</strong></li>
    <li>真正需要“归约 <code>R → L</code> 然后紧接着看 <code>=</code>”的场景（Slide 6 例串 <code>*id = id</code>）：栈顶是 <code>* L</code>（已经读过了 <code>*</code>），把 <code>L</code> 归约为 <code>R</code> 后刚好凑成 <code>L → *R</code> 的右部，再归约成 <code>L</code>，才轮到见 <code>=</code>！</li>
  </ul>
</div>
""" + answer_details(r"""
<p><strong>Slide 6 示例 <code>* id = id</code> 的正确句柄演示</strong>（圆点位置表归约历史栈底）：</p>
<pre>• * id = id
⇒ * • id = id        (shift *)
⇒ * id • = id        (shift id)
⇒ * L • = id         (reduce L → id)
⇒ * R • = id         (reduce R → L —— 仅当 L 前面有个 * 时，才允许在 = 前归约为 R!)
⇒ L • = id           (reduce L → * R)
⇒ L = • id           (shift =)
⇒ L = id •           (shift id)
⇒ L = L •            (reduce L → id)
⇒ L = R •            (reduce R → L —— 此时后面必须是 $ 而不是 =!)
⇒ S •                (reduce S → L = R)</pre>
""", "点击展开 Slide 6 输入 *id = id 的完整句柄演进序列") + r"""

<div class="concept-card">
  <p><strong>【补充短例】Reduce-Reduce 冲突长什么样？</strong><br/>
  考虑极简文法 <code>S → A a | B b</code>，<code>A → c</code>，<code>B → c</code>。若状态中含有 <code>{A → c •, B → c •}</code>，且如果是 LR(0)（整行填）或 <code>FOLLOW(A) ∩ FOLLOW(B) ≠ ∅</code>，则同一格同时填了 <code>r(A→c)</code> 与 <code>r(B→c)</code>，即发生 <strong>Reduce-Reduce 冲突</strong>（在 LR 体系中，R-R 冲突通常比 S-R 冲突更危险，常直接表示文法有二义或设计缺陷）。</p>
</div>

<h3 id="lec09-lr1">3.3 LR(1) 项目与带前瞻的 CLOSURE₁ / GOTO₁ 算法（Slide 7–8） """ + ppt_btn("Lec09", 7) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 正式定义（Slide 7）</strong>：为了区分“同一个规则在不同前缀路径后允许跟哪些后续符”，LR(1) 给每条项目都捆绑了一个<strong>只属于这条特定上下文路径的前瞻终结符</strong>（<code>1</code> 个 token，故名 LR(1)）：</p>
  [[D: [A \to \alpha \bullet \beta,\;\; a] \qquad (a \in T \cup \{\$\})]]
  <p>这个 <code>a</code> 只在圆点走到尽头变成完成项 <strong><code>[A → α •, a]</code></strong> 时才起作用：分析器<strong>只有当下一个输入刚好等于这个 <code>a</code> 时才允许用 <code>A → α</code> 归约</strong>，彻底摆脱粗糙的全局 <code>FOLLOW(A)</code>！</p>
  <p><strong>2. 【补充精确算法】<code>CLOSURE₁(I)</code> 与 <code>GOTO₁(I, X)</code> 规则</strong>：</p>
  <ul>
    <li><strong>起始项目</strong>：<code>{[S' → •S, $]}</code>（整个程序结束后唯一允许的结束符当然只有 <code>$</code>）。</li>
    <li><strong><code>CLOSURE₁(I)</code> 扩展规则</strong>：若存在项目 <strong><code>[A → α • B β, a]</code></strong>（其中 [[M: B \in N]]），则对每一条产生式 [[M: B \to \gamma]]，以及<strong>每一个终结符 [[M: b \in \text{FIRST}(\beta a)]]</strong>，将项目 <strong><code>[B → •γ, b]</code></strong> 加入闭包！
      <br/><em>直觉解释</em>：展开完 <code>B</code> 后，紧随其后的尾巴是 <code>βa</code>，所以刚从 <code>B</code> 出来的第一个字符必定落在 <code>FIRST(βa)</code> 里！</li>
    <li><strong><code>GOTO₁(I, X)</code></strong>：与 LR(0) 相同，仅移动圆点越过 <code>X</code> 并保持原 lookahead <code>a</code> 不变，再求 <code>CLOSURE₁</code>。</li>
    <li><strong>LR(1) 构表</strong>：唯一修改是归约规则——见到完成项 <code>[A → α •, a]</code> 时，<strong>只填 <code>ACTION[i, a] = r_k</code></strong>！</li>
  </ul>
  <p><strong>3. 对指针文法的精准解围（<code>algo_verifier.py</code> 实算 14 状态全列）</strong>：<br/>
  看下方由程序实算的 14 个状态：状态 <strong><code>I₂</code></strong> 里只有 <code>[S→L•=R, $]</code> 和 <code>[R→L•, $]</code>（根本没有 <code>=</code>！因为从 <code>S'→•S</code> 推到 <code>R</code> 时 <code>β</code> 为空且外层前瞻是 <code>$</code>）；而读过 <code>*</code> 后到达状态 <strong><code>I₆</code></strong>、再识别出 <code>L</code> 进入的状态 <strong><code>I₈</code></strong> 里只有 <code>[R→L•, =|$]</code>（没有 <code>S→L•=R</code>！）。两个核心在 LR(1) 里干净分家，<code>=</code> 列冲突完全消失！</p>
</div>
""" + answer_details(lr1_states_html, "点击展开指针文法经过 algo_verifier 实算的完整 14 个 LR(1) 状态项目集") + r"""

<h3 id="lec09-lalr">3.4 LALR(1) 同心核合并与四家族全面对比（Slide 8–10） """ + ppt_btn("Lec09", 9) + r"""</h3>
<div class="concept-card">
  <p><strong>1. LALR(1)（Look-Ahead LR）的工程动机（Slide 9–10）</strong>：<br/>
  工业界真实编程语言的 LR(1) 自动机动辄拥有数千个状态，表体积庞大；但仔细观察会发现，其中大量状态长得“完全一样（圆点位置和产生式全部相同，即拥有相同的 <strong>LR(0) Core（同心核）</strong>）”，仅仅是逗号后面的 lookahead 集合不同（例如状态 <code>i: [A→α•β, a]</code> 与状态 <code>j: [A→α•β, b]</code>）。</p>
  <p><strong>2. LALR(1) 合并规则</strong>：将所有拥有<strong>完全相同 LR(0) 核心项目集</strong>的 LR(1) 状态直接合并成一个状态，并将对应项目的前瞻集合并成 <strong><code>[A → α • β, a | b]</code></strong>！这使得 LALR(1) 的状态数永远<strong>完全等于 SLR(1) / LR(0) 的状态数</strong>（比如 C 语言仅需几百个状态而非几千个），且被 Yacc / Bison / CUP 等经典生成器设为默认引擎。</p>
  <p><strong>3. 辨析 Slide 9–10 与严格 LR(1) 计算结果</strong>：<br/>
  Slide 9 举例说把 <code>R→L•, =</code> 与 <code>R→L•, $</code> 合并成 <code>R→L•, =|$</code>。在真实的 14 状态指针文法 DFA（见上方折叠表）中：<strong><code>I₂</code> 的核是 <code>{S→L•=R, R→L•}</code>（2 条）</strong>，而仅含 <code>{R→L•}</code>（1 条）的是状态 <strong><code>I₈ = {[R→L•, =], [R→L•, $]}</code></strong>（其实它与另一个仅在赋值号右侧出现的 <strong><code>I₁₃ = {[R→L•, $]}</code></strong> 才真正同心核！）。合并 <code>I₈</code> 与 <code>I₁₃</code> 后，合并态仍只包含 <code>R→L•</code> 而不含 <code>S→L•=R</code>，因此<strong>指针文法同样是无冲突 LALR(1) 文法</strong>！</p>
  <p><strong>4. 合并的代价（边界定理）</strong>：<br/>
  合并同心核<strong>绝对不会新产生任何 Shift-Reduce 冲突</strong>（因为 S-R 冲突需要移进项前瞻与归约项相同，如果合并后出现，必定在合并前某一个状态里已经同时有该移进项核心与该前瞻归约项）；但合并<strong>有可能在原本无冲突的 LR(1) 文法中引入新的 Reduce-Reduce 冲突</strong>（如果两个不同产生式原本把归约符号分别错开分配在两个同心状态中）。</p>
</div>
""" + svg_hier + r"""

<div class="table-wrap"><table>
  <thead><tr><th>分析器</th><th>依据的信息（项目形式）</th><th>归约 <code>A→α•</code> 填表范围</th><th>状态规模</th><th>能力定位与冲突类型</th></tr></thead>
  <tbody>
    <tr><td><strong>LR(0)</strong></td><td>仅圆点位置 <code>A→α•β</code></td><td>无条件填满整行终结符 + <code>$</code></td><td>最少（同 SLR）</td><td>最弱；极易产生 S-R / R-R 冲突</td></tr>
    <tr><td><strong>SLR(1)</strong></td><td>LR(0) 项 + 全局 <code>FOLLOW</code></td><td>填 <code>FOLLOW(A)</code> 列</td><td>最少（表达式 12 态）</td><td>强于 LR(0)；会因 <code>FOLLOW</code> 过宽产生伪 S-R</td></tr>
    <tr><td><strong>LALR(1)</strong></td><td>合并同心核 <code>[A→α•β, a|b]</code></td><td>填该项目绑定的合并 lookahead</td><td><strong>等于 SLR(1)！</strong></td><td>工业标准；不会新造 S-R，极少数新造 R-R</td></tr>
    <tr><td><strong>LR(1)</strong></td><td>精确路径项 <code>[A→α•β, a]</code></td><td>仅填该项自带的精确 <code>a</code></td><td>最多（易状态爆炸）</td><td>几乎覆盖全部 DCFG；仍有二义文法或需 LR(2)</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec09-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>以为 SLR(1) 无敌或能靠消左递归解决全部冲突</strong>：即使像指针文法这样完全无二义、无公共左因子的文法，SLR(1) 一样会因全局 <code>FOLLOW</code> 在 <code>I₂</code> 撞车。</li>
  <li><strong>计算 <code>CLOSURE₁([A→α•Bβ, a])</code> 时忘写后面的 <code>a</code></strong>：当 [[M: \beta]] 可空（或根本为空）时，正是外层前瞻 <code>a</code> 穿透进来变成了内层项目的 lookahead（<code>FIRST(ε·a) = {a}</code>）！</li>
  <li><strong>混淆 LALR(1) 的“不新造 S-R 冲突”与“绝无新冲突”</strong>：LALR 合并同心核确实保证不新造 S-R，但<strong>可能新造 R-R 冲突</strong>。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法与标准作答步骤 ==================== -->
<h2 id="lec09-method">5. 解题方法与标准作答步骤</h2>
<ol>
  <li><strong>判定 LR(0) 是否冲突</strong>：先构出 DFA，只要任意状态满足“<code>完成项 + 任意其他移进或完成项</code>”即刻判定非 LR(0)；否则填满整行即可直接成功。</li>
  <li><strong>判定 SLR(1) 是否冲突</strong>：在冲突状态检查移进符号与 <code>FOLLOW(LHS)</code> 是否交集为空（及不同归约项的 <code>FOLLOW</code> 交集是否为空）。</li>
  <li><strong>进阶 LR(1) 构造</strong>：带着 <code>$</code> 算 <code>CLOSURE₁</code>（每次取 <code>FIRST(βa)</code>），比较“核心+前瞻”完全一致才算同一状态。</li>
  <li><strong>进阶 LALR(1) 合并</strong>：把圆点项目完全相同、仅逗号后终结符不同的 LR(1) 状态编号合并为 <code>i|j</code>，并检查归约列是否重合。</li>
</ol>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec09-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（LR(0) 与 SLR(1) 判定）</strong>：给定状态 <code>I₇ = {T → T * • F, F → • ( E ), F → • id}</code> 与状态 <code>I₂ = {E → T •, T → T • * F}</code>。请问这两个状态在构造 <strong>LR(0)</strong> 表时会冲突吗？在 <strong>SLR(1)</strong> 表中呢？</p>
""" + answer_details(r"""
<ul>
  <li><code>I₇</code> 中没有完成项，全部都是移进/待展开项，因此无论在 LR(0) 还是 SLR(1) 中都<strong>不冲突</strong>。</li>
  <li><code>I₂</code> 中含完成项 <code>E→T•</code> 与移进项 <code>T→T•*F</code>：在 <strong>LR(0)</strong> 下，<code>r2</code> 整行填满包括 <code>*</code> 列，发生 <code>s7/r2</code> S-R 冲突；在 <strong>SLR(1)</strong> 下，因 <code>* ∉ FOLLOW(E)</code>，移进 <code>*</code> 与归约集合不交，<strong>不冲突</strong>。</li>
</ul>
""") + r"""

<p><strong>练习 2（LR(1) 闭包实战）</strong>：对指针文法起始项 <code>[S' → • S, $]</code> 展开一步到 <code>S → • L = R</code> 后，再往下求 <code>CLOSURE₁</code> 展开 <code>L</code>，请写出所生成的 <code>[L → • * R, ?]</code> 和 <code>[L → • id, ?]</code> 的精确前瞻符是什么，并解释为什么不是 <code>$</code>。</p>
""" + answer_details(r"""
<p>面对项目 <code>[S → • L = R, $]</code>，套用扩展公式：当前被展开符号是 <code>L</code>，它后面的尾巴是 <code>β = '= R'</code>，外层前瞻是 <code>a = $</code>。于是计算 <code>FIRST(= R $) = {=}</code>（首字符直接就是终结符 <code>=</code>，并未穿透到 <code>$</code>！）。因此生成的两个项目是 <strong><code>[L → • * R, =]</code></strong> 与 <strong><code>[L → • id, =]</code></strong>！它们精确记住了“作为 <code>S→L=R</code> 左侧的左值，后面只可能紧跟等号 <code>=</code>”。</p>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec09-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>重点术语</th><th>一句话结论</th></tr></thead>
  <tbody>
    <tr><td>LR(0) 归约</td><td>不看前瞻，完成项整行填 <code>r_k</code>（任何“完成+移进”同态即冲突）。</td></tr>
    <tr><td>SLR(1) 局限</td><td>使用全局 <code>FOLLOW</code> 导致无路径区分能力（经典反例 <code>S→L=R|R</code>）。</td></tr>
    <tr><td>LR(1) 闭包核心</td><td>对 <code>[A→α•Bβ, a]</code> 加入 <code>[B→•γ, b]</code>，其中 <code>b ∈ FIRST(βa)</code>。</td></tr>
    <tr><td>LALR(1) 性质</td><td>合并同心核，状态数＝SLR(1)；不新造 S-R 冲突，偶见新 R-R 冲突。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec09-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec07_Bottom_Up_Parsing.html">Lec07</a>–<a href="Lec08_SLR_Parser_Construction.html">Lec08</a></strong>：完整收官全课程“第二阶段：语法分析（Syntax Analysis）”的全部核心内容。</li>
  <li><strong>下启 <a href="Lec10_Syntax_Directed_Translation.html">Lec10</a>–<a href="Lec13_Intermediate_Code_Generation.html">Lec13</a></strong>：一旦 LR 分析器建好并能归约出完整语法树，编译器便进入“第三阶段：语义分析（语法制导翻译与类型检查）”及“第四阶段：中间代码生成”。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1, 11</td><td>Cover / End of lecture 9</td><td>路线图留痕。</td></tr>
    <tr><td>Slide 2–3</td><td>LR(0) Parsing Table / LR0 Example</td><td>对应 3.1 节：LR(0) 规则、表达式冲突表（<code>I₂, I₉</code>）及补全无冲突正例 DFA/轨迹。</td></tr>
    <tr><td>Slide 4–6</td><td>Shift-Reduce Conflict</td><td>对应 3.2 节：指针文法 <code>I₂</code> 面对 <code>=</code> 冲突机理及 <code>*id=id</code> 归约过程。</td></tr>
    <tr><td>Slide 7–8</td><td>LR(1) Item / LR(2) / LR(n)</td><td>对应 3.3 节：LR(1) 项目、<code>CLOSURE₁</code> 传播及 14 状态完整表。</td></tr>
    <tr><td>Slide 9–10</td><td>LALR(1) Item / Merged Table</td><td>对应 3.4 节：同心核合并 <code>=|$</code>、Slide 9–10 辨析及能力包含总图。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="lec09",
        badge="Lec09",
        short_title="LR(0)、SLR 冲突、LR(1) 与 LALR(1)",
        full_title="Lecture 09 其他自底向上分析：LR(0)、LR(1) 与 LALR(1)",
        source_desc="Lec09 Syntax Analysis - Other Bottom-Up Parsing.pptx（共 11 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec09", "label": "Lec09 · Other Bottom-Up Parsing", "count": 11}],
        prev_page=("Lec08_SLR_Parser_Construction.html", "Lec08 SLR(1) 分析表构造"),
        next_page=("Lec10_Syntax_Directed_Translation.html", "Lec10 语法制导翻译（SDD/AST）"),
        out_path=OUT_ROOT / "Lec09_Other_Bottom_Up_Parsing.html",
    )


if __name__ == "__main__":
    build_lec07()
    build_lec08()
    build_lec09()
    print("Batch 3 (Lec07-Lec09) built successfully.")
