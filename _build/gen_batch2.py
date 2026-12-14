# -*- coding: utf-8 -*-
"""
第二批讲义生成器：Lec04 (CFG与PDA), Lec05 (自顶向下分析), Lec06 (FIRST/FOLLOW与LL(1)分析表)
全部使用 [[M: ...]] / [[D: ...]] 标记避免 f-string 冲突，并直接调用 algo_verifier 动态验算并生成表与轨迹。
"""

from __future__ import annotations
import html
from pathlib import Path
import sys

BUILD_DIR = Path(__file__).resolve().parent
OUT_ROOT = BUILD_DIR.parent
sys.path.insert(0, str(BUILD_DIR))

from template_shell import (
    render_page, alert_box, code_block, ppt_btn, km_flow, answer_details, svg_figure
)
import algo_verifier as av


def render_ll1_trace_table(steps) -> str:
    """将 algo_verifier.trace_ll1 返回的步骤渲染为标准化 5 列 HTML 表格。"""
    rows = []
    for step_no, stack_s, rem_s, act, reason in steps:
        rows.append(
            f"<tr><td>{step_no}</td><td><code>{html.escape(stack_s)}</code></td>"
            f"<td><code>{html.escape(rem_s)}</code></td><td><code>{html.escape(act)}</code></td>"
            f"<td>{html.escape(reason)}</td></tr>"
        )
    return (
        '<div class="table-wrap"><table>'
        '<thead><tr><th>步骤</th><th>分析栈（左底右顶）</th><th>剩余输入</th><th>动作 / 产生式</th><th>判断依据</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


# ==============================================================================
# LEC 04: Context-Free Grammar & PDA
# ==============================================================================

def build_lec04() -> None:
    svg_ambig = svg_figure(
        r"""
        <rect x="10" y="10" width="350" height="235" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
        <text x="185" y="30" text-anchor="middle" font-size="13" font-weight="bold" fill="#1e40af">语法树 A（先展开 E → E + E，+ 在上层）</text>
        <circle cx="185" cy="56" r="15" fill="#dbeafe" stroke="#2563eb"/><text x="185" y="61" text-anchor="middle" font-size="13" font-weight="bold">E</text>
        <line x1="173" y1="67" x2="105" y2="104" stroke="#64748b"/><line x1="185" y1="71" x2="185" y2="104" stroke="#64748b"/><line x1="197" y1="67" x2="265" y2="104" stroke="#64748b"/>
        <circle cx="105" cy="118" r="14" fill="#dbeafe" stroke="#2563eb"/><text x="105" y="122" text-anchor="middle" font-size="12" font-weight="bold">E</text>
        <rect x="172" y="105" width="26" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="185" y="122" text-anchor="middle" font-size="13">+</text>
        <circle cx="265" cy="118" r="14" fill="#dbeafe" stroke="#2563eb"/><text x="265" y="122" text-anchor="middle" font-size="12" font-weight="bold">E</text>
        <line x1="105" y1="132" x2="105" y2="165" stroke="#64748b"/>
        <rect x="88" y="165" width="34" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="105" y="182" text-anchor="middle" font-size="12">id</text>
        <line x1="253" y1="129" x2="210" y2="165" stroke="#64748b"/><line x1="265" y1="132" x2="265" y2="165" stroke="#64748b"/><line x1="277" y1="129" x2="320" y2="165" stroke="#64748b"/>
        <circle cx="210" cy="177" r="13" fill="#dbeafe" stroke="#2563eb"/><text x="210" y="181" text-anchor="middle" font-size="12">E</text>
        <rect x="253" y="165" width="24" height="22" rx="5" fill="#fff" stroke="#475569"/><text x="265" y="181" text-anchor="middle" font-size="13">*</text>
        <circle cx="320" cy="177" r="13" fill="#dbeafe" stroke="#2563eb"/><text x="320" y="181" text-anchor="middle" font-size="12">E</text>
        <line x1="210" y1="190" x2="210" y2="210" stroke="#64748b"/><line x1="320" y1="190" x2="320" y2="210" stroke="#64748b"/>
        <text x="210" y="224" text-anchor="middle" font-size="12">id</text><text x="320" y="224" text-anchor="middle" font-size="12">id</text>
        <text x="185" y="240" text-anchor="middle" font-size="11" fill="#15803d">语义：id + (id * id)</text>

        <rect x="380" y="10" width="350" height="235" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
        <text x="555" y="30" text-anchor="middle" font-size="13" font-weight="bold" fill="#b91c1c">语法树 B（先展开 E → E * E，* 在上层）</text>
        <circle cx="555" cy="56" r="15" fill="#fee2e2" stroke="#dc2626"/><text x="555" y="61" text-anchor="middle" font-size="13" font-weight="bold">E</text>
        <line x1="543" y1="67" x2="475" y2="104" stroke="#64748b"/><line x1="555" y1="71" x2="555" y2="104" stroke="#64748b"/><line x1="567" y1="67" x2="635" y2="104" stroke="#64748b"/>
        <circle cx="475" cy="118" r="14" fill="#fee2e2" stroke="#dc2626"/><text x="475" y="122" text-anchor="middle" font-size="12" font-weight="bold">E</text>
        <rect x="542" y="105" width="26" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="555" y="122" text-anchor="middle" font-size="13">*</text>
        <circle cx="635" cy="118" r="14" fill="#fee2e2" stroke="#dc2626"/><text x="635" y="122" text-anchor="middle" font-size="12" font-weight="bold">E</text>
        <line x1="463" y1="129" x2="420" y2="165" stroke="#64748b"/><line x1="475" y1="132" x2="475" y2="165" stroke="#64748b"/><line x1="487" y1="129" x2="530" y2="165" stroke="#64748b"/>
        <circle cx="420" cy="177" r="13" fill="#fee2e2" stroke="#dc2626"/><text x="420" y="181" text-anchor="middle" font-size="12">E</text>
        <rect x="463" y="165" width="24" height="22" rx="5" fill="#fff" stroke="#475569"/><text x="475" y="181" text-anchor="middle" font-size="13">+</text>
        <circle cx="530" cy="177" r="13" fill="#fee2e2" stroke="#dc2626"/><text x="530" y="181" text-anchor="middle" font-size="12">E</text>
        <line x1="635" y1="132" x2="635" y2="165" stroke="#64748b"/>
        <rect x="618" y="165" width="34" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="635" y="182" text-anchor="middle" font-size="12">id</text>
        <line x1="420" y1="190" x2="420" y2="210" stroke="#64748b"/><line x1="530" y1="190" x2="530" y2="210" stroke="#64748b"/>
        <text x="420" y="224" text-anchor="middle" font-size="12">id</text><text x="530" y="224" text-anchor="middle" font-size="12">id</text>
        <text x="555" y="240" text-anchor="middle" font-size="11" fill="#b91c1c">语义：(id + id) * id（改变优先级！）</text>
        """,
        caption="图 4-1：同一句子 id + id * id 的两棵不同语法树直接证明文法二义性（对应 Lec04 Slide 12–14）",
        width=740, height=252
    )

    svg_pda = svg_figure(
        r"""
        <defs>
          <marker id="arr4" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
            <polygon points="0 0, 7 2.5, 0 5" fill="#0f172a"/>
          </marker>
        </defs>
        <line x1="16" y1="100" x2="58" y2="100" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arr4)"/>
        <circle cx="84" cy="100" r="22" fill="#dcfce7" stroke="#15803d" stroke-width="2"/>
        <circle cx="84" cy="100" r="17" fill="none" stroke="#15803d" stroke-width="1.5"/>
        <text x="84" y="104" text-anchor="middle" font-size="13" font-weight="bold">q₀</text>

        <circle cx="240" cy="100" r="22" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
        <text x="240" y="104" text-anchor="middle" font-size="13" font-weight="bold">q₁</text>
        <path d="M 228 79 C 218 35, 262 35, 252 79" fill="none" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr4)"/>
        <text x="240" y="34" text-anchor="middle" font-size="12" font-weight="bold">0, ε → 0（压栈）</text>

        <circle cx="400" cy="100" r="22" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
        <text x="400" y="104" text-anchor="middle" font-size="13" font-weight="bold">q₂</text>
        <path d="M 388 79 C 378 35, 422 35, 412 79" fill="none" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr4)"/>
        <text x="400" y="34" text-anchor="middle" font-size="12" font-weight="bold">1, 0 → ε（弹栈）</text>

        <circle cx="560" cy="100" r="22" fill="#dcfce7" stroke="#15803d" stroke-width="2"/>
        <circle cx="560" cy="100" r="17" fill="none" stroke="#15803d" stroke-width="1.5"/>
        <text x="560" y="104" text-anchor="middle" font-size="13" font-weight="bold">q₃</text>

        <line x1="106" y1="100" x2="216" y2="100" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr4)"/>
        <text x="161" y="92" text-anchor="middle" font-size="12">ε, ε → $</text>
        <line x1="262" y1="100" x2="376" y2="100" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr4)"/>
        <text x="319" y="92" text-anchor="middle" font-size="12">ε, ε → ε</text>
        <line x1="422" y1="100" x2="536" y2="100" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr4)"/>
        <text x="479" y="92" text-anchor="middle" font-size="12">ε, $ → ε</text>
        """,
        caption="图 4-2：识别 L = {0ⁿ1ⁿ | n ≥ 0} 的 NPDA（注意 q₀ 与 q₃ 均为双圆圈接受态，对应 Lec04 Slide 21）",
        width=620, height=145
    )

    body = r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h1>Lecture 04 · 语法分析：上下文无关文法与下推自动机（Context-Free Grammar &amp; PDA）</h1>
<p><span class="source-tag">来源：Lec04 Syntax Analysis - Context-free.pptx（第 1–25 张幻灯片）</span></p>

<h2 id="lec04-goals">1. 学习目标</h2>
<ul>
  <li>能够解释为什么正则语言无法胜任语法分析（嵌套配对需求），并完整写出 <strong>CFG 四元组 [[M: (N, T, R, S)]]</strong> 各分量的含义。</li>
  <li>能够用同一份文法逐一指出终结符、非终结符、开始符号、产生式、<strong>句型（Sentential Form）</strong>与<strong>句子（Sentence）</strong>，并构造<strong>最左推导（Leftmost Derivation）</strong>、<strong>最右推导（Rightmost Derivation）</strong>与<strong>语法分析树（Parse Tree）</strong>。</li>
  <li>能够通过为同一句子构造两棵不同的语法树证明文法存在<strong>二义性（Ambiguity）</strong>，并理解悬空 <code>else</code> 的手改消除方案与工程优先级约定。</li>
  <li>能够看懂<strong>非确定性下推自动机（NPDA）</strong>六元组与栈转移标签 <code>a, b → c</code>，并逐步写出输入串的栈状态演化轨迹。</li>
</ul>
""" + km_flow([
    ("正则表达式局限", "无法计数任意深度嵌套"),
    ("CFG 四元组", "N, T, R, S 描述嵌套结构"),
    ("推导与语法树", "最左/最右推导与句型/句子"),
    ("二义性诊断", "同一句子出现 ≥2 棵语法树"),
    ("下推自动机 PDA", "FA + 1 个栈识别 CFL")
]) + r"""

<!-- ==================== MODULE 2: 前置知识 ==================== -->
<h2 id="lec04-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li>回顾 <a href="Lec02_Regular_Expression.html#lec02-nonreg">Lec02 第 3.4 节</a>：语言 [[M: \{0^n 1^n \mid n \ge 0\}]] 不是正则语言，正则表达式及有限自动机没有额外存储，无法记住读了多少个左括号或 <code>0</code>。</li>
  <li>回顾 <a href="Lec01_Introduction.html#lec01-frontend">Lec01 第 3.2 节</a>：语法分析器（Parser）接收来自词法分析器的 token 流，检查结构合法性并输出 Parse Tree。</li>
  <li><strong>行政与提纲页留痕（Slide 1–2, 25）</strong>：封面、Outline 与结束页。</li>
</ul>

<!-- ==================== MODULE 3: 主体讲解 ==================== -->
<h2 id="lec04-body">3. 主体精讲</h2>

<h3 id="lec04-cfg">3.1 上下文无关文法（CFG）与核心术语对应（Slide 3–7） """ + ppt_btn("Lec04", 5) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：词法分析输出一维线性的 token 流，编译器需要把它们还原成嵌套的二维树状结构（如括号嵌套、<code>a + b * c</code> 的表达式树、嵌套 <code>if-else</code> 语句）。</p>
  <p><strong>2. 正式定义（Slide 5）</strong>：一个上下文无关文法（Context-Free Grammar, CFG）是一个四元组 [[M: G = (N, T, R, S)]]：</p>
  <ul>
    <li>[[M: N]]：有限的<strong>非终结符/变量（Variables / Nonterminals）</strong>集合，只在推导中途出现，不会留在最终句子中；</li>
    <li>[[M: T]]：有限的<strong>终结符（Terminals）</strong>集合，与 [[M: N]] 不相交（在编译器中就是词法分析器交来的 <strong>tokens</strong>）；</li>
    <li>[[M: R]]：有限的<strong>产生式规则（Production Rules）</strong>集合，每条形如 [[M: v \to s]]，其中左部 [[M: v \in N]]（只能是单个非终结符，这就是“上下文无关”的含义！），右部 [[M: s \in (N \cup T)^*]]；</li>
    <li>[[M: S \in N]]：<strong>开始符号（Start Variable）</strong>。</li>
  </ul>
  <p><strong>3. 用同一份小文法逐项对应（Slide 6–7）</strong>：考虑表达式文法 [[M: E \to E+E \mid E*E \mid (E) \mid -E \mid \text{id}]]（同左部可用 <code>|</code> 合并；简写文法时可从产生式自动读出全部分量）：</p>
  <ul>
    <li>[[M: N = \{E\}]]，[[M: S = E]]，[[M: T = \{+, *, (, ), -, \text{id}\}]]（注意标点符号外围的小括号也是终结符）。</li>
    <li>[[M: R]] 包含 5 条规则：<code>(1) E→E+E</code>，<code>(2) E→E*E</code>，<code>(3) E→(E)</code>，<code>(4) E→-E</code>，<code>(5) E→id</code>。</li>
  </ul>
</div>

<h3 id="lec04-deriv">3.2 推导、句型、句子与语法树（Slide 8–12） """ + ppt_btn("Lec04", 8) + r"""</h3>
<p>用上面同一个文法生成句子 <code>id + id * id</code>，对比两种规范推导方式（Slide 8–10）：</p>
<div class="table-wrap"><table>
  <thead><tr><th>推导方式</th><th>完整推导过程</th><th>每步替换规则</th></tr></thead>
  <tbody>
    <tr><td><strong>最左推导（Leftmost Derivation）</strong></td><td>[[M: E \Rightarrow \underline{E}+E \Rightarrow \text{id}+\underline{E} \Rightarrow \text{id}+\underline{E}*E \Rightarrow \text{id}+\text{id}*\underline{E} \Rightarrow \text{id}+\text{id}*\text{id}]]</td><td>每一步总是替换当前句型中<strong>最左边</strong>的非终结符。</td></tr>
    <tr><td><strong>最右推导（Rightmost Derivation）</strong></td><td>[[M: E \Rightarrow E+\underline{E} \Rightarrow E+E*\underline{E} \Rightarrow E+\underline{E}*\text{id} \Rightarrow \underline{E}+\text{id}*\text{id} \Rightarrow \text{id}+\text{id}*\text{id}]]</td><td>每一步总是替换当前句型中<strong>最右边</strong>的非终结符（注意：Lec07 自底向上分析正是<strong>逆向最右推导</strong>！）。</td></tr>
  </tbody>
</table></div>
<ul>
  <li><strong>句型（Sentential Form）与句子（Sentence）（Slide 10）</strong>：在从 [[M: S]] 出发的推导过程中，<strong>每一步得到的符号串</strong>（既可含非终结符也可含终结符，如 <code>id + E * E</code>）都叫<strong>句型</strong>；只有<strong>全部由终结符组成</strong>的最后一步句型（如 <code>id + id * id</code>）才叫<strong>句子</strong>，记作 [[M: S \Rightarrow^* w]]（<code>*</code> 表示零步或多步推导）。</li>
  <li><strong>语法树构造（Slide 11–12）与 AST 联系</strong>：从根节点 [[M: S]] 出发，每用一次产生式 [[M: A \to X_1 \dots X_k]]，就在树中把 [[M: X_1, \dots, X_k]] 作为 [[M: A]] 的子节点从左到右挂上。构造完成后，<strong>叶节点从左到右拼接就是句子，内部节点是非终结符</strong>。若再去掉中间传递符号与括号节点、把运算符提作父节点，就得到 Lec01 所讲的 <strong>AST（Syntax Tree）</strong>。</li>
</ul>

<h3 id="lec04-ambig">3.3 二义性（Ambiguity）、性质与消除（Slide 13–19） """ + ppt_btn("Lec04", 13) + r"""</h3>
<p><strong>正式定义（Slide 13）</strong>：若文法 [[M: G]] 中存在某个句子 [[M: w \in L(G)]]，可以从它构造出<strong>两棵或两棵以上不同的语法树</strong>（无论使用最左、最右还是任意推导），则称文法 [[M: G]] 是<strong>二义的（Ambiguous）</strong>。</p>
{svg_ambig}
<p>如图 4-1 所示，哪怕两者都采用<strong>最左推导</strong>，句子 <code>id + id * id</code> 仍可得到树 A（先用 <code>E→E+E</code>，对应 <code>id+(id*id)</code>）和树 B（先用 <code>E→E*E</code>，对应 <code>(id+id)*id</code>），证明原文法二义！</p>

<h4>核心性质辨析（Slide 15 逐条精确解读）</h4>
<ol>
  <li>无论文法是否二义，<strong>每条具体推导过程都唯一对应 1 棵语法树</strong>。</li>
  <li>无论文法是否二义，<strong>每棵语法树可以对应多条推导</strong>（只要树中同时有 ≥2 个非终结符分支，先展开左枝还是右枝就是不同推导，但树相同）。</li>
  <li><strong>关键定理</strong>：无论文法是否二义，<strong>每棵语法树恰好唯一对应 1 条最左推导和 1 条最右推导</strong>！因此，证明二义性等价于“对同一个句子找到 <strong>2 条不同的最左推导</strong>（或 2 条不同的最右推导）”。</li>
  <li>若文法<strong>无二义</strong>，则同一个句子的所有推导必定对应<strong>同一棵</strong>语法树。</li>
  <li><strong>可判定性边界</strong>：判断任意给定 CFG 是否二义，在一般意义下是<strong>不可判定的（Undecidable）</strong>（类似图灵机停机问题，不存在通用算法判定所有 CFG）。</li>
</ol>

<h4>Slide 16 课堂练习全解（含第 1、2、3 问）</h4>
<div class="concept-card">
  <p><strong>练习 (1)：为 <code>E → E+E | E*E | (E) | -E | id</code> 添加运算符优先级与括号（改写为无二义文法）</strong>：</p>
  <p>核心思想是<strong>按优先级分层</strong>——优先级越低的运算符越靠近树根（外层），优先级最高的括号与原子最靠近叶子，并用左递归固化左结合性：</p>
  [[D: E \to E + T \mid T,\qquad T \to T * F \mid F,\qquad F \to -F \mid (E) \mid \text{id}]]
  <p><strong>练习 (2)：分析文法 <code>S → S S + | S S * | a</code> 与句子 <code>a a + a *</code></strong>：</p>
  <ul>
    <li><strong>最左推导</strong>：[[M: S \Rightarrow \underline{S}S* \Rightarrow \underline{S}S+S* \Rightarrow a\underline{S}+S* \Rightarrow aa+\underline{S}* \Rightarrow aa+a*]]</li>
    <li><strong>最右推导</strong>：[[M: S \Rightarrow S\underline{S}* \Rightarrow \underline{S}a* \Rightarrow S\underline{S}+a* \Rightarrow \underline{S}a+a* \Rightarrow aa+a*]]</li>
    <li><strong>语法树结构</strong>：根为 [[M: S]]，三个子代为 <code>S, S, *</code>；左子 <code>S</code> 再分为 <code>S(a), S(a), +</code>，右子 <code>S</code> 产生 <code>a</code>。</li>
    <li><strong>语言描述</strong>：以单字母 <code>a</code> 为操作数、<code>+</code> 和 <code>*</code> 为二元运算符的合法<strong>后缀表达式（逆波兰表达式, Postfix Expressions）</strong>。</li>
    <li><strong>该文法是否二义？为什么？</strong> <strong>不二义（Unambiguous）</strong>。因为在任意非空后缀表达式的扫描中，从最右边最后一个符号看起：若是 <code>a</code> 则必由 <code>S→a</code> 生成；若是 <code>+</code> 或 <code>*</code>，则其前方左右两个操作数子串各自必须满足“操作数个数比二元运算符个数多 1”（即栈深度平衡点），切分位置完全唯一！故每串仅有唯一语法树。</li>
  </ul>
  <p><strong>练习 (3)：构造一个二义文法，使得某个句子的唯一一条最左推导和唯一一条最右推导看起来“竟然对应同一棵树”？还是什么情况？</strong></p>
  <p>注意看清题干原话：<em>“Some grammars are ambiguous, but the left-most derivation and the right-most derivation correspond to the same parse tree.”</em> 对任何<strong>单个具体句子</strong>，如果它是引起二义性的那个句子（有树 1 和树 2），那么它有两条最左推导（分别对应树 1、树 2）和两条最右推导（分别对应树 1、树 2）；若不加限定词直接对某个句子任取<strong>一条</strong>最左推导与<strong>一条</strong>最右推导，只要选的是同一棵树下的两条推导，它们当然对应同一棵树！例如在二义文法 <code>S → aS | Sa | a</code> 中，串 <code>aa</code> 的最左推导 <code>S ⇒ aS ⇒ aa</code> 与最右推导 <code>S ⇒ aS ⇒ aa</code> 恰好都是树 <code>a·S(a)</code>（而另一棵树 <code>S(a)·a</code> 也有自己的最左/最右推导 <code>S ⇒ Sa ⇒ aa</code>）。本题重在提醒你：<strong>单拿“1 条最左推导和 1 条最右推导树相同”不足以证明文法无二义！必须证明该句子的“所有”最左推导唯一。</strong></p>
</div>

<h4>悬空 <code>else</code>（Dangling Else）与工程消除（Slide 17–18）</h4>
<p>考虑文法 <code>S → if (E) S | if (E) S else S | other</code>。对嵌套条件句 <code>if (E₁) if (E₂) S₁ else S₂</code><em>（注：原片 Slide 18 漏打了内层 <code>S₁</code> 写作 <code>if (E1) if (E2) else S1</code>，补全后才成为合法句子）</em>，<code>else</code> 既可以配给内层 <code>if (E₂)</code>，也可以配给外层 <code>if (E₁)</code>！</p>
<ul>
  <li><strong>纯文法改写（Slide 18）</strong>：引入“已配对语句 <code>M</code>（Matched）”与“未配对语句 <code>U</code>（Unmatched）”，强制规定 <code>else</code> 前面只能出现完全配对的 <code>M</code>：
    <code>S → M | U</code>，<code>M → if (E) M else M | other</code>，<code>U → if (E) S | if (E) M else U</code>。</li>
  <li><strong>工程实际做法（Slide 17–18）</strong>：人为手工改写文法过于晦涩（且如 Lec05 所示仍非 LL(1)），实际编译器（如 Yacc/Bison、递归下降）保持直观二义文法，但直接指定消歧规则：<strong>“每个 <code>else</code> 与最近的前导未匹配 <code>if</code> 配对”（即移进优先于归约）</strong>。</li>
</ul>

<p><strong>CFG vs 正则定义（Slide 19）</strong>：CFG 是正则定义的严格超集，因为 CFG 允许右部出现左部自身或相互递归（如 <code>E → 0E1 | ε</code>），而正则定义禁止。虽然理论上可用 CFG 做词法分析，但栈维护开销远大于 DFA，故工程上词法仍用正则 + FA。</p>

<h3 id="lec04-pda">3.4 下推自动机 PDA 与 CFG 的极限（Slide 20–24） """ + ppt_btn("Lec04", 21) + r"""</h3>
<div class="concept-card">
  <p><strong>1. NPDA 正式定义（Slide 21）</strong>：非确定性下推自动机（Nondeterministic Push-down Automaton）是一个六元组 [[M: (Q, \Sigma, \Gamma, \delta, q_0, F)]]<em>（注：Slide 21 标题行误印为小写 <code>f</code>，下一行集合定义写为 <code>F ⊆ Q</code>，以 <code>F</code> 为准）</em>：</p>
  <ul>
    <li>[[M: Q]]：有限状态集；[[M: \Sigma]]：输入字母表；[[M: \Gamma]]：<strong>栈字母表（Stack Alphabet）</strong>（常含栈底哨兵 <code>$</code>）；</li>
    <li>[[M: \delta : Q \times \Sigma_\varepsilon \times \Gamma_\varepsilon \to \mathcal{P}(Q \times \Gamma_\varepsilon)]]：转移函数，其中 [[M: \Sigma_\varepsilon = \Sigma \cup \{\varepsilon\}]]，[[M: \Gamma_\varepsilon = \Gamma \cup \{\varepsilon\}]]。</li>
    <li><strong>边标签 <code>a, b → c</code> 读法</strong>：消耗输入符号 <code>a</code>（若为 <code>ε</code> 则不读输入）、弹出栈顶符号 <code>b</code>（若为 <code>ε</code> 则不弹栈）、并压入符号 <code>c</code>（若为 <code>ε</code> 则不压栈）。</li>
  </ul>
</div>
{svg_pda}
<p><strong>完整追踪样例：输入 <code>0011</code>（Slide 22–23）与拒绝样例 <code>001</code></strong>：</p>
<div class="table-wrap"><table>
  <thead><tr><th>步骤</th><th>当前状态</th><th>剩余输入</th><th>栈内容（顶在左）</th><th>执行转移标签 <code>读, 弹 → 压</code></th></tr></thead>
  <tbody>
    <tr><td>0</td><td><code>q₀</code></td><td><code>0011</code></td><td>（空）</td><td>初始配置（注意若输入为 <code>ε</code>，直接停在 <code>q₀ ∈ F</code> 接受！）</td></tr>
    <tr><td>1</td><td><code>q₁</code></td><td><code>0011</code></td><td><code>$</code></td><td>走 <code>ε, ε → $</code>：压入栈底标记 <code>$</code></td></tr>
    <tr><td>2</td><td><code>q₁</code></td><td><code>011</code></td><td><code>0$</code></td><td>走自环 <code>0, ε → 0</code>：读入第 1 个 <code>0</code> 并压栈</td></tr>
    <tr><td>3</td><td><code>q₁</code></td><td><code>11</code></td><td><code>00$</code></td><td>走自环 <code>0, ε → 0</code>：读入第 2 个 <code>0</code> 并压栈</td></tr>
    <tr><td>4</td><td><code>q₂</code></td><td><code>11</code></td><td><code>00$</code></td><td>走 <code>ε, ε → ε</code>：非确定性地猜测 <code>0</code> 已读完，转入弹栈阶段</td></tr>
    <tr><td>5</td><td><code>q₂</code></td><td><code>1</code></td><td><code>0$</code></td><td>走自环 <code>1, 0 → ε</code>：读第 1 个 <code>1</code> 并弹出一个 <code>0</code></td></tr>
    <tr><td>6</td><td><code>q₂</code></td><td><code>ε</code></td><td><code>$</code></td><td>走自环 <code>1, 0 → ε</code>：读第 2 个 <code>1</code> 并弹出最后一个 <code>0</code></td></tr>
    <tr><td>7</td><td><code>q₃</code>（接受态）</td><td><code>ε</code></td><td>（空）</td><td>走 <code>ε, $ → ε</code>：弹出栈底哨兵 <code>$</code>，到达接受态 <code>q₃</code> → <strong>Accept!</strong></td></tr>
  </tbody>
</table></div>
<p><strong>反例拒绝追踪（<code>001</code>）</strong>：压入两个 <code>0</code> 后只读到一个 <code>1</code>，读完输入时栈中仍剩 <code>0$</code>，栈顶不是 <code>$</code>，因此无法触发 <code>ε, $ → ε</code> 到达 <code>q₃</code>（停在非接受态 <code>q₂</code>），全部路径失败 → <strong>Reject!</strong></p>

<p><strong>CFG/PDA 的能力边界（Slide 24）</strong>：就像 FA 无法识别 [[M: \{0^n 1^n\}]]，<strong>单栈 PDA / CFG 也无法识别三重同步约束语言</strong>，例如 [[M: L = \{a^i b^j c^k \mid 0 \le i \le j \le k\}]]（证明同样需要 CFL 的 Pumping Lemma，本课仅提概念未作证明展开）。若给有限自动机加上<strong>两个栈（Two-stack Automaton）</strong>，其计算能力等价于<strong>图灵机（Turing Machine）</strong>——人类目前能实现的最强计算模型。</p>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec04-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>混淆“一个推导”与“文法二义性”</strong>：认为“某字符串既有最左推导又有最右推导”就是二义文法。<strong>诊断</strong>：任何无二义文法的任意非平凡句子都同时拥有最左推导和最右推导！判定二义的唯一标准是：<strong>同一个句子存在 ≥2 棵不同的语法树</strong>（等价于 ≥2 条不同的最左推导）。</li>
  <li><strong>以为句型只能含非终结符</strong>：句子也是一种特殊句型（推导的最后一步，仅含终结符）。</li>
  <li><strong>消除二义性只会加括号却不分层</strong>：把表达式改成 <code>E → (E+E) | (E*E) | id</code> 虽然消除了二义，但也<strong>改变了语言</strong>（强迫用户必须写满括号，<code>a+b*c</code> 变成非法串！）。正确改法是在<strong>不改变语言的前提下按优先级分层</strong>（如 <code>E→E+T|T, T→T*F|F</code>）。</li>
  <li><strong>把 NPDA 与 DPDA 混为一谈</strong>：对于有限自动机 DFA ≡ NFA；但对于下推自动机，<strong>NPDA 严格强于 DPDA</strong>（例如回文串集合 [[M: ww^R]] 只能由 NPDA 识别，DPDA 无法猜测中点）。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法 ==================== -->
<h2 id="lec04-methods">5. 解题方法与标准作答步骤</h2>
<div class="concept-card">
  <h4>题型一：证明给定 CFG 二义（如 Assignment 2 Q1）</h4>
  <ol>
    <li><strong>找隐患</strong>：观察文法中是否同时出现左、右递归同一非终结符（如 <code>E → E+E</code>）或未分层运算符（如 <code>+</code> 和 <code>*</code> 同层）、或悬空分支。</li>
    <li><strong>构造最短见证串</strong>：取能同时触发两种结合或优先级的最短句子（如 <code>id + id + id</code> 或 <code>∀ id id + id + id = id</code>）。</li>
    <li><strong>给出明确证据</strong>：对同一个句子写出<strong>两条不同的最左推导</strong>，并画出<strong>两棵结构不同的语法树</strong>，指出括号/结合分组的实质差异即可得分。</li>
  </ol>
  <h4>题型二：为无二义表达式文法分层</h4>
  <ol>
    <li><strong>列优先级表</strong>：从低到高排序（如 <code>+,-</code> &lt; <code>*,/</code> &lt; 一元 <code>-</code> &lt; <code>(E), id</code>）。</li>
    <li><strong>按层建非终结符</strong>：每层只负责同优先级运算并引用下一层（最低层最靠近开始符号，保证在树上层后计算）。</li>
    <li><strong>定结合性</strong>：左结合用左递归（<code>E → E+T | T</code>），右结合用右递归（<code>A → id ^ A | id</code>）。</li>
  </ol>
</div>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec04-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（二义性证明）</strong>：证明 Assignment 2 Q1 同型文法 <code>E → E + E | (E) | id</code> 是二义的。</p>
""" + answer_details(r"""
<p><strong>见证句子</strong>：<code>id + id + id</code>。</p>
<ul>
  <li><strong>最左推导 1（左结合树）</strong>：<code>E ⇒ E+E ⇒ E+E+E ⇒ id+E+E ⇒ id+id+E ⇒ id+id+id</code>（先对左边的 <code>id+id</code> 归为子树，即 <code>(id+id)+id</code>）。</li>
  <li><strong>最左推导 2（右结合树）</strong>：<code>E ⇒ E+E ⇒ id+E ⇒ id+E+E ⇒ id+id+E ⇒ id+id+id</code>（先对右边的 <code>id+id</code> 归为子树，即 <code>id+(id+id)</code>）。</li>
</ul>
<p>两条最左推导不同，对应的两棵语法树不同，故该文法是二义的。</p>
""") + r"""

<p><strong>练习 2（最左/最右推导与句型识别）</strong>：在文法 <code>S → a S b | ε</code> 中，串 <code>a S b</code> 和 <code>aa S bb</code> 属于句型还是句子？写出 <code>aabb</code> 的最左推导。</p>
""" + answer_details(r"""
<p><code>a S b</code> 和 <code>aa S bb</code> 都含有非终结符 <code>S</code>，因此都是<strong>句型（Sentential Form）</strong>但不是句子；<code>aabb</code> 只含终结符，既是句型也是<strong>句子（Sentence）</strong>。</p>
<p><code>aabb</code> 的推导（每步只有一个 <code>S</code>，故最左与最右推导重合）：<code>S ⇒ aSb ⇒ aaSbb ⇒ aaεbb = aabb</code>。</p>
""") + r"""

<p><strong>练习 3（语法改写：加优先级与结合性）</strong>：将二义文法 <code>E → E - E | E / E | (E) | id</code> 改写为无二义文法，满足：<code>/</code> 优先级高于 <code>-</code>，且二者均为<strong>左结合</strong>。</p>
""" + answer_details(r"""
<p><strong>无二义文法</strong>：</p>
<pre>E → E - T | T
T → T / F | F
F → ( E ) | id</pre>
<p><strong>检查点</strong>：① <code>-</code> 在更外层 <code>E</code>（树根附近，优先级低）；② <code>/</code> 在内层 <code>T</code>（先计算，优先级高）；③ <code>E-T</code> 与 <code>T/F</code> 均采用左递归，确保 <code>id-id-id</code> 与 <code>id/id/id</code> 均为左结合；④ 语言集合与原二义文法完全一致。</p>
""") + r"""

<p><strong>练习 4（NPDA 栈轨迹）</strong>：使用图 4-2 的 NPDA，简述为什么字符串 <code>0101</code> 会被拒绝。</p>
""" + answer_details(r"""
<p>在图 4-2 中，状态 <code>q₂</code> 只有 <code>1, 0 → ε</code> 的自环，<strong>没有任何边能回到 <code>q₁</code></strong>，也没有读 <code>0</code> 的出边！因此一旦机器通过 <code>ε, ε → ε</code> 进入 <code>q₂</code> 消耗了第一个 <code>1</code>，接下来遇到第二个 <code>0</code> 时在 <code>q₂</code> 无路可走；若留在 <code>q₁</code>，<code>q₁</code> 又没有消耗 <code>1</code> 的出边（必须经过 <code>q₂</code>）。所以任何分支都无法在耗尽 <code>0101</code> 后清空栈到达 <code>q₃</code>，故拒绝。</p>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec04-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>核心概念</th><th>一句话精要</th></tr></thead>
  <tbody>
    <tr><td>CFG [[M: (N, T, R, S)]]</td><td>左部必须为单个非终结符，终结符即 token，[[M: N \cap T = \emptyset]]。</td></tr>
    <tr><td>Tree ↔ Derivation</td><td>1 棵树 ↔ <strong>唯一 1 条最左推导</strong> ↔ <strong>唯一 1 条最右推导</strong>（但可对应多条一般推导）。</td></tr>
    <tr><td>二义性判定</td><td>同一句子有 ≥2 棵不同 Parse Tree（一般 CFG 判定二义性不可判定）。</td></tr>
    <tr><td>PDA vs FA</td><td>DFA ≡ NFA；但 <strong>NPDA &gt; DPDA</strong>；FA + 1 栈 = PDA（CFL）；FA + 2 栈 = 图灵机。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec04-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec02_Regular_Expression.html">Lec02</a> &amp; <a href="Lec03_Finite_Automata.html">Lec03</a></strong>：解释了为什么需要从正则语言跃迁到 CFG 与 PDA。</li>
  <li><strong>下启 <a href="Lec05_Top_Down_Parsing.html">Lec05</a>–<a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a></strong>：Lec05–06 通过“最左推导”构造自顶向下分析器；Lec07–09 通过“逆向最右推导”构造自底向上 LR 分析器；Lec10–13 在语法树上挂载语义属性。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 25</td><td>Cover / Outline / End</td><td>前置说明中留痕。</td></tr>
    <tr><td>Slide 3–7</td><td>Overview / Context-free grammar</td><td>对应 3.1 节：为什么需要 CFG、四元组及表达式文法对应。</td></tr>
    <tr><td>Slide 8–12</td><td>Derivations / Parse Tree</td><td>对应 3.2 节：最左/最右推导、句型/句子与递归建树。</td></tr>
    <tr><td>Slide 13–19</td><td>Ambiguous / Properties / Exercises / Elimination / CFG vs RegDef</td><td>对应 3.3 节：二义性对比图、五条性质、Slide 16 三题全解、悬空 else（修正例串）与超集比较。</td></tr>
    <tr><td>Slide 20–24</td><td>Push-down Automata / Limit of CFG</td><td>对应 3.4 节：NPDA 六元组（勘误 <code>f/F</code>）、图 4-2、<code>0011</code> 8 行轨迹与双栈极限。</td></tr>
  </tbody>
</table></div>
"""
    svg_merged = body.replace("{svg_ambig}", svg_ambig).replace("{svg_pda}", svg_pda)

    render_page(
        page_id="lec04",
        badge="Lec04",
        short_title="语法分析：上下文无关文法与 PDA",
        full_title="Lecture 04 上下文无关文法与 PDA",
        source_desc="Lec04 Syntax Analysis - Context-free.pptx（共 25 页）",
        body_html=svg_merged,
        ppt_decks=[{"tag": "Lec04", "label": "Lec04 · Context-free Grammar", "count": 25}],
        prev_page=("Lec03_Finite_Automata.html", "Lec03 有限自动机与扫描器实现"),
        next_page=("Lec05_Top_Down_Parsing.html", "Lec05 自顶向下分析"),
        out_path=OUT_ROOT / "Lec04_Context_Free_Grammar.html",
    )


# ==============================================================================
# LEC 05: Top-Down Parsing
# ==============================================================================

def build_lec05() -> None:
    svg_dfs = svg_figure(
        r"""
        <defs>
          <marker id="arr5" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
            <polygon points="0 0, 7 2.5, 0 5" fill="#0f172a"/>
          </marker>
          <marker id="arr5r" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
            <polygon points="0 0, 7 2.5, 0 5" fill="#dc2626"/>
          </marker>
        </defs>
        <rect x="20" y="20" width="90" height="32" rx="6" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>
        <text x="65" y="40" text-anchor="middle" font-size="12.5" font-weight="bold">S₀/S₂: L</text>
        <line x1="110" y1="36" x2="210" y2="36" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr5)"/>
        <text x="160" y="28" text-anchor="middle" font-size="11">L → id ;</text>
        <rect x="212" y="20" width="105" height="32" rx="6" fill="#fee2e2" stroke="#dc2626"/>
        <text x="264" y="40" text-anchor="middle" font-size="12" fill="#991b1b">S₁: id ; ✗</text>
        <path d="M 212 46 Q 160 66 110 46" fill="none" stroke="#dc2626" stroke-dasharray="4,3" stroke-width="1.4" marker-end="url(#arr5r)"/>
        <text x="160" y="65" text-anchor="middle" font-size="10.5" fill="#dc2626">回溯 Back</text>

        <line x1="65" y1="52" x2="65" y2="100" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr5)"/>
        <text x="102" y="82" font-size="11">L → id, L</text>
        <rect x="15" y="102" width="108" height="32" rx="6" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>
        <text x="69" y="122" text-anchor="middle" font-size="12.5" font-weight="bold">S₃/S₅: id, L</text>
        <line x1="123" y1="118" x2="210" y2="118" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr5)"/>
        <text x="166" y="110" text-anchor="middle" font-size="11">L → id ;</text>
        <rect x="212" y="102" width="122" height="32" rx="6" fill="#fee2e2" stroke="#dc2626"/>
        <text x="273" y="122" text-anchor="middle" font-size="12" fill="#991b1b">S₄: id, id ; ✗</text>
        <path d="M 212 128 Q 166 146 123 128" fill="none" stroke="#dc2626" stroke-dasharray="4,3" stroke-width="1.4" marker-end="url(#arr5r)"/>
        <text x="166" y="147" text-anchor="middle" font-size="10.5" fill="#dc2626">回溯 Back</text>

        <line x1="69" y1="134" x2="69" y2="182" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr5)"/>
        <text x="106" y="164" font-size="11">L → id, L</text>
        <rect x="10" y="184" width="126" height="32" rx="6" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>
        <text x="73" y="204" text-anchor="middle" font-size="12" font-weight="bold">S₆: id, id, L</text>
        <line x1="136" y1="200" x2="210" y2="200" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr5)"/>
        <text x="173" y="192" text-anchor="middle" font-size="11">L → id ;</text>
        <rect x="212" y="184" width="142" height="32" rx="6" fill="#dcfce7" stroke="#15803d" stroke-width="1.8"/>
        <text x="283" y="204" text-anchor="middle" font-size="12" font-weight="bold" fill="#166534">S₇: id, id, id ; ✓</text>
        """,
        caption="图 5-1：递归下降分析器解析 id, id, id; 的 DFS 句型回溯树（注意节点是句型而非语法树！对应 Lec05 Slide 10）",
        width=400, height=232
    )

    svg_assoc = svg_figure(
        r"""
        <rect x="10" y="10" width="335" height="225" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
        <text x="177" y="30" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1e40af">消左递归前：E → E - T | T（左深左结合）</text>
        <circle cx="177" cy="55" r="14" fill="#dbeafe" stroke="#2563eb"/><text x="177" y="59" text-anchor="middle" font-size="12" font-weight="bold">E</text>
        <line x1="166" y1="65" x2="115" y2="100" stroke="#64748b"/><line x1="177" y1="69" x2="177" y2="100" stroke="#64748b"/><line x1="188" y1="65" x2="240" y2="100" stroke="#64748b"/>
        <circle cx="115" cy="112" r="13" fill="#dbeafe" stroke="#2563eb"/><text x="115" y="116" text-anchor="middle" font-size="12">E</text>
        <text x="177" y="116" text-anchor="middle" font-size="13" font-weight="bold">-</text>
        <circle cx="240" cy="112" r="13" fill="#dbeafe" stroke="#2563eb"/><text x="240" y="116" text-anchor="middle" font-size="12">T</text>
        <line x1="240" y1="125" x2="240" y2="152" stroke="#64748b"/><text x="240" y="166" text-anchor="middle" font-size="12">id</text>
        <line x1="104" y1="122" x2="65" y2="154" stroke="#64748b"/><line x1="115" y1="125" x2="115" y2="154" stroke="#64748b"/><line x1="126" y1="122" x2="165" y2="154" stroke="#64748b"/>
        <circle cx="65" cy="166" r="12" fill="#dbeafe" stroke="#2563eb"/><text x="65" y="170" text-anchor="middle" font-size="11">E</text>
        <text x="115" y="170" text-anchor="middle" font-size="13" font-weight="bold">-</text>
        <circle cx="165" cy="166" r="12" fill="#dbeafe" stroke="#2563eb"/><text x="165" y="170" text-anchor="middle" font-size="11">T</text>
        <line x1="65" y1="178" x2="65" y2="198" stroke="#64748b"/><text x="65" y="211" text-anchor="middle" font-size="11">T → id</text>
        <line x1="165" y1="178" x2="165" y2="198" stroke="#64748b"/><text x="165" y="211" text-anchor="middle" font-size="11">id</text>
        <text x="177" y="229" text-anchor="middle" font-size="11" fill="#15803d">结构分组：(id - id) - id</text>

        <rect x="365" y="10" width="355" height="225" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
        <text x="542" y="30" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#b91c1c">消左递归后：E → TE' , E' → -TE' | ε（右倾尾链）</text>
        <circle cx="510" cy="55" r="14" fill="#fee2e2" stroke="#dc2626"/><text x="510" y="59" text-anchor="middle" font-size="12" font-weight="bold">E</text>
        <line x1="499" y1="65" x2="445" y2="100" stroke="#64748b"/><line x1="521" y1="65" x2="570" y2="100" stroke="#64748b"/>
        <circle cx="445" cy="112" r="13" fill="#fee2e2" stroke="#dc2626"/><text x="445" y="116" text-anchor="middle" font-size="12">T</text>
        <line x1="445" y1="125" x2="445" y2="148" stroke="#64748b"/><text x="445" y="162" text-anchor="middle" font-size="12">id</text>
        <circle cx="570" cy="112" r="13" fill="#fee2e2" stroke="#dc2626"/><text x="570" y="116" text-anchor="middle" font-size="12">E'</text>
        <line x1="559" y1="122" x2="510" y2="152" stroke="#64748b"/><line x1="570" y1="125" x2="570" y2="152" stroke="#64748b"/><line x1="581" y1="122" x2="640" y2="152" stroke="#64748b"/>
        <text x="510" y="164" text-anchor="middle" font-size="13" font-weight="bold">-</text>
        <circle cx="570" cy="162" r="12" fill="#fee2e2" stroke="#dc2626"/><text x="570" y="166" text-anchor="middle" font-size="11">T(id)</text>
        <circle cx="640" cy="162" r="12" fill="#fee2e2" stroke="#dc2626"/><text x="640" y="166" text-anchor="middle" font-size="11">E'</text>
        <line x1="630" y1="172" x2="598" y2="196" stroke="#64748b"/><line x1="640" y1="174" x2="640" y2="196" stroke="#64748b"/><line x1="650" y1="172" x2="682" y2="196" stroke="#64748b"/>
        <text x="598" y="209" text-anchor="middle" font-size="12">-</text><text x="640" y="209" text-anchor="middle" font-size="11">T(id)</text><text x="682" y="209" text-anchor="middle" font-size="11">E'→ε</text>
        <text x="542" y="229" text-anchor="middle" font-size="11" fill="#b91c1c">若按右倾树朴素求值会变成 id - (id - id)！</text>
        """,
        caption="图 5-2：消除左递归前后对 id - id - id 语法树结构的影响（对应 Lec05 Slide 25–26 & Lec07 Slide 4）",
        width=730, height=242
    )

    body = r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h1>Lecture 05 · 自顶向下分析：递归下降、左因子与消左递归（Top-Down Parsing）</h1>
<p><span class="source-tag">来源：Lec05 Syntax Analysis - Top-Down Parsing.pptx（第 1–29 张幻灯片）</span></p>

<h2 id="lec05-goals">1. 学习目标</h2>
<ul>
  <li>能够描述<strong>自顶向下语法分析（Top-Down Parsing）</strong>如何从开始符号出发构造最左推导与语法树。</li>
  <li>能够追踪带回溯的<strong>递归下降分析器（Recursive-Descent Parser）</strong>在输入串上的 DFS 搜索与 token 回退过程。</li>
  <li>能够解释 <strong>[[M: LL(1)]]</strong> 名称中各部分的精确含义，并识别导致文法不是 [[M: LL(1)]] 的两大常见病因（公共左前缀、左递归）。</li>
  <li>能够严格按算法对给定文法执行<strong>左因子提取（Left Factoring）</strong>与<strong>直接左递归消除（Left Recursion Elimination）</strong>，并评估变换对语言、具体语法树、结合性与 AST 的影响。</li>
</ul>
""" + km_flow([
    ("自顶向下起点", "从根 S 出发最左展开"),
    ("带回溯递归下降", "猜错则弹出回退 O(2ⁿ)"),
    ("预测分析 LL(1)", "向前看 1 个 lookahead"),
    ("文法两大手术", "提左因子 & 消左递归"),
    ("局限与演进", "右倾树问题 → 非递归 LL(1)/LR")
]) + r"""

<!-- ==================== MODULE 2: 前置知识 ==================== -->
<h2 id="lec05-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li>回顾 <a href="Lec04_Context_Free_Grammar.html#lec04-deriv">Lec04 第 3.2–3.3 节</a>：CFG 四元组、最左推导、句型与二义性消除原则。</li>
  <li>基础算法：图的深度优先搜索（DFS）与回溯栈（Backtracking）。</li>
  <li><strong>行政与提纲页留痕（Slide 1–2, 29）</strong>：封面、Outline 与结束页。</li>
</ul>

<!-- ==================== MODULE 3: 主体讲解 ==================== -->
<h2 id="lec05-body">3. 主体精讲</h2>

<h3 id="lec05-rdp">3.1 自顶向下分析与带回溯递归下降（Slide 3–14） """ + ppt_btn("Lec05", 6) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：语法分析有两种方向——自顶向下（从树根 [[M: S]] 向下展开以匹配输入 token 流）与自底向上（从 token 叶子向上归约）。在从左到右扫描输入时，当一个非终结符有多条产生式可选时，分析器如何选对规则？</p>
  <p><strong>2. 盲目回溯做法（Slide 6–10）</strong>：若文法为 <code>(1) L → id ;</code>，<code>(2) L → id , L</code>，输入 <code>id, id, id;</code>。如果分析器不看后面的逗号/分号、总是先盲目猜规则 <code>(1)</code>，就会在第 2 个 token 发现 <code>; != ,</code> 失配，必须<strong>回滚推导、退回已消费的 <code>id</code></strong>，再尝试规则 <code>(2)</code>。这本质上是在<strong>句型空间</strong>做 DFS：</p>
</div>
{svg_dfs}
<p><strong>带中文注释的递归下降伪代码（Slide 11–13）</strong>：</p>
""" + code_block("Recursive-Descent match_A()（Lec05 Slide 12–13）", """// 为每个非终结符 A 编写一个递归匹配函数 match_A()
// 输入：全局 token 流（及用于回溯恢复的已消费 token 栈）
// 输出：匹配成功返回 true，尝试全部产生式均失败则报错
bool match_A() {
    for (每条以 A 为左部的产生式 A -> X1 X2 ... Xk) {
        int saved_pos = current_token_pos(); // 记录回溯检查点（用于失败后恢复 token）
        bool ok = true;
        for (i = 1 to k; 且 ok 为真) {
            if (Xi 是非终结符) {
                if (!match_Xi()) ok = false; // 递归向下展开非终结符
            } else if (Xi == next_token()) {
                consume_token();             // 终结符匹配成功，压入已消费栈并推进指针
            } else {
                ok = false;                  // 失配，中断当前产生式
            }
        }
        if (ok) return true;                 // 当前产生式全部分量匹配成功！
        restore_tokens(saved_pos);           // 失败！弹出本轮消费的 token 放回输入流，试下一条产生式
    }
    return false; // 所有产生式都失败，向上报告语法错误
}""") + r"""
<p><strong>语法错误的三种触发情形（Slide 13）</strong>：① 遇到无法匹配的 token；② 输入 token 全部耗尽但树上仍有未展开的非终结符；③ 语法树已全为终结符叶子，输入流中却还有剩余未处理 token。</p>
""" + alert_box("note", "澄清 Slide 14 原文表述", "<p>Slide 14 批评递归下降分析器结构嵌套丑陋、回溯耗时（最坏指数级 [[M: O(2^n)]]）、实际无人使用——这里严格针对的是<strong>带盲目回溯的朴素递归下降</strong>。一旦通过改造文法消除回溯（变为预测递归下降，Slide 28），时间复杂度降为线性 [[M: O(n)]]，这反而是现代手写编译器（如 GCC C++、Clang、Rust）非常常用的技术。</p>") + r"""

<h3 id="lec05-ll1">3.2 预测分析器与 LL(1) 命名含义（Slide 15–17, 28） """ + ppt_btn("Lec05", 16) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 核心思想</strong>：用少量前瞻缓冲区“偷看”接下来的 token（但不消耗它，称为 <strong>lookahead token</strong>），从而<strong>唯一确定</strong>选用哪条产生式，彻底消灭回溯！这是典型的以空间换时间（[[M: O(2^n) \to O(n)]]）。</p>
  <p><strong>2. LL(k) 名称各部分含义（Slide 17）</strong>：</p>
  <ul>
    <li>第一个 <strong>L</strong>：<strong>Left-to-right</strong> scan，从左到右扫描输入 token 流；</li>
    <li>第二个 <strong>L</strong>：<strong>Leftmost derivation</strong>，自顶向下总是构造最左推导；</li>
    <li>括号中的 <strong>(1)</strong>：<strong>At most 1 lookahead token</strong>，每步最多向前偷看 1 个输入 token 做决策。</li>
  </ul>
  <p><strong>3. 为什么 <code>L → id ; | id , L</code> 是 LL(2) 而非 LL(1)？</strong> 因为两条产生式都以 <code>id</code> 开头！只偷看 1 个 token（都是 <code>id</code>）无法区分，必须多偷看第 2 个 token（是 <code>;</code> 还是 <code>,</code>），故为 <strong>LL(2)</strong>。工程中我们不希望写 LL(k)（k&gt;1 实现麻烦），而是改写文法使之成为 LL(1)。</p>
  <p><em>（澄清 Slide 28：“Predictive parsers can always be implemented by a recursive parser without using lookahead tokens”——原文措辞容易引起误解，预测分析器<strong>必须</strong>偷看 1 个 lookahead token 来选产生式，它省掉的是“回溯栈”而不是 lookahead。）</em></p>
</div>

<h3 id="lec05-lf">3.3 文法手术一：左因子提取（Left Factoring）（Slide 18–20） """ + ppt_btn("Lec05", 19) + r"""</h3>
<p><strong>要解决的病因</strong>：同一非终结符的多条产生式右部具有<strong>相同的非空前缀 [[M: \alpha]]</strong>（公共左因子），导致只看 1 个 token 无法决定选哪条。</p>
<p><strong>变换模板（Slide 20）</strong>：设非终结符 [[M: A]] 有产生式（其中 [[M: \alpha \neq \varepsilon]]，[[M: \gamma_j]] 是不以 [[M: \alpha]] 开头的其余分支）：</p>
[[D: A \to \alpha\beta_1 \mid \alpha\beta_2 \mid \dots \mid \alpha\beta_k \mid \gamma_1 \mid \dots \mid \gamma_n]]
<p>引入新非终结符 [[M: A']]，“先吃掉公共前缀 [[M: \alpha]]，把分叉推迟到读完 [[M: \alpha]] 之后再看下一个 token 决定”：</p>
[[D: A \to \alpha A' \mid \gamma_1 \mid \dots \mid \gamma_n,\qquad A' \to \beta_1 \mid \beta_2 \mid \dots \mid \beta_k]]
<p><strong>原例演示（Slide 19）</strong>：<code>L → id ; | id , L</code> 提取公共前缀 <code>id</code> 后得：<code>L → id L'</code>，<code>L' → ; | , L</code>。现在面对 <code>id</code> 唯一选 <code>L → id L'</code>，消除了 <code>id</code> 后到达 <code>L'</code> 再看 1 个 token 是 <code>;</code> 还是 <code>,</code> 就能唯一决策！</p>
<ul>
  <li><strong>变化检验</strong>：① <strong>语言集合不变</strong>；② <strong>语法树增加了一层节点 [[M: A']]</strong>，但运算结合性与优先级（若原本同层）不受影响。</li>
</ul>

<h3 id="lec05-lre">3.4 文法手术二：左递归消除（Left Recursion Elimination）（Slide 21–24） """ + ppt_btn("Lec05", 21) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 要解决的病因</strong>：形如 <code>A → A , id | id</code> 的规则，没有公共前缀，却依然不能用 LL(1) 分析！因为右部开头是非终结符 <code>A</code>，词法分析器交来的 lookahead 永远是终结符，不可能见到 <code>A</code>；如果强行递归调用 <code>match_A()</code>，会在未消耗任何输入时陷入无限死循环。</p>
  <p><strong>2. 正式定义（修正 Slide 22 记号）</strong>：若存在<strong>至少一步（[[M: \ge 1]] 步）</strong>的非空推导 [[M: A \Rightarrow^+ A\alpha]]，则称文法是<strong>左递归的（Left-Recursive）</strong>（<em>注：Slide 22 写成 [[M: \Rightarrow^*]]，若含 0 步则任何非终结符都满足 [[M: A \Rightarrow^0 A]]，严格定义必须为 [[M: \Rightarrow^+]]！</em>）。只一步完成的叫<strong>直接左递归（Direct Left Recursion）</strong>；跨多步如 <code>A ⇒ Bα ⇒ Aβα</code> 叫<strong>间接左递归（Indirect Left Recursion）</strong>。</p>
  <p><strong>3. 消除公式（Slide 23–24）</strong>：对直接左递归</p>
  [[D: A \to A\alpha_1 \mid \dots \mid A\alpha_k \mid \beta_1 \mid \dots \mid \beta_n]]
  <p>其中每个 [[M: \beta_j]] <strong>不以 [[M: A]] 开头</strong>。它们生成的串集本质上是“先由某个 [[M: \beta_j]] 打底，再向右重复接 0 个或多个 [[M: \alpha_i]]”。因此改写为<strong>右递归尾链</strong>：</p>
  [[D: A \to \beta_1 A' \mid \dots \mid \beta_n A',\qquad A' \to \alpha_1 A' \mid \dots \mid \alpha_k A' \mid \varepsilon]]
</div>
""" + alert_box("warning", "原课件两处细节核对（Lec05 Slide 21 &amp; Slide 23）", r"""
<ul>
  <li><strong>Slide 21</strong>：第 7 行误写为 <code>the parser uses A -> id;</code>（多了一个分号，原文产生式为 <code>A → id | A, id</code>）。</li>
  <li><strong>Slide 23</strong>：底部注记指出若不写 <code>ε</code> 而改成 <code>A' → αA' | α</code>，不仅仍然有公共前缀 <code>α</code> 导致<strong>不是 LL(1)</strong>，而且<strong>丢掉了 0 次出现 α 的情况（无法单独派生出 β）</strong>，因此必须带 <code>ε</code>！</li>
</ul>
""") + r"""

<h3 id="lec05-limits">3.5 综合演练（Slide 25）与左递归消除的四大影响与局限（Slide 26–27） """ + ppt_btn("Lec05", 25) + r"""</h3>
<p><strong>Slide 25 课堂习题完整变换</strong>：给定 <code>E → E + T | E - T | T</code>，<code>T → id | (E)</code>。</p>
<ol>
  <li>此处不存在可提取公共前缀，但 <code>E</code> 存在两个直接左递归分支（[[M: \alpha_1 = +T, \alpha_2 = -T]]，[[M: \beta_1 = T]]）。</li>
  <li>套用公式消除左递归，得：<br/>
    <code>E → T E'</code><br/>
    <code>E' → + T E' | - T E' | ε</code><br/>
    <code>T → id | ( E )</code>
  </li>
</ol>
{svg_assoc}

<p><strong>专项检验：左递归消除前后对四个维度的全面检查</strong>：</p>
<div class="table-wrap"><table>
  <thead><tr><th>检查维度</th><th>变换前（<code>E → E-T | T</code>）</th><th>变换后（<code>E → TE', E' → -TE' | ε</code>）</th></tr></thead>
  <tbody>
    <tr><td><strong>① 所定义语言 [[M: L(G)]]</strong></td><td colspan="2"><strong>完全等价</strong>（生成的终结符字符串集合一模一样）。</td></tr>
    <tr><td><strong>② 具体语法树（Parse Tree）</strong></td><td>向左下方深生长（Left-branching）。</td><td><strong>向右下方的尾递归链条</strong>（引入了辅助节点 <code>E'</code> 与 <code>ε</code> 叶）。</td></tr>
    <tr><td><strong>③ 结合性（Associativity）</strong></td><td>天然表达<strong>左结合</strong> <code>(id - id) - id</code>（若赋值为 <code>10-3-2 = 5</code>）。</td><td>若按具体语法树朴素自底向上求值，会误算成<strong>右结合</strong> <code>id - (id - id)</code>（<code>10-(3-2) = 9</code>）！</td></tr>
    <tr><td><strong>④ AST 构造修复方法</strong></td><td>直接按左子减右子构造 AST。</td><td><strong>并非不能恢复！</strong>可在递归下降/属性计算中用<strong>累加器继承属性（或 while 循环左折叠）</strong>把左操作数往右下传递，仍能构造出左结合 AST（只是增加实现负担，Slide 26）。</td></tr>
  </tbody>
</table></div>

<p><strong>自顶向下 LL(1) 的根本局限（Slide 27）</strong>：即便对某些无二义文法做完消左递归和提左因子，它仍然<strong>不是 LL(1)</strong>！例如 Lec04 的无二义悬空 <code>else</code> 文法，对其中的 <code>U → if (E) S | if (E) M else U</code> 提取左因子得 <code>U → if (E) U'</code>，<code>U' → S | M else U</code>。但在 <code>U'</code> 处，因为 <code>S</code> 也能派生出 <code>if (E) M else ...</code> 或 <code>M</code> 本身，面对前瞻符号 <code>else</code> 或后续分叉仍存在冲突（具体将在 Lec06 用 FIRST/FOLLOW 精确证明）。</p>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec05-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>消左递归时忘记检查“β 不能以 A 开头”，或把 α 漏掉多个符号</strong>：例如 <code>E → E + T | T</code> 中，[[M: \alpha = +T]]（必须带上 <code>T</code>，不能只写 <code>+</code>！）。</li>
  <li><strong>把左因子提取和消左递归的顺序搞反或漏做其一</strong>：例如在 <code>A → A a | A b | c</code> 中，若先提左因子会抽出公共 <code>A</code>，变成 <code>A → A A' | c</code> 依然左递归！因此<strong>先消直接左递归（把 α₁=a, α₂=b 统一放到 A'）更简洁</strong>：<code>A → c A', A' → a A' | b A' | ε</code>；若遇公共终结符前缀（如 <code>L → id ; | id , L</code>）则提左因子。</li>
  <li><strong>以为消左递归“改变了对偶语言”</strong>：语言（字符串集合）<strong>完全不变</strong>，改变的是<strong>语法树形状和直接结合性</strong>。</li>
  <li><strong>忽略间接左递归</strong>：如 <code>S → Aa | b, A → Sc | d</code> 中虽然单条规则看似不左递归，但 <code>S ⇒ Aa ⇒ Sca</code> 构成 2 步左递归（标准做法是先将 <code>A</code> 代入 <code>S</code> 化成直接左递归再消除）。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法 ==================== -->
<h2 id="lec05-methods">5. 解题方法与标准作答步骤</h2>
<div class="concept-card">
  <h4>标准步骤：改造文法为 LL(1) 候选文法</h4>
  <ol>
    <li><strong>Step 1：消歧义</strong>（若有显式冲突先分层定优先级）。</li>
    <li><strong>Step 2：消除左递归</strong>（先消间接左递归，再对每个含 <code>A → Aα₁ | ... | β₁ | ...</code> 的非终结符改写为 <code>A → βᵢA', A' → αⱼA' | ε</code>）。</li>
    <li><strong>Step 3：提取左因子</strong>（找出右部有最长公共前缀 [[M: \alpha]] 的分支群，抽出 <code>A → αA', A' → β₁ | ...</code>，反复提取直到无公共前缀为止）。</li>
    <li><strong>Step 4：验算</strong>（任取 1–2 个短句子验证原语言与新文法都能生成；若出现多个 <code>A'</code> 或 <code>ε</code>，留待 Lec06 算 FIRST/FOLLOW 填表复核）。</li>
  </ol>
</div>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec05-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（消左递归与提左因子综合）</strong>：对文法 <code>S → S a b | S a c | d | d e</code> 消除左递归并提取左因子。</p>
""" + answer_details(r"""
<ol>
  <li><strong>先消直接左递归</strong>：[[M: \alpha_1 = ab,\; \alpha_2 = ac,\; \beta_1 = d,\; \beta_2 = de]]：
    <pre>S  → d S' | d e S'
S' → a b S' | a c S' | ε</pre>
  </li>
  <li><strong>再对 <code>S</code> 和 <code>S'</code> 分别提左因子</strong>：
    <ul>
      <li><code>S</code> 有公共前缀 <code>d</code>（剩余为 <code>S'</code> 与 <code>e S'</code>），引入 <code>S₁</code>；</li>
      <li><code>S'</code> 前两条有公共前缀 <code>a</code>（剩余为 <code>b S'</code> 与 <code>c S'</code>），引入 <code>S₂</code>。</li>
    </ul>
    <pre>S  → d S₁
S₁ → S' | e S'
S' → a S₂ | ε
S₂ → b S' | c S'</pre>
  </li>
</ol>
<p><strong>检查点</strong>：新文法无任何左递归，且同一非终结符下没有任何两个产生式以相同符号开头（需在 Lec06 用 FIRST/FOLLOW 验证 <code>S₁</code> 的 <code>S'</code> 与 <code>e S'</code> 是否冲突）。</p>
""") + r"""

<p><strong>练习 2（间接左递归消除，补充常见考题）</strong>：消除文法 <code>S → A a | b</code>，<code>A → A c | S d | ε</code> 中的全部左递归。</p>
""" + answer_details(r"""
<ol>
  <li>按非终结符顺序 <code>S, A</code>：先将 <code>S</code> 的右部代入 <code>A → S d</code>，得 <code>A → A c | A a d | b d | ε</code>。</li>
  <li>此时 <code>A</code> 仅有直接左递归（[[M: \alpha_1 = c,\; \alpha_2 = ad,\; \beta_1 = bd,\; \beta_2 = \varepsilon]]），套用公式消除：
    <pre>S  → A a | b
A  → b d A' | A'
A' → c A' | a d A' | ε</pre>
  </li>
</ol>
<p><strong>检查点</strong>：<code>S</code> 能否派生出 <code>ba</code>？<code>S ⇒ Aa ⇒ A'a ⇒ a</code>（因为 <code>A→A'→ε</code>，等价于原 <code>A→ε</code> 再接 <code>a</code>，正确！）。</p>
""") + r"""

<p><strong>练习 3（概念与原因解释）</strong>：为什么说“消除了左递归并提取了左因子的文法，依然未必是 LL(1) 文法”？请用简短理由说明。</p>
""" + answer_details(r"""
<p>即使两条产生式右部表面上以不同的非终结符（或含 <code>ε</code> 分支）开头，它们所能派生出的<strong>第一个终结符集合（FIRST 集）仍然可能相交</strong>；或者某个可空非终结符的 FIRST 与 FOLLOW 相交（例如练习 1 中的 <code>S₁ → S' | e S'</code> 看似前缀不同，但若 <code>S'</code> 后面能跟 <code>e</code> 或重叠符号就会冲突，以及 Slide 27 的悬空 <code>else</code> 文法）。只有预测分析表每个格子至多 1 条规则才算真正的 LL(1)。</p>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec05-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>手术/概念</th><th>核心模板与注意点</th></tr></thead>
  <tbody>
    <tr><td>LL(1) 含义</td><td>Left-to-right scan + Leftmost derivation + 1 lookahead token。</td></tr>
    <tr><td>提左因子</td><td><code>A → αβ₁ | αβ₂ | γ</code> ⇒ <code>A → αA' | γ</code>, <code>A' → β₁ | β₂</code>。</td></tr>
    <tr><td>消左递归</td><td><code>A → Aα | β</code> ⇒ <code>A → βA'</code>, <code>A' → αA' | ε</code>（<strong>别忘 <code>ε</code></strong>！）。</td></tr>
    <tr><td>结合性变化</td><td>消左递归不改变语言，但把左深树变为右倾链，需要语义动作维持左结合。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec05-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec04_Context_Free_Grammar.html">Lec04</a></strong>：将 CFG 转换为适合自顶向下扫描的等价形式。</li>
  <li><strong>下启 <a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06</a> &amp; <a href="Lec07_Bottom_Up_Parsing.html">Lec07</a></strong>：Lec06 用 FIRST/FOLLOW 验证改写后的文法并构造非递归分析表；Lec07 因消左递归破坏左结合结构而引入自底向上分析。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 29</td><td>Cover / Outline / End</td><td>前置说明中留痕。</td></tr>
    <tr><td>Slide 3–14</td><td>Parser / Top-down / Recursive-Descent / Implementation / Disadvantage</td><td>对应 3.1 节：DFS 句型回溯树图 5-1、<code>match_A()</code> 完整中文注释代码与 Slide 14 澄清。</td></tr>
    <tr><td>Slide 15–17, 28</td><td>Predictive Parser / LL(1) / (Recursive) Predictive Parsers</td><td>对应 3.2 节：LL(1) 与 LL(2) 对比、lookahead 机制与 Slide 28 澄清。</td></tr>
    <tr><td>Slide 18–20</td><td>Left-Factoring</td><td>对应 3.3 节：提左因子一般公式与 <code>L → id L'</code> 实例。</td></tr>
    <tr><td>Slide 21–24</td><td>Left Recursion Elimination</td><td>对应 3.4 节：左递归正式条件（<code>⇒+</code> 勘误）、消除公式及 Slide 21/23 勘误。</td></tr>
    <tr><td>Slide 25–27</td><td>Exercise / Limitations</td><td>对应 3.5 节：Slide 25 解答、结合性影响图 5-2 与悬空 else 非 LL(1) 局限。</td></tr>
  </tbody>
</table></div>
"""
    svg_merged = body.replace("{svg_dfs}", svg_dfs).replace("{svg_assoc}", svg_assoc)

    render_page(
        page_id="lec05",
        badge="Lec05",
        short_title="自顶向下分析：递归下降、左因子与消左递归",
        full_title="Lecture 05 自顶向下语法分析",
        source_desc="Lec05 Syntax Analysis - Top-Down Parsing.pptx（共 29 页）",
        body_html=svg_merged,
        ppt_decks=[{"tag": "Lec05", "label": "Lec05 · Top-Down Parsing", "count": 29}],
        prev_page=("Lec04_Context_Free_Grammar.html", "Lec04 上下文无关文法与 PDA"),
        next_page=("Lec06_Nonrecursive_Predictive_Parser.html", "Lec06 FIRST/FOLLOW 与 LL(1) 表"),
        out_path=OUT_ROOT / "Lec05_Top_Down_Parsing.html",
    )


# ==============================================================================
# LEC 06: Nonrecursive Predictive Parser (FIRST, FOLLOW, LL(1) Table)
# ==============================================================================

def build_lec06() -> None:
    # Programmatic verification & trace generation via algo_verifier
    nts_e = ["E", "E'", "T", "T'", "F"]
    ts_e = ["id", "+", "*", "(", ")"]
    prods_e = [
        ("E", ["T", "E'"]),
        ("E'", ["+", "T", "E'"]), ("E'", ["ε"]),
        ("T", ["F", "T'"]),
        ("T'", ["*", "F", "T'"]), ("T'", ["ε"]),
        ("F", ["(", "E", ")"]), ("F", ["id"]),
    ]
    f_e, fl_e, _, tbl_e = av.compute_first_follow(nts_e, ts_e, prods_e, "E")
    ok_paren, tr_paren = av.trace_ll1("E", tbl_e, ["(", "id", "+", "id", ")", "*", "id"])
    assert ok_paren and len(tr_paren) == 24
    ok_noparen, tr_noparen = av.trace_ll1("E", tbl_e, ["id", "+", "id", "*", "id"])
    assert ok_noparen
    ok_err, tr_err = av.trace_ll1("E", tbl_e, ["id", "+", "*", "id"])
    assert not ok_err

    # Slide 38/48/59 Grammar
    nts_59 = ["E", "E'", "T"]
    ts_59 = ["id", "+", "-", "(", ")"]
    prods_59 = [
        ("E", ["T", "E'"]),
        ("E'", ["+", "T", "E'"]), ("E'", ["-", "T", "E'"]), ("E'", ["ε"]),
        ("T", ["id"]), ("T", ["(", "E", ")"]),
    ]
    f_59, fl_59, _, tbl_59 = av.compute_first_follow(nts_59, ts_59, prods_59, "E")
    ok_59, tr_59 = av.trace_ll1("E", tbl_59, ["id", "-", "(", "id", "+", "id", ")"])
    assert ok_59

    # Assignment 2 Q2-style grammar verification
    nts_q2 = ["P", "Q", "R", "E", "E'", "T"]
    ts_q2 = ["∀", "∃", "id", "=", "+", "(", ")"]
    prods_q2 = [
        ("P", ["Q", "id", "R"]),
        ("Q", ["∀"]), ("Q", ["∃"]),
        ("R", ["E", "=", "E"]),
        ("E", ["T", "E'"]),
        ("E'", ["+", "T", "E'"]), ("E'", ["ε"]),
        ("T", ["(", "E", ")"]), ("T", ["id"]),
    ]
    f_q2, fl_q2, _, tbl_q2 = av.compute_first_follow(nts_q2, ts_q2, prods_q2, "P")
    assert all(len(v) == 1 for v in tbl_q2.values())
    ok_q2, tr_q2 = av.trace_ll1("P", tbl_q2, ["∀", "id", "(", "id", "+", "id", ")", "+", "id", "=", "id", "+", "(", "id", "+", "id", ")"])
    assert ok_q2

    trace_24_html = render_ll1_trace_table(tr_paren)
    trace_17_html = render_ll1_trace_table(tr_noparen)
    trace_err_html = render_ll1_trace_table(tr_err)
    trace_59_html = render_ll1_trace_table(tr_59)

    svg_ll1_arch = svg_figure(
        r"""
<defs>
  <marker id="arr6" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <path d="M0,0 L8,3 L0,6 z" fill="#475569"/>
  </marker>
</defs>
<!-- Input buffer -->
<rect x="40" y="24" width="290" height="44" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="185" y="42" text-anchor="middle" font-size="12" font-weight="700" fill="#1d4ed8">输入缓冲区 (Input Buffer)</text>
<text x="185" y="59" text-anchor="middle" font-size="12" font-family="monospace">a₁  a₂  …  [a]  …  $</text>
<line x1="185" y1="68" x2="185" y2="108" stroke="#475569" stroke-width="1.8" marker-end="url(#arr6)"/>
<text x="200" y="92" font-size="11" fill="#475569">lookahead = a</text>

<!-- Driver program -->
<rect x="115" y="112" width="235" height="62" rx="10" fill="#dcfce7" stroke="#16a34a" stroke-width="2.2"/>
<text x="232" y="137" text-anchor="middle" font-size="13" font-weight="700" fill="#15803d">LL(1) 表驱动程序</text>
<text x="232" y="158" text-anchor="middle" font-size="11" fill="#166534">比对栈顶 X 与 a → 决定 Match/Expand/Accept</text>

<!-- Stack on left/bottom -->
<rect x="40" y="210" width="290" height="46" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="185" y="229" text-anchor="middle" font-size="12" font-weight="700" fill="#b45309">显式分析栈 (Stack，左底 → 右顶)</text>
<text x="185" y="247" text-anchor="middle" font-size="12" font-family="monospace">$   E'   T   [X]  ← Top</text>
<line x1="185" y1="210" x2="185" y2="177" stroke="#475569" stroke-width="1.8" marker-end="url(#arr6)"/>

<!-- Parsing Table M[X, a] -->
<rect x="430" y="55" width="290" height="165" rx="10" fill="#f8fafc" stroke="#475569" stroke-width="2"/>
<text x="575" y="80" text-anchor="middle" font-size="13" font-weight="700">二维预测分析表 M[X, a]</text>
<line x1="430" y1="92" x2="720" y2="92" stroke="#cbd5e1"/>
<text x="468" y="115" font-size="11.5" font-weight="700">M \ a</text>
<text x="530" y="115" font-size="11.5" font-weight="700">id</text>
<text x="600" y="115" font-size="11.5" font-weight="700">+</text>
<text x="670" y="115" font-size="11.5" font-weight="700">$</text>
<text x="468" y="142" font-size="11.5">E</text>
<text x="530" y="142" font-size="11" fill="#15803d">E→TE'</text>
<text x="600" y="142" font-size="11" fill="#94a3b8">ERR</text>
<text x="670" y="142" font-size="11" fill="#94a3b8">ERR</text>
<text x="468" y="170" font-size="11.5">E'</text>
<text x="530" y="170" font-size="11" fill="#94a3b8">ERR</text>
<text x="600" y="170" font-size="11" fill="#15803d">E'→+TE'</text>
<text x="670" y="170" font-size="11" fill="#15803d">E'→ε</text>
<text x="575" y="204" text-anchor="middle" font-size="11" fill="#475569">空白单元格一律表示 Syntax Error</text>

<line x1="350" y1="135" x2="426" y2="135" stroke="#475569" stroke-width="1.8" marker-end="url(#arr6)"/>
<line x1="426" y1="155" x2="353" y2="155" stroke="#16a34a" stroke-width="1.8" marker-end="url(#arr6)"/>
<text x="389" y="128" text-anchor="middle" font-size="10.5" fill="#475569">查 (X, a)</text>
<text x="389" y="171" text-anchor="middle" font-size="10.5" fill="#15803d">返回产生式</text>
""",
        "图 6-1：LL(1) 非递归表驱动预测分析器四大组件与运行循环（Slide 4–5）",
        width=760,
        height=272,
    )

    body = r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h1>Lecture 06 · 非递归预测分析：FIRST、FOLLOW 与 LL(1) 分析表（Nonrecursive Parser）</h1>
<p><span class="source-tag">来源：Lec06 Syntax Analysis - Nonrecursive Parser.pptx（第 1–60 张幻灯片）</span> <span class="supp-tag">含多可空符号链例题 &amp; Assignment 2 Q2 同型核对</span></p>

<h2 id="lec06-goals">1. 学习目标</h2>
<ul>
  <li>能够清楚说明<strong>非递归表驱动预测分析器（Table-Driven Predictive Parser）</strong>的工作机制、栈方向约定（左底右顶）以及输入结束符 <code>$</code> 的作用。</li>
  <li>能够严格按算法逐轮手工迭代计算任意 CFG 的 <strong>FIRST 集</strong>（含符号串 <code>First(X₁...Xₙ)</code>）与 <strong>FOLLOW 集</strong>，交代每轮增量、触发产生式及停止条件。</li>
  <li>能够完整构造 <strong>LL(1) 预测分析表</strong> <code>M[A, a]</code>，标出每个非空表项对应的填表规则、解释空白格含义，并诊断产生表内多重入口（冲突）的文法。</li>
  <li>能够手推输入串（含正确串与错误串）在 LL(1) 分析表上的完整步骤轨迹，并理解 <code>SELECT</code> 集合与可空性 <code>NULLABLE</code> 的等价联系。</li>
</ul>
""" + km_flow([
    ("消除左递归 &amp; 提左因子", "得到 LL(1) 候选文法"),
    ("计算 FIRST(X)", "能推导出的首终结符及 ε"),
    ("计算 FOLLOW(A)", "紧跟在 A 后方的终结符及 $"),
    ("构造分析表 M[A,a]", "Rule 1 填 FIRST / Rule 2 填 FOLLOW"),
    ("表驱动栈运行", "匹配/查表展开/报错/接受")
]) + r"""

<!-- ==================== MODULE 2: 前置知识与本课约定 ==================== -->
<h2 id="lec06-prereq">2. 前置知识与本讲符号约定（务必先看）</h2>
<ul>
  <li>回顾 <a href="Lec05_Top_Down_Parsing.html#lec05-ll1">Lec05</a>：LL(1) 含义、左因子提取与左递归消除。</li>
  <li><strong>本讲核心约定（Slide 5–6, 33, 41, 49）</strong>：
    <ol>
      <li><strong>栈方向约定</strong>：Slide 6 明确将栈横写在一行内，<strong>最左边 <code>$</code> 为栈底，最右边为栈顶</strong>（例如 <code>$E'T</code> 的栈顶是 <code>T</code>；压入右部 <code>TE'</code> 时从右到左逆序入栈，即先压 <code>E'</code> 再压 <code>T</code>，使最左符号 <code>T</code> 位于栈顶！）。</li>
      <li><strong>输入结束符约定</strong>：在待分析输入串末尾人为追加人工终结符 <code>$</code>；初始栈为 <code>$S</code>（[[M: S]] 为开始符号）。</li>
      <li><strong>可空性（NULLABLE）表达约定</strong>：本课程讲义<strong>不单独设立 <code>NULLABLE(X)</code> 布尔表</strong>，而是统一用 <strong>[[M: \varepsilon \in \text{First}(X)]]</strong> 表示符号 [[M: X]] 可推导为空串（[[M: X \Rightarrow^* \varepsilon]]）。（若其他教材出现 <code>NULLABLE(X)</code>，二者完全等价：[[M: \text{NULLABLE}(X) \iff \varepsilon \in \text{First}(X)]]）。</li>
    </ol>
  </li>
  <li><strong>行政与提纲页留痕（Slide 1–2, 60）</strong>：封面、Outline 与结束页。</li>
</ul>

<!-- ==================== MODULE 3: 主体讲解 ==================== -->
<h2 id="lec06-body">3. 主体精讲</h2>

<h3 id="lec06-driver">3.1 表驱动非递归分析器的工作原理（Slide 3–31） """ + ppt_btn("Lec06", 5) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：Lec05 的递归预测分析器虽然消除了回溯，但每个非终结符都要写一个递归函数，函数调用与返回开销大。如果直接用一张二维查表 <code>M[非终结符 A, 前瞻终结符 a]</code> 配一个显式栈，就可以用纯粹的 <code>while</code> 循环完成全部解析！</p>
  <p><strong>2. 使用阶段（表驱动算法，Slide 5）</strong>：输入待测串（末尾加 <code>$</code>）与已建好的表 <code>M</code>，栈初始化为 <code>$E</code>。每步看栈顶符号 <code>X</code> 和当前输入符号 <code>a</code>：</p>
  <ul>
    <li>若 <code>X == '$'</code> 且 <code>a == '$'</code>：<strong>ACCEPT</strong>，成功结束；</li>
    <li>若 <code>X</code> 是终结符且 <code>X == a</code>：<strong>MATCH</strong>，弹出栈顶 <code>X</code> 并让输入指针前进一格；</li>
    <li>若 <code>X</code> 是终结符但 <code>X != a</code>：<strong>Syntax Error</strong>（栈顶期待的终结符没等来）；</li>
    <li>若 <code>X</code> 是非终结符：查表 <code>M[X, a]</code>：若为空白则 <strong>Syntax Error</strong>；若为 <code>X → Y₁Y₂...Yₖ</code>，则弹出 <code>X</code>，并将 <code>Yₖ ... Y₁</code> <strong>逆序压栈</strong>（若右部为 <code>ε</code> 则只弹栈不压入任何符号！）。</li>
  </ul>
</div>
""" + svg_ll1_arch + r"""

""" + alert_box("warning", "原课件重要提醒：Slide 6 与 Slide 7–30 输入串不一致！", r"""
<p>Slide 6 题干写的是 <code>try to parse id+id*id</code>，但从 Slide 7 到 Slide 30 的实际 24 步表格追踪的是另一个带括号的串 <strong><code>(id+id)*id$</code></strong>！本讲已用程序对两条输入都进行了 100% 精确验算，下面同时列出 <code>(id+id)*id$</code>（Slide 7–30 原迹，24 步）与 <code>id+id*id$</code>（Slide 6 题面串，17 步）供你对照！</p>
""") + r"""

<p><strong>【使用阶段完整追踪 1】Slide 7–30 原表对应输入 <code>(id+id)*id$</code>（24 步，表详见 3.4 节）</strong>：</p>
""" + trace_24_html + r"""

<p><strong>【使用阶段完整追踪 2】Slide 6 题面输入 <code>id+id*id$</code>（17 步）</strong>：</p>
""" + answer_details(trace_17_html, "点击展开 Slide 6 题面串 id+id*id$ 的 17 步完整轨迹") + r"""

<p><strong>【出错输入追踪】Slide 31 错误串 <code>id + * id$</code> 报错精准定位</strong>：</p>
""" + trace_err_html + r"""
<p><strong>报错解读</strong>：在 <code>id</code> 与 <code>+</code> 均顺利匹配后，分析栈顶部露出等待右操作数的非终结符 <code>T</code>，而输入流下一个符号却是乘号 <code>*</code>；查表发现 <code>M[T, *]</code> 为空白，分析器立即在 step 6 准确定位语法错误！</p>

<h3 id="lec06-first">3.2 FIRST 集合定义与迭代计算算法（Slide 32–39） """ + ppt_btn("Lec06", 33) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 直觉与正式定义</strong>：[[M: \text{First}(\alpha)]] 是由符号串 [[M: \alpha]] 能推导出的所有串的<strong>第一个终结符</strong>组成的集合；如果 [[M: \alpha \Rightarrow^* \varepsilon]]，则 [[M: \varepsilon]] 也放入 [[M: \text{First}(\alpha)]]。</p>
  <p><strong>2. 单个文法符号 [[M: \text{First}(X)]] 不动点算法（Slide 33，适用于任何 CFG，不限于 LL(1)）</strong>：</p>
  <ol>
    <li><strong>Rule 1（终结符基准）</strong>：若 [[M: X]] 是终结符，则 [[M: \text{First}(X) = \{X\}]]。</li>
    <li><strong>Rule 2（直接空产生式）</strong>：若 [[M: X]] 是非终结符且存在产生式 [[M: X \to \varepsilon]]，则将 [[M: \varepsilon]] 加入 [[M: \text{First}(X)]]。</li>
    <li><strong>Rule 3（首符号传递）</strong>：若 [[M: X \to Y_1 Y_2 \dots Y_k]]，则将 [[M: \text{First}(Y_1) \setminus \{\varepsilon\}]] 加入 [[M: \text{First}(X)]]。</li>
    <li><strong>Rule 4（可空前缀穿透）</strong>：若 [[M: X \to Y_1 Y_2 \dots Y_k]] 且对前面所有 [[M: 1 \le j \le i]] 都有 [[M: \varepsilon \in \text{First}(Y_j)]]，则将 [[M: \text{First}(Y_{i+1}) \setminus \{\varepsilon\}]] 加入 [[M: \text{First}(X)]]。</li>
    <li><strong>Rule 5（全串皆空）</strong>：若对所有 [[M: 1 \le i \le k]] 均有 [[M: \varepsilon \in \text{First}(Y_i)]]，则将 [[M: \varepsilon]] 加入 [[M: \text{First}(X)]]。</li>
    <li>不断重复 Rule 1–5 <strong>直到一轮扫描没有任何集合新增元素（达到不动点）</strong>。</li>
  </ol>
  <p><strong>3. 符号串 [[M: \text{First}(X_1 X_2 \dots X_n)]] 的逐符号计算法则（Slide 39）</strong>：从左到右依次检查 [[M: X_1, X_2, \dots]]：把每个 [[M: \text{First}(X_i) \setminus \{\varepsilon\}]] 并入结果；一旦遇到某个 [[M: \varepsilon \notin \text{First}(X_i)]]（即不可空，能“挡住”后面），立即停下返回！只有当<strong>所有</strong> [[M: X_1 \dots X_n]] 都可空时，才把 [[M: \varepsilon]] 加入结果。（例如 Slide 39 中 <code>A → aAB | ε, B → b</code>，计算 <code>First(AB)</code>：先取 <code>First(A)\{ε}={a}</code>；因 <code>ε∈First(A)</code> 穿透到 <code>B</code>，并入 <code>First(B)={b}</code>；因 <code>ε∉First(B)</code> 停下且不加 <code>ε</code>，故 <code>First(AB)={a, b}</code>。）</p>
</div>

<p><strong>【算法全过程演练 1】教材表达式文法 FIRST 逐轮追踪（Slide 34–37）</strong>：<br/>
文法：<code>E → TE'</code>，<code>E' → +TE' | ε</code>，<code>T → FT'</code>，<code>T' → *FT' | ε</code>，<code>F → (E) | id</code>。</p>
<div class="table-wrap"><table>
  <thead><tr><th>迭代轮次</th><th>触发产生式与使用规则</th><th>发生变化的集合与新增元素</th><th>是否继续</th></tr></thead>
  <tbody>
    <tr><td><strong>初始化 / 第 1 轮</strong></td><td>Rule 1（终结符）；Rule 2（<code>E'→ε</code>, <code>T'→ε</code>）；Rule 3（<code>E'→+TE'</code>, <code>T'→*FT'</code>, <code>F→(E)</code>, <code>F→id</code> 首符均为终结符）</td><td>终结符均得自身；<code>First(E') = {ε, +}</code>；<code>First(T') = {ε, *}</code>；<code>First(F) = {(, id}</code>；此时 <code>E, T</code> 尚为空</td><td>集合有变化 → <strong>继续</strong></td></tr>
    <tr><td><strong>第 2 轮</strong></td><td>Rule 3 应用于 <code>T → F T'</code>（因 <code>First(F)</code> 已有值，向 <code>T</code> 传播）</td><td><code>First(T)</code> 新增 <code>{(, id}</code>；因 <code>ε ∉ First(F)</code>，不检查 <code>T'</code></td><td>集合有变化 → <strong>继续</strong></td></tr>
    <tr><td><strong>第 3 轮</strong></td><td>Rule 3 应用于 <code>E → T E'</code>（因 <code>First(T)</code> 刚更新，向 <code>E</code> 传播）</td><td><code>First(E)</code> 新增 <code>{(, id}</code>；因 <code>ε ∉ First(T)</code>，不检查 <code>E'</code></td><td>集合有变化 → <strong>继续</strong></td></tr>
    <tr><td><strong>第 4 轮（终检）</strong></td><td>复扫全部 8 条产生式</td><td>无任何集合再增新元素（到达不动点）</td><td>无变化 → <strong>终止</strong></td></tr>
  </tbody>
</table></div>

<h3 id="lec06-follow">3.3 FOLLOW 集合与跨规则多轮传播（Slide 40–48） """ + ppt_btn("Lec06", 41) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 为什么需要 FOLLOW(A)（Slide 40）？</strong> 当非终结符 [[M: B]] 可以推导出空串（如 <code>B → bB | ε</code>，且 <code>A → BC, C → c</code>）时，如果输入看到了 <code>c</code>，分析器必须选择 <code>B → ε</code> 把 <code>B</code> 消掉才能让后面的 <code>C</code> 匹配 <code>c</code>！但 <code>ε</code> 永远不会出现在输入流里，分析器必须预先知道<strong>“紧跟在 <code>B</code> 右边合法出现的第一个终结符有哪些”</strong>——这就是 <code>FOLLOW(B)</code>。（<em>注：Slide 40 首句误写 <code>When a terminal produces ε</code>，实指 <strong>nonterminal</strong></em>）。</p>
  <p><strong>2. FOLLOW(X) 计算四条规则（Slide 41，注：FOLLOW 集合永远不含 [[M: \varepsilon]]，只含终结符和 <code>$</code>）</strong>：</p>
  <ol>
    <li><strong>Rule 1（开始符号）</strong>：将 <code>$</code> 放入开始符号 [[M: S]] 的 [[M: \text{Follow}(S)]] 中。</li>
    <li><strong>Rule 2（后继串首符）</strong>：若有产生式 [[M: X \to \dots Y_{i-1} Y_i \dots Y_k]]（记为 [[M: X \to \alpha A \beta]]），将 [[M: \text{First}(\beta) \setminus \{\varepsilon\}]] 加入 [[M: \text{Follow}(A)]]。（即紧跟在 [[M: A]] 后面的串 [[M: \beta]] 能开头的终结符）。</li>
    <li><strong>Rule 3（最右端继承）</strong>：若有产生式 [[M: X \to \alpha A]]（[[M: A]] 在最右端），将 [[M: \text{Follow}(X)]] 加入 [[M: \text{Follow}(A)]]。</li>
    <li><strong>Rule 4（后缀可空穿透继承）</strong>：若有产生式 [[M: X \to \alpha A \beta]] 且 [[M: \varepsilon \in \text{First}(\beta)]]（即 [[M: \beta]] 中所有符号都可空），同样将 [[M: \text{Follow}(X)]] 加入 [[M: \text{Follow}(A)]]。</li>
    <li>重复 Rule 2–4 <strong>直到所有 FOLLOW 集均不再增加元素</strong>。</li>
  </ol>
</div>

<p><strong>【算法全过程演练 2】教材表达式文法 FOLLOW 逐轮追踪（Slide 42–47）</strong>：</p>
<div class="table-wrap"><table>
  <thead><tr><th>步骤 / 轮次</th><th>触发产生式与使用规则</th><th>发生变化的 FOLLOW 集与增量</th><th>传播逻辑说明</th></tr></thead>
  <tbody>
    <tr><td>Step 1（Rule 1）</td><td><code>E</code> 是开始符号</td><td><code>Follow(E) = {$}</code></td><td>文件结束时 <code>$</code> 可跟在 <code>E</code> 后</td></tr>
    <tr><td>Step 2（Rule 2）</td><td><code>F→(E)</code>, <code>E→TE'</code>, <code>E'→+TE'</code>, <code>T→FT'</code>, <code>T'→*FT'</code></td><td><code>Follow(E) ∪= {)}</code> → <code>{$, )}</code><br><code>Follow(T) ∪= {+}</code>（因 <code>First(E')\ε={+}</code>）<br><code>Follow(F) ∪= {*}</code>（因 <code>First(T')\ε={*}</code>）</td><td>右部非终结符收集其右侧兄弟的 <code>First\ε</code></td></tr>
    <tr><td>Step 3（Rule 3）</td><td><code>E→TE'</code>, <code>E'→+TE'</code>, <code>T→FT'</code>, <code>T'→*FT'</code></td><td><code>Follow(E') ∪= Follow(E) = {$, )}</code><br><code>Follow(T') ∪= Follow(T) = {+}</code></td><td>处于产生式最右尾端的符号继承左部 FOLLOW</td></tr>
    <tr><td>Step 4（Rule 4）</td><td><code>E→TE'</code>（<code>ε∈First(E')</code>）；<code>T→FT'</code>（<code>ε∈First(T')</code>）</td><td><code>Follow(T) ∪= Follow(E) = {$, )}</code> → <code>{+, $, )}</code><br><code>Follow(F) ∪= Follow(T)</code>（此时暂含 <code>+</code>）→ <code>{*, +}</code></td><td>因 <code>E', T'</code> 皆可空，左部 FOLLOW 穿透到 <code>T, F</code></td></tr>
    <tr><td>Step 5（再扫 Rule 3/4）</td><td><code>T'</code> 继承更新后的 <code>Follow(T)</code>；<code>F</code> 继承更新后的 <code>Follow(T)</code></td><td><code>Follow(T') = {+, $, )}</code><br><code>Follow(F) = {*, +, $, )}</code></td><td><strong>多产生式链式传播典型案例</strong>：<code>E → T → F</code> 与 <code>E → T → T'</code>，下轮复扫无新增，<strong>终止</strong>！</td></tr>
  </tbody>
</table></div>

<p><strong>【专题强化例题】含连续可空符号、递归依赖与跨规则传播的文法（经 <code>algo_verifier.py</code> Check 4 验算）</strong>：<br/>
考虑文法：<code>(1) S → A B C</code>，<code>(2) A → a A | ε</code>，<code>(3) B → b | ε</code>，<code>(4) C → c S d | ε</code>。</p>
<div class="table-wrap"><table>
  <thead><tr><th>计算阶段</th><th>第 1 轮</th><th>第 2 轮</th><th>第 3 轮（不动点检查）</th><th>最终集合与重点难点解析</th></tr></thead>
  <tbody>
    <tr><td><strong>FIRST</strong></td><td><code>A:{a,ε}</code>, <code>B:{b,ε}</code>, <code>C:{c,ε}</code>；<br>对 <code>S→ABC</code>：Rule 3 加 <code>a</code>，因 <code>ε∈First(A)</code> Rule 4 加 <code>b</code>，因 <code>ε∈First(B)</code> 继续穿透加 <code>c</code>，因三者皆可空 Rule 5 加 <code>ε</code>！</td><td>复扫所有规则，<code>S,A,B,C</code> 均无新增</td><td>—（第 2 轮即止）</td><td><code>First(S)={a,b,c,ε}</code><br><code>First(A)={a,ε}</code>, <code>First(B)={b,ε}</code>, <code>First(C)={c,ε}</code><br><em>要点：右部 <code>ABC</code> 连续三个可空符号，<code>First(S)</code> 必须逐个穿透并最后纳入 <code>ε</code>！</em></td></tr>
    <tr><td><strong>FOLLOW</strong></td><td>Rule 1: <code>Follow(S)={$}</code>；<br><code>C→cSd</code> Rule 2: <code>Follow(S) ∪= {d}</code> → <code>{$, d}</code>；<br><code>S→ABC</code>：<br>• <code>Follow(A) ∪= First(BC)\ε = {b, c}</code>；因 <code>BC</code> 全可空，Rule 4 再加 <code>Follow(S)={$, d}</code>！<br>• <code>Follow(B) ∪= First(C)\ε = {c}</code>；因 <code>C</code> 可空，Rule 4 再加 <code>Follow(S)={$, d}</code>！<br>• <code>Follow(C) ∪= Follow(S)={$, d}</code>。</td><td>复扫全部规则（如 <code>A→aA</code> 仅自传 <code>Follow(A)</code>）</td><td>无新增 → <strong>终止</strong></td><td><code>Follow(S)={$, d}</code><br><code>Follow(A)={b, c, d, $}</code><br><code>Follow(B)={c, d, $}</code><br><code>Follow(C)={d, $}</code><br><em>要点：<code>S</code> 与 <code>C</code> 互相递归把 <code>d</code> 传进 <code>Follow(S)</code>，再经 <code>S→ABC</code> 一路穿透给 <code>C, B, A</code>！</em></td></tr>
  </tbody>
</table></div>

<h3 id="lec06-table">3.4 构造 LL(1) 预测分析表、SELECT 集与冲突诊断（Slide 49–59） """ + ppt_btn("Lec06", 49) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 构表规则（Slide 49）</strong>：对文法的<strong>每一条产生式 [[M: A \to \alpha]]</strong>，执行两步：</p>
  <ol>
    <li><strong>Rule 1</strong>：对 [[M: \text{First}(\alpha)]] 中的每一个终结符 [[M: a]]（<strong>注意剔除 [[M: \varepsilon]]！</strong>），将 [[M: A \to \alpha]] 填入 <code>M[A, a]</code>。</li>
    <li><strong>Rule 2</strong>：如果 [[M: \varepsilon \in \text{First}(\alpha)]]（注意：<strong>不只是字面写着 <code>A→ε</code>，任何右部能推空如 <code>A→BC</code> 的产生式也要触发本条！</strong>），则对 [[M: \text{Follow}(A)]] 中的每一个符号 [[M: b]]（含 <code>$</code>），将 [[M: A \to \alpha]] 填入 <code>M[A, b]</code>。</li>
    <li>表中所有其余空白格均表示<strong>语法错误（Syntax Error）</strong>。</li>
  </ol>
  <p><strong>2. 【补充讲解】与 SELECT 集合的联系</strong>：很多教材将“允许选择产生式 [[M: A \to \alpha]] 的前瞻终结符集合”直接定义为 <strong>[[M: \text{SELECT}(A \to \alpha)]]</strong>：</p>
  [[D: \text{SELECT}(A \to \alpha) = \begin{cases} \text{First}(\alpha), & \text{若 } \varepsilon \notin \text{First}(\alpha) \\ (\text{First}(\alpha) \setminus \{\varepsilon\}) \cup \text{Follow}(A), & \text{若 } \varepsilon \in \text{First}(\alpha) \end{cases}]]
  <p>这与上述 Rule 1 + Rule 2 <strong>完全等价</strong>！文法是 <strong>LL(1)</strong> 的充要条件就是：<strong>对于任意同一个非终结符 [[M: A]] 的任意两条不同产生式，它们的 SELECT 集两两不相交</strong>（即分析表 <code>M</code> 的每个单元格至多只有 1 条产生式）。</p>
</div>

<p><strong>完整构造结果：教材表达式文法 LL(1) 预测分析表（Slide 50–57，注明 Slide 51 文字漏写 <code>E'</code> 撇号应为 <code>M[E', +]</code>）</strong>：</p>
<div class="table-wrap"><table>
  <thead><tr><th>非终结符 \ 输入</th><th><code>id</code></th><th><code>+</code></th><th><code>*</code></th><th><code>(</code></th><th><code>)</code></th><th><code>$</code></th></tr></thead>
  <tbody>
    <tr><td><strong><code>E</code></strong></td><td><code>E→TE'</code><br><small>(Rule1: id∈First(TE'))</small></td><td>—（报错）</td><td>—（报错）</td><td><code>E→TE'</code><br><small>(Rule1: (∈First(TE'))</small></td><td>—（报错）</td><td>—（报错）</td></tr>
    <tr><td><strong><code>E'</code></strong></td><td>—</td><td><code>E'→+TE'</code><br><small>(Rule1: +∈First(+TE'))</small></td><td>—</td><td>—</td><td><code>E'→ε</code><br><small>(Rule2: )∈Follow(E'))</small></td><td><code>E'→ε</code><br><small>(Rule2: $∈Follow(E'))</small></td></tr>
    <tr><td><strong><code>T</code></strong></td><td><code>T→FT'</code><br><small>(Rule1: id∈First(FT'))</small></td><td>—</td><td>—</td><td><code>T→FT'</code><br><small>(Rule1: (∈First(FT'))</small></td><td>—</td><td>—</td></tr>
    <tr><td><strong><code>T'</code></strong></td><td>—</td><td><code>T'→ε</code><br><small>(Rule2: +∈Follow(T'))</small></td><td><code>T'→*FT'</code><br><small>(Rule1: *∈First(*FT'))</small></td><td>—</td><td><code>T'→ε</code><br><small>(Rule2: )∈Follow(T'))</small></td><td><code>T'→ε</code><br><small>(Rule2: $∈Follow(T'))</small></td></tr>
    <tr><td><strong><code>F</code></strong></td><td><code>F→id</code><br><small>(Rule1: id∈First(id))</small></td><td>—</td><td>—</td><td><code>F→(E)</code><br><small>(Rule1: (∈First((E)))</small></td><td>—</td><td>—</td></tr>
  </tbody>
</table></div>

<p><strong>【冲突文法定位案例】悬空 <code>else</code> 文法为什么不是 LL(1)？</strong><br/>
在 Lec05 Slide 27 提左因子后的无二义文法（<code>S → i E t S S' | a</code>，<code>S' → e S | ε</code>，<code>E → b</code> 简化模型，等价于 <code>U' → S | M else U</code>）中：<code>First(S' ) = {e, ε}</code>，且由 <code>S → i E t S S'</code> 可知 <code>Follow(S') = {$, e}</code>（外层 <code>e</code> 可以跟在空 <code>S'</code> 后面！）。因此填表时：<br/>
• 产生式 <code>S' → e S</code> 按 Rule 1 填入 <code>M[S', e]</code>；<br/>
• 产生式 <code>S' → ε</code> 按 Rule 2 对 <code>Follow(S')</code> 中的 <code>e</code> 也填入 <code>M[S', e]</code>！<br/>
结果在单元格 <strong><code>M[S', e]</code> 同时出现两条产生式 <code>{S'→eS, S'→ε}</code></strong>，发生 LL(1) 冲突！（工程上按“最近匹配”取 <code>S' → e S</code> 即可消歧。）</p>

<p><strong>【综合检验】Slide 38 / 48 / 59 课堂练习全解 &amp; 改造后重新校验</strong>：<br/>
文法：<code>E → TE'</code>，<code>E' → +TE' | -TE' | ε</code>，<code>T → id | (E)</code>（注意这是对 <code>E → E+T | E-T | T</code> 消除左递归后的结果，下面重算 FIRST/FOLLOW 并建表验证它确实是 LL(1)）：</p>
""" + answer_details(f"""
<ul>
  <li><strong>FIRST</strong>：<code>First(E) = First(T) = {{(, id}}</code>；<code>First(E') = {{+, -, ε}}</code>。</li>
  <li><strong>FOLLOW</strong>：<code>Follow(E) = Follow(E') = {{$, )}}</code>；<code>Follow(T) = {{+, -, ), $}}</code>。</li>
  <li><strong>LL(1) 预测分析表</strong>（每个单元格至多 1 条产生式 → <strong>确实是 LL(1) 文法！</strong>）：
    <ul>
      <li><code>M[E, id] = M[E, (] = E→TE'</code></li>
      <li><code>M[E', +] = E'→+TE'</code>；<code>M[E', -] = E'→-TE'</code>；<code>M[E', )] = M[E', $] = E'→ε</code></li>
      <li><code>M[T, id] = T→id</code>；<code>M[T, (] = T→(E)</code></li>
    </ul>
  </li>
  <li><strong>补充测试串 <code>id - (id + id)$</code> 验证轨迹</strong>：""" + trace_59_html + r"""</li>
</ul>
""", "点击展开 Slide 38/48/59 练习的 FIRST/FOLLOW、分析表与运行轨迹") + r"""

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec06-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>把 <code>ε</code> 填进 FOLLOW 集合</strong>：FOLLOW 集合表示的是<strong>实际能出现在后面的输入终结符（或 <code>$</code>）</strong>，<code>ε</code> 绝不可能出现在任何 FOLLOW 集中！</li>
  <li><strong>压栈顺序搞反</strong>：使用规则 <code>E → TE'</code> 时把栈写成 <code>$TE'</code>。<strong>诊断</strong>：记住本讲约定“栈顶在右”，读 <code>TE'</code> 需要先匹配 <code>T</code>，所以 <code>T</code> 必须在栈顶，必须<strong>从右向左压入</strong>成 <code>$E'T</code>。</li>
  <li><strong>非直接 <code>ε</code> 产生式忘记套用 FOLLOW 填表（Rule 2）</strong>：如 <code>S → AB</code> 且 <code>A→ε, B→ε</code>。很多人只对字面写了 <code>→ ε</code> 的规则查 FOLLOW，忘了 <code>First(AB)</code> 里也有 <code>ε</code>，导致漏填 <code>M[S, $] = S→AB</code>。</li>
  <li><strong>计算 <code>First(X₁X₂...Xₙ)</code> 时不管 <code>X₁</code> 是否可空就把 <code>First(X₂)</code> 加进来</strong>：只有当 <code>ε ∈ First(X₁)</code> 时才能穿透到 <code>X₂</code>！</li>
</ol>

<!-- ==================== MODULE 5: 解题方法 ==================== -->
<h2 id="lec06-methods">5. 解题方法与标准作答步骤</h2>
<div class="concept-card">
  <h4>Assignment 2 Q2(1–4) 同型 LL(1) 大题满分五步法</h4>
  <ol>
    <li><strong>改造文法</strong>：先消左递归、再提左因子，并给所有新产生的产生式编号。</li>
    <li><strong>算 FIRST</strong>：先标所有终结符与直接 <code>ε</code> 规则，再按产生式右部左→右迭代传播直至一轮无变化。</li>
    <li><strong>算 FOLLOW</strong>：先给开始符号放 <code>$</code>，再逐条检查右部每个非终结符后的尾巴 <code>β</code>（加 <code>First(β)\{ε}</code>；若 <code>β</code> 为空或可空，再加左部 FOLLOW），迭代到不动点。</li>
    <li><strong>建表与检查冲突</strong>：逐条产生式算 <code>SELECT</code>（Rule 1 + Rule 2），填表；确认无单元格出现 2 条以上产生式。</li>
    <li><strong>画表追踪输入</strong>：标明“栈底在左、栈顶在右”及末尾 <code>$</code>，每步严格对齐 <code>栈 / 剩余输入 / 动作</code>，直到栈顶与输入同时只剩 <code>$</code> 写 <code>Accept</code>。</li>
  </ol>
</div>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec06-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（可空穿透计算）</strong>：在文法 <code>S → X Y z</code>，<code>X → a | ε</code>，<code>Y → b | ε</code> 中，求 <code>First(S)</code>、<code>First(X Y z)</code> 以及 <code>Follow(X)</code>、<code>Follow(Y)</code>。</p>
{answer_details}

<p><strong>练习 2（LL(1) 冲突判断）</strong>：构造文法 <code>S → A a | b</code>，<code>A → c | ε</code>。求 FIRST、FOLLOW 并判断该文法是否为 LL(1)？如果是，给出句子 <code>a$</code> 的分析轨迹。</p>
{answer_details_2}

<p><strong>练习 3（Assignment 2 Q2 同型检查点）</strong>：对于量化等式文法改造后的结果：<code>P → Q id R</code>，<code>Q → ∀ | ∃</code>，<code>R → E = E</code>，<code>E → TE'</code>，<code>E' → +TE' | ε</code>，<code>T → (E) | id</code>。请问 <code>Follow(E)</code> 与 <code>Follow(E')</code> 里为什么都会同时出现 <code>=</code>、<code>)</code> 和 <code>$</code>？</p>
{answer_details_3}

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec06-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>集合 / 步骤</th><th>核心规则速记</th></tr></thead>
  <tbody>
    <tr><td>FIRST(X₁...Xₙ)</td><td>从左到右并入 <code>First(Xᵢ)\{ε}</code>，遇不可空即停；全部可空才加 <code>ε</code>。</td></tr>
    <tr><td>FOLLOW(A)</td><td><code>$ ∈ Follow(S)</code>；对 <code>X → αAβ</code>：加 <code>First(β)\{ε}</code>；若 <code>β=ε</code> 或 <code>ε∈First(β)</code> 再加 <code>Follow(X)</code>。</td></tr>
    <tr><td>LL(1) 填表</td><td>对 <code>A → α</code>：对 <code>a ∈ First(α)\{ε}</code> 填 <code>M[A,a]</code>；若 <code>ε ∈ First(α)</code>，再对 <code>b ∈ Follow(A)</code> 填 <code>M[A,b]</code>。</td></tr>
    <tr><td>栈压入规则</td><td>查表得 <code>X → Y₁...Yₖ</code> 后弹出 <code>X</code>，<strong>逆序压入 <code>Yₖ...Y₁</code></strong>（最左符号在栈顶）。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec06-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec05_Top_Down_Parsing.html">Lec05</a></strong>：用 FIRST/FOLLOW 和分析表把预测分析落地为 O(n) 非递归执行引擎。</li>
  <li><strong>下启 <a href="Lec08_SLR_Parser_Construction.html">Lec08</a> &amp; <a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a></strong>：FOLLOW 集将在 Lec08 直接用于判定 SLR(1) 归约单元格，FIRST 集将在 Lec09 用于构造 LR(1) 项目向前看符号。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 60</td><td>Cover / Outline / End</td><td>前置说明中留痕。</td></tr>
    <tr><td>Slide 3–31</td><td>Nonrecursive Predictive Parsers / Parsing Table Trace</td><td>对应 3.1 节：驱动算法、Slide 6 题面 vs Slide 7–30 <code>(id+id)*id$</code> 24 步完整核实、出错串定位。</td></tr>
    <tr><td>Slide 32–39</td><td>First / Example / Exercise</td><td>对应 3.2 节：<code>Find_First</code> 5 条规则、符号串 FIRST、逐轮迭代明细表。</td></tr>
    <tr><td>Slide 40–48</td><td>Follow / Example / Exercise</td><td>对应 3.3 节：FOLLOW 必要性（勘误 terminal）、4 条规则、逐轮传播表与多可空符号强化例题。</td></tr>
    <tr><td>Slide 49–59</td><td>Construct Parsing Table / Overview / Exercise</td><td>对应 3.4 节：构表 Rule 1/2（勘误 <code>M[E',+]</code>）、<code>SELECT</code> 对应、悬空 else 冲突及 Slide 59 全解。</td></tr>
  </tbody>
</table></div>
"""

    ans1 = answer_details(r"""
<ul>
  <li><code>First(X) = {a, ε}</code>，<code>First(Y) = {b, ε}</code>，<code>First(z) = {z}</code>。</li>
  <li>对 <code>S → X Y z</code>：先取 <code>First(X)\{ε} = {a}</code>；因 <code>ε ∈ First(X)</code> 穿透到 <code>Y</code> 并入 <code>{b}</code>；因 <code>ε ∈ First(Y)</code> 继续穿透到 <code>z</code> 并入 <code>{z}</code>；因 <code>ε ∉ First(z)</code> 停下且不加 <code>ε</code>，所以 <code>First(S) = First(X Y z) = {a, b, z}</code>。</li>
  <li><code>Follow(Y) = First(z) = {z}</code>（<code>z</code> 不可空）。</li>
  <li><code>Follow(X)</code>：由 <code>S → X Y z</code> 取 <code>First(Yz)\{ε}</code>，因 <code>Y</code> 可空穿透到 <code>z</code>，故 <code>Follow(X) = {b, z}</code>！</li>
</ul>
""")
    ans2 = answer_details(r"""
<ul>
  <li><code>First(A) = {c, ε}</code>，<code>First(S) = {c, a, b}</code>（因 <code>A</code> 可空，<code>First(Aa)</code> 包含 <code>c</code> 和 <code>a</code>）。</li>
  <li><code>Follow(S) = {$}</code>，<code>Follow(A) = {a}</code>。</li>
  <li>查 <code>SELECT</code>：<code>SELECT(S→Aa) = {c, a}</code>，<code>SELECT(S→b) = {b}</code>（不相交）；<code>SELECT(A→c) = {c}</code>，<code>SELECT(A→ε) = Follow(A) = {a}</code>（不相交）→ <strong>是 LL(1) 文法！</strong></li>
  <li>追踪 <code>a$</code>：<code>$S / a$</code> → (<code>S→Aa</code>) <code>$Aa / a$</code> → (<code>A→ε</code>, 因 <code>M[A,a]=A→ε</code>) <code>$a / a$</code> → (匹配 <code>a</code>) <code>$ / $</code> → <strong>Accept</strong>。</li>
</ul>
""")
    ans3 = answer_details(f"""
<p>由产生式 <code>R → E = E</code> 可知：① 左边的 <code>E</code> 后面紧跟 <code>=</code>，所以 <code>= ∈ Follow(E)</code>；② 右边的 <code>E</code> 在 <code>R</code> 末尾，故继承 <code>Follow(R) = Follow(P) = {{$}}</code>；③ 又由 <code>T → (E)</code> 可知 <code>) ∈ Follow(E)</code>。再由 <code>E → TE'</code> 末尾继承，得 <code>Follow(E) = Follow(E') = {{=, ), $}}</code>（已由 <code>algo_verifier.py</code> 验算确认）。</p>
""")

    body = (
        body.replace("{answer_details}", ans1)
            .replace("{answer_details_2}", ans2)
            .replace("{answer_details_3}", ans3)
    )

    render_page(
        page_id="lec06",
        badge="Lec06",
        short_title="非递归预测分析：FIRST、FOLLOW 与 LL(1) 表",
        full_title="Lecture 06 FIRST、FOLLOW 与 LL(1) 分析表",
        source_desc="Lec06 Syntax Analysis - Nonrecursive Parser.pptx（共 60 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec06", "label": "Lec06 · Nonrecursive Parser", "count": 60}],
        prev_page=("Lec05_Top_Down_Parsing.html", "Lec05 自顶向下分析"),
        next_page=("Lec07_Bottom_Up_Parsing.html", "Lec07 自底向上分析与 LR 算法"),
        out_path=OUT_ROOT / "Lec06_Nonrecursive_Predictive_Parser.html",
    )


if __name__ == "__main__":
    build_lec04()
    build_lec05()
    build_lec06()
    print("Batch 2 (Lec04-Lec06) built successfully.")
