"""Generate Lec10, Lec11, Lec12 (+ Type Checking Ex 2), and Lec13 review HTML files."""

from __future__ import annotations

from pathlib import Path
import sys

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

OUT_ROOT = BUILD_DIR.parent


# ==============================================================================
# LEC 10: SYNTAX-DIRECTED TRANSLATION
# ==============================================================================
def build_lec10() -> None:
    svg_s_calc = svg_figure(
        r"""
<defs>
  <marker id="arr10" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
    <path d="M0,0 L7,2.5 L0,5 z" fill="#16a34a"/>
  </marker>
</defs>
<!-- Root L -->
<rect x="265" y="12" width="120" height="28" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
<text x="325" y="30" text-anchor="middle" font-size="12" font-weight="700">L (print 23)</text>
<!-- L children: E(23) and newline -->
<line x1="305" y1="40" x2="225" y2="72" stroke="#64748b" stroke-width="1.5"/>
<line x1="345" y1="40" x2="455" y2="72" stroke="#64748b" stroke-width="1.5"/>
<rect x="165" y="72" width="120" height="28" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="225" y="90" text-anchor="middle" font-size="12" font-weight="700">E₁ [val = 23]</text>
<rect x="420" y="72" width="76" height="26" rx="5" fill="#f1f5f9" stroke="#64748b"/>
<text x="458" y="89" text-anchor="middle" font-size="11.5">newline</text>

<!-- E1 -> E2 + T -->
<line x1="195" y1="100" x2="115" y2="136" stroke="#64748b" stroke-width="1.5"/>
<line x1="225" y1="100" x2="225" y2="136" stroke="#64748b" stroke-width="1.5"/>
<line x1="255" y1="100" x2="355" y2="136" stroke="#64748b" stroke-width="1.5"/>
<rect x="65" y="136" width="100" height="26" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
<text x="115" y="153" text-anchor="middle" font-size="12" font-weight="700">E₂ [val = 3]</text>
<text x="225" y="154" text-anchor="middle" font-size="15" font-weight="700" fill="#0f766e">+</text>
<rect x="305" y="136" width="105" height="26" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
<text x="357" y="153" text-anchor="middle" font-size="12" font-weight="700">T₁ [val = 20]</text>

<!-- Left branch E2 -> T -> F -> id(3) -->
<line x1="115" y1="162" x2="115" y2="188" stroke="#64748b" stroke-width="1.4"/>
<rect x="72" y="188" width="86" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="115" y="204" text-anchor="middle" font-size="11.5">T [val = 3]</text>
<line x1="115" y1="212" x2="115" y2="234" stroke="#64748b" stroke-width="1.4"/>
<rect x="72" y="234" width="86" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="115" y="250" text-anchor="middle" font-size="11.5">F [val = 3]</text>
<line x1="115" y1="258" x2="115" y2="278" stroke="#64748b" stroke-width="1.4"/>
<rect x="55" y="278" width="120" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="115" y="294" text-anchor="middle" font-size="11.5" font-weight="700">id (x=3)</text>

<!-- Right branch T1 -> T2 * F -->
<line x1="330" y1="162" x2="270" y2="188" stroke="#64748b" stroke-width="1.4"/>
<line x1="357" y1="162" x2="357" y2="188" stroke="#64748b" stroke-width="1.4"/>
<line x1="384" y1="162" x2="455" y2="188" stroke="#64748b" stroke-width="1.4"/>
<rect x="222" y="188" width="94" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="269" y="204" text-anchor="middle" font-size="11.5">T₂ [val = 4]</text>
<text x="357" y="205" text-anchor="middle" font-size="15" font-weight="700" fill="#0f766e">*</text>
<rect x="412" y="188" width="90" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="457" y="204" text-anchor="middle" font-size="11.5">F [val = 5]</text>

<line x1="269" y1="212" x2="269" y2="234" stroke="#64748b" stroke-width="1.4"/>
<rect x="225" y="234" width="88" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="269" y="250" text-anchor="middle" font-size="11.5">F [val = 4]</text>
<line x1="269" y1="258" x2="269" y2="278" stroke="#64748b" stroke-width="1.4"/>
<rect x="215" y="278" width="108" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="269" y="294" text-anchor="middle" font-size="11.5" font-weight="700">id (y=4)</text>

<line x1="457" y1="212" x2="457" y2="234" stroke="#64748b" stroke-width="1.4"/>
<rect x="405" y="234" width="104" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="457" y="250" text-anchor="middle" font-size="11.5" font-weight="700">id (z=5)</text>

<!-- Bottom-up evaluation arrow -->
<line x1="560" y1="285" x2="560" y2="45" stroke="#16a34a" stroke-width="2.4" marker-end="url(#arr10)"/>
<text x="572" y="150" font-size="12" font-weight="700" fill="#15803d">纯自底向上</text>
<text x="572" y="168" font-size="11.5" fill="#15803d">综合属性求值</text>
<text x="572" y="186" font-size="11" fill="#475569">（可随 LR 归约同步完成）</text>
""",
        "图 10-1：S-属性定义在 x + y * z newline（x=3,y=4,z=5）上的带注释语法树与自底向上求值流（Slide 13）",
        width=760,
        height=316,
    )

    svg_inh = svg_figure(
        r"""
<defs>
  <marker id="arr10b" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
    <path d="M0,0 L7,2.5 L0,5 z" fill="#7c3aed"/>
  </marker>
  <marker id="arr10g" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
    <path d="M0,0 L7,2.5 L0,5 z" fill="#16a34a"/>
  </marker>
</defs>
<rect x="245" y="15" width="70" height="26" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="280" y="32" text-anchor="middle" font-size="13" font-weight="700">D</text>

<line x1="260" y1="41" x2="120" y2="85" stroke="#64748b" stroke-width="1.5"/>
<line x1="300" y1="41" x2="365" y2="85" stroke="#64748b" stroke-width="1.5"/>

<rect x="45" y="85" width="150" height="28" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
<text x="120" y="103" text-anchor="middle" font-size="11.5" font-weight="700">T [syntype = integer]</text>
<line x1="120" y1="113" x2="120" y2="155" stroke="#64748b" stroke-width="1.4"/>
<rect x="85" y="155" width="70" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="120" y="171" text-anchor="middle" font-size="12" font-weight="700">int</text>
<line x1="95" y1="153" x2="95" y2="117" stroke="#16a34a" stroke-width="1.6" marker-end="url(#arr10g)"/>

<!-- Horizontal flow T.syntype -> L1.intype -->
<line x1="198" y1="99" x2="282" y2="99" stroke="#7c3aed" stroke-width="2" marker-end="url(#arr10b)"/>
<text x="240" y="92" text-anchor="middle" font-size="10.5" font-weight="700" fill="#7c3aed">继承传递</text>

<rect x="286" y="85" width="160" height="28" rx="6" fill="#f3e8ff" stroke="#7c3aed" stroke-width="2"/>
<text x="366" y="103" text-anchor="middle" font-size="11.5" font-weight="700">L₁ [intype = integer]</text>

<!-- L1 -> L2 , id(z) -->
<line x1="335" y1="113" x2="255" y2="155" stroke="#64748b" stroke-width="1.5"/>
<line x1="366" y1="113" x2="366" y2="155" stroke="#64748b" stroke-width="1.5"/>
<line x1="398" y1="113" x2="465" y2="155" stroke="#64748b" stroke-width="1.5"/>
<rect x="180" y="155" width="150" height="26" rx="5" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.6"/>
<text x="255" y="172" text-anchor="middle" font-size="11" font-weight="700">L₂ [intype = integer]</text>
<text x="366" y="172" text-anchor="middle" font-size="14" font-weight="700">,</text>
<rect x="430" y="155" width="70" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="465" y="171" text-anchor="middle" font-size="11.5" font-weight="700">id (z)</text>

<!-- L2 -> L3 , id(y) -->
<line x1="230" y1="181" x2="175" y2="218" stroke="#64748b" stroke-width="1.4"/>
<line x1="255" y1="181" x2="255" y2="218" stroke="#64748b" stroke-width="1.4"/>
<line x1="280" y1="181" x2="340" y2="218" stroke="#64748b" stroke-width="1.4"/>
<rect x="102" y="218" width="144" height="26" rx="5" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.6"/>
<text x="174" y="235" text-anchor="middle" font-size="11" font-weight="700">L₃ [intype = integer]</text>
<text x="255" y="235" text-anchor="middle" font-size="14" font-weight="700">,</text>
<rect x="305" y="218" width="70" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="340" y="234" text-anchor="middle" font-size="11.5" font-weight="700">id (y)</text>

<!-- L3 -> id(x) -->
<line x1="174" y1="244" x2="174" y2="270" stroke="#64748b" stroke-width="1.4"/>
<rect x="139" y="270" width="70" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="174" y="286" text-anchor="middle" font-size="11.5" font-weight="700">id (x)</text>

<!-- Symbol table box on right -->
<rect x="530" y="65" width="210" height="150" rx="8" fill="#f8fafc" stroke="#475569" stroke-width="1.8"/>
<text x="635" y="88" text-anchor="middle" font-size="12" font-weight="700">Symbol Table（符号表）</text>
<line x1="530" y1="98" x2="740" y2="98" stroke="#cbd5e1"/>
<text x="580" y="118" text-anchor="middle" font-size="11.5" font-weight="700">Name</text>
<text x="680" y="118" text-anchor="middle" font-size="11.5" font-weight="700">Type</text>
<text x="580" y="142" text-anchor="middle" font-size="12">x</text>
<text x="680" y="142" text-anchor="middle" font-size="12" fill="#15803d">integer</text>
<text x="580" y="168" text-anchor="middle" font-size="12">y</text>
<text x="680" y="168" text-anchor="middle" font-size="12" fill="#15803d">integer</text>
<text x="580" y="194" text-anchor="middle" font-size="12">z</text>
<text x="680" y="194" text-anchor="middle" font-size="12" fill="#15803d">integer</text>
<text x="635" y="242" text-anchor="middle" font-size="11" fill="#7c3aed">addtype(id.entry, L.intype)</text>
<text x="635" y="259" text-anchor="middle" font-size="11" fill="#475569">按顺序写入每个 id 的类型</text>
""",
        "图 10-2：继承属性 intype 从左兄弟 T 横向传给 L₁、再自顶向下逐级写入 x, y, z 符号表（Slide 17）",
        width=760,
        height=305,
    )

    svg_ast = svg_figure(
        r"""
<rect x="335" y="18" width="90" height="32" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
<text x="380" y="39" text-anchor="middle" font-size="14" font-weight="700">+</text>
<text x="475" y="38" font-size="11" fill="#15803d">← E₁.nptr = mknode(+, E₂.nptr, T.nptr)</text>

<line x1="360" y1="50" x2="230" y2="95" stroke="#475569" stroke-width="1.8"/>
<line x1="400" y1="50" x2="500" y2="95" stroke="#475569" stroke-width="1.8"/>

<rect x="185" y="95" width="90" height="32" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="230" y="116" text-anchor="middle" font-size="14" font-weight="700">−</text>
<text x="85" y="115" font-size="11" fill="#1d4ed8">mknode(−, ...)</text>

<rect x="455" y="95" width="95" height="32" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.8"/>
<text x="502" y="116" text-anchor="middle" font-size="12" font-weight="700">id → [c]</text>

<line x1="210" y1="127" x2="140" y2="175" stroke="#475569" stroke-width="1.8"/>
<line x1="250" y1="127" x2="320" y2="175" stroke="#475569" stroke-width="1.8"/>

<rect x="92" y="175" width="95" height="32" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.8"/>
<text x="140" y="196" text-anchor="middle" font-size="12" font-weight="700">id → [a]</text>

<rect x="275" y="175" width="95" height="32" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.8"/>
<text x="322" y="196" text-anchor="middle" font-size="12" font-weight="700">num [4]</text>
""",
        "图 10-3：S-属性规则 mknode / mkleaf 为 a - 4 + c 构造出的紧凑抽象语法树（AST，Slide 21–22）",
        width=760,
        height=225,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h2 id="lec10-obj">1. 学习目标与本讲路线图 """ + ppt_btn("Lec10", 2) + r"""</h2>
<ul>
  <li>区分 <strong>语法制导定义（Syntax-Directed Definition, SDD）</strong> 与 <strong>语法制导翻译方案（Translation Scheme）</strong>，理解属性文法（Attribute Grammar）如何把语义计算挂载到 CFG 产生式上。</li>
  <li>明确区分 <strong>综合属性（Synthesized Attribute）</strong>、<strong>继承属性（Inherited Attribute）</strong> 与 <strong>固有属性（Intrinsic Attribute）</strong> 的信息流方向与计算依赖。</li>
  <li>掌握 <strong>S-属性定义（S-attributed Definition）</strong> 与解析同步求值的能力（桌面计算器 + <code>mknode / mkleaf</code> AST 构造）。</li>
  <li>掌握 <strong>L-属性定义（L-attributed Definition）</strong> 的正式判定条件、单遍 <code>DFS(A)</code> 求值算法，以及严格包含关系 [[M: S \subseteq L]]。</li>
</ul>
""" + km_flow([
            ("1. SDD 与语义规则", "把属性挂载到 CFG 节点上"),
            ("2. 三类属性划分", "综合(向上) / 继承(向下或横向) / 固有(词法)"),
            ("3. S-属性实践", "表达式求值 & mknode/mkleaf 造 AST"),
            ("4. 继承属性实践", "int x,y,z 类型声明注入符号表"),
            ("5. L-属性与 DFS(A)", "一次深度优先遍历即可求全属性"),
        ]) + r"""

<!-- ==================== MODULE 2: 前置知识与衔接 ==================== -->
<h2 id="lec10-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li><strong>上承 <a href="Lec04_Context_Free_Grammar.html">Lec04</a>–<a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a></strong>：前端词法与语法分析交给我们一棵具体的语法分析树（Parse Tree）和符号表（Symbol Table）入口；从本讲起，编译器进入 <strong>语义分析（Semantic Analysis）</strong> 阶段。</li>
  <li><strong>下启 <a href="Lec11_Type_System_Part1.html">Lec11</a>–<a href="Lec13_Intermediate_Code_Generation.html">Lec13</a></strong>：Lec11–12 的所有类型检查规则和 Lec13 的三地址码生成规则，在形式上全部都是 SDD 或 Translation Scheme！</li>
</ul>

<!-- ==================== MODULE 3: 主体精讲 ==================== -->
<h2 id="lec10-body">3. 核心原理与属性求值精讲</h2>

<h3 id="lec10-sdd">3.1 语法制导翻译、SDD 与三类属性（Slide 3–9） """ + ppt_btn("Lec10", 5) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：语法树只检查了“括号配不配对、符不符合文法规则”；类型检查和中间代码生成则必须给语法树上每个节点附着含义值（例如类型 <code>.type</code>、数值 <code>.val</code>、节点指针 <code>.nptr</code>、三地址代码 <code>.code</code>），称为 <strong>语法制导翻译（Syntax-Directed Translation, SDT）</strong>。</p>
  <p><strong>2. SDD vs 属性文法（Attribute Grammar）vs 翻译方案（Slide 4–5, 9）</strong>：</p>
  <ul>
    <li><strong>SDD（Syntax-Directed Definition）</strong>：给每条 CFG 产生式配一组<strong>语义规则（Semantic Rules）</strong>声明节点属性之间的等式关系，<strong>不硬性规定动作必须在解析树的哪一刻执行</strong>。</li>
    <li><strong>属性文法（Attribute Grammar, Slide 9）</strong>：如果一条 SDD 的全部语义规则都是<strong>无副作用的纯函数（pure functions）</strong>（不修改全局变量或打印输出），就叫属性文法；像 <code>print(E.val)</code>、<code>addtype(...)</code> 有副作用时，可通过引入“虚拟属性（dummy attribute）”形式上归入 SDD，或改写为 <strong>Translation Scheme</strong>（在产生式右部直接用花括号嵌入执行顺序的动作代码，见 Lec13 Slide 28）。</li>
  </ul>
  <p><strong>3. 三类属性按“信息从哪来”严格区分（Slide 6–8）</strong>：</p>
  <div class="table-wrap"><table>
    <thead><tr><th>属性类别</th><th>信息流来源</th><th>常见实例</th><th>对应求值方向</th></tr></thead>
    <tbody>
      <tr><td><strong>综合属性（Synthesized）</strong></td><td>仅由<strong>该节点自身的子节点（或自身其他属性）</strong>计算得出</td><td><code>E.val</code>, <code>T.syntype</code>, <code>E.nptr</code>, <code>E.code</code></td><td><strong>自底向上（Bottom-Up）</strong></td></tr>
      <tr><td><strong>继承属性（Inherited）</strong></td><td>由<strong>该节点的父节点和（或）兄弟节点</strong>计算并向下/横向传入</td><td><code>L.intype</code>（从左兄弟 <code>T</code> 来、再沿 <code>L</code> 向下传）</td><td><strong>自顶向下 / 左向横向</strong></td></tr>
      <tr><td><strong>固有属性（Intrinsic）</strong></td><td><strong>词法分析器在叶子节点直接自带</strong>，在分析树里无语义规则定义</td><td><code>id.val</code>, <code>id.entry</code>, <code>num.val</code></td><td>在叶子处直接给出</td></tr>
    </tbody>
  </table></div>
</div>

<h3 id="lec10-sattr">3.2 S-属性定义实战：桌面计算器（Slide 10–13） """ + ppt_btn("Lec10", 11) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 定义（Slide 10）</strong>：如果一个 SDD 中<strong>所有非叶节点的属性都是综合属性</strong>（只有叶子有固有属性，没有任何继承属性），就叫 <strong>S-属性定义（S-Attributed Definition）</strong>。</p>
  <p><strong>2. 重大工程优势（Slide 10 &amp; 23）</strong>：因为全部信息都<strong>纯粹自底向上流动</strong>，所以完全不需要真的把整棵 Parse Tree 建在内存里再遍历！在使用 <strong>LR 自底向上分析器（如 Lec07–08）</strong> 时，只需在符号栈上为每个符号多存一格属性字段：<strong>每当发生 <code>Shift</code> 读入叶子，放入固有属性；每当发生 <code>Reduce A → β</code>，栈顶正好躺着 [[M: \beta]] 全部子节点的属性，立即算出 [[M: A]] 的综合属性并随归约压栈！</strong></p>
</div>
""" + svg_s_calc + r"""
<p><strong>3. Slide 11–12 细节点明</strong>：在规则 <code>E₁ → E₂ + T</code> / <code>E₁.val := E₂.val + T.val</code> 中，下标 <code>1, 2</code> 只用于区分左部和右部的同一个非终结符；左侧 <code>+</code> 是词法终结符 token，右侧 <code>+</code> 则是编译器内部执行的真实整数加法！</p>

<h3 id="lec10-inh">3.3 继承属性实战：变量声明 int x, y, z（Slide 14–17） """ + ppt_btn("Lec10", 15) + r"""</h3>
<p><strong>要解决的拓扑冲突</strong>：在声明语句 <code>int x, y, z</code> 中，语法结构是 <code>D → T L</code>（<code>T → int | float</code>），而 <code>L → L, id | id</code> 生成了由下往上的 <code>x, y, z</code>。决定类型的节点 <code>T</code> 却孤零零地挂在左侧作为 <code>L</code> 的兄弟！要让最底层的叶子 <code>id</code> 知道自己是什么类型，只能让类型信息<strong>先从 <code>T</code> 横向传给 <code>L₁</code>（继承属性 <code>L.intype := T.syntype</code>），再沿着 <code>L₁ → L₂, id</code> 逐级向下传递（<code>L₂.intype := L₁.intype</code>），最后通过 <code>addtype(id.entry, L.intype)</code> 填入符号表</strong>。</p>
""" + svg_inh + r"""

<h3 id="lec10-ast">3.4 构造紧凑抽象语法树（AST）与原片勘误（Slide 18–22） """ + ppt_btn("Lec10", 19) + r"""</h3>
<ul>
  <li><strong>为什么要用 AST 替代 Parse Tree（Slide 18）</strong>：Parse Tree 含有大量用于消除二义性的中间层级（如 <code>E → T → F</code>）和括号终结符，体积臃肿且强绑定特定文法；AST 直接把运算符作为内部节点、把操作数作为叶子，不依赖文法改写，体积小得多！</li>
  <li><strong>两大构造函数（Slide 20）</strong>：
    <ul>
      <li><code>mkleaf(id, id.entry)</code> / <code>mkleaf(num, num.val)</code>：分配叶子节点存放词法固有值或符号表指针；</li>
      <li><code>mknode(op, left, right)</code>：分配运算符内部节点，把左右子树指针 [[M: \text{.nptr}]]（Node PoinTeR）连过去。</li>
    </ul>
  </li>
</ul>
""" + svg_ast + alert_box("warning", "原课件两处明显笔误核对（Lec10 Slide 21 &amp; Slide 28）", r"""
<ul>
  <li><strong>Slide 21</strong>：在 <code>a - 4 + c</code> 的动作列表里，第 3 行把 <code>T.nptr := mkleaf(num, num.val)</code> 错写成了上一节的 <code>T.intype</code>；第 4 和第 6 行把 <code>E₁.nptr</code> 拼写成了 <code>E₁.nprt</code>。</li>
  <li><strong>Slide 28</strong>：结束页幻灯片文字误写为 <code>End of lecture 9</code>（实际本讲为 Lecture 10）。</li>
</ul>
""") + r"""

<h3 id="lec10-lattr">3.5 属性求值次序、DFS(A) 与 L-属性定义（Slide 23–27） """ + ppt_btn("Lec10", 25) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 一般继承属性的困境（Slide 24）</strong>：当既有自顶向下、又有从右向左依赖时，很难一边做 LR 语法分析一边求值，若依赖关系成环甚至无解。</p>
  <p><strong>2. L-属性定义（L-Attributed Definition）的正式条件（Slide 25–26）【补充形式化判定】</strong>：<br/>
  对任意产生式 [[M: A \to X_1 X_2 \dots X_n]]，其中某右部符号 [[M: X_j]] 的<strong>每个继承属性</strong>只允许依赖于：<br/>
  (a) 父节点 [[M: A]] 的继承属性；或<br/>
  (b) 严格站在 [[M: X_j]] <strong>左边</strong>的兄弟节点 [[M: X_1, X_2, \dots, X_{j-1}]] 的任意属性（综合或继承）！<br/>
  <em>直觉等价条件（Slide 26）</em>：如果全部属性都能够在对 Parse Tree 做<strong>“从左到右的单遍深度优先遍历（<code>DFS(A)</code>）”</strong>时一次性算完，它就是 L-属性的（<code>L</code> 即 Left-to-right）！</p>
</div>
""" + code_block("Pseudocode (Slide 25)", r"""procedure DFS(Node A):
    Evaluate inherited attributes of A   // 刚进入节点 A（自顶向下阶段）：计算它的继承属性
    for each child X_i of A from LEFT to RIGHT:
        // 由于只能依赖 A 的继承属性和更左兄弟 X_1..X_{i-1}，此时都已算完！
        DFS(X_i)
    Evaluate synthesized attributes of A // 全部子树返回后（自底向上阶段）：计算综合属性""") + r"""
<p><strong>3. 重要包含结论（Slide 27）</strong>：<strong>所有 S-属性定义都是 L-属性定义（[[M: S \subseteq L]]）</strong>——因为 S-属性根本没有任何继承属性，只要在上面 <code>DFS(A)</code> 中跳过第 1 行的顶向下求值步骤，单遍后序返回时就全算完了！</p>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec10-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>把 <code>E₁ → E₂ + T</code> 里的下标当成不同语法符号</strong>：非终结符仍是同一个 <code>E</code>，下标仅仅是为了避免“自己等于自己”的命名歧义。</li>
  <li><strong>误以为 L-属性要求综合属性也只能依赖左边</strong>：限制仅仅针对<strong>继承属性</strong>不能看右边！父节点 <code>A</code> 的<strong>综合属性</strong>完全可以依赖右部所有子节点 <code>X₁..Xₙ</code>（包括最右边的儿子），因为它是等所有孩子都 <code>DFS</code> 返回后才算的。</li>
  <li><strong>混淆 S-属性与 L-属性的包含方向</strong>：任何 S-属性天然是 L-属性（[[M: S \subseteq L]]），反之不成立（如 <code>int x,y,z</code> 使用了 <code>L.intype</code>，是 L-属性但不是 S-属性）。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法与标准作答步骤 ==================== -->
<h2 id="lec10-method">5. 解题方法与标准作答步骤</h2>
<ol>
  <li><strong>判定属性类型</strong>：检查赋值箭头左边属于产生式左部 <code>A</code>（综合属性），还是属于产生式右部某个子节点 <code>Xᵢ</code>（继承属性）。</li>
  <li><strong>判定是否 S-属性 / L-属性</strong>：全为综合（含固有/副作用过程）⇒ 是 S-属性（也是 L-属性）；存在继承属性时，逐条检查继承属性右端有没有引用“更靠右兄弟 <code>X_k (k &gt; j)</code>”或“父节点自身的综合属性”，没有即属于 L-属性！</li>
  <li><strong>画 Annotated Parse Tree</strong>：先画出完整 Parse Tree，把已知叶子固有值标出来，随后用不同颜色箭头按依赖顺序写出每个节点旁的 <code>[attr = val]</code> 直到根部。</li>
</ol>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec10-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（S/L 属性判定）</strong>：设有产生式 <code>A → B C</code> 配备规则 <code>B.i := C.s</code> 与 <code>A.s := B.s + C.s</code>。请问它是不是 S-属性定义？是不是 L-属性定义？为什么？</p>
""" + answer_details(r"""
<ul>
  <li><strong>不是 S-属性</strong>：因为出现继承属性 <code>B.i</code>（给右部子节点赋值）。</li>
  <li><strong>也不是 L-属性</strong>：因为排在左边的子节点 <code>B</code> 的继承属性 <code>B.i</code> 竟然依赖排在它<strong>右边</strong>的兄弟 <code>C</code> 的综合属性 <code>C.s</code>！单遍从左到右 <code>DFS(A)</code> 进入 <code>B</code> 时 <code>C</code> 尚未访问，无法得出 <code>C.s</code>（违反从左到右规则）。</li>
</ul>
""") + r"""

<p><strong>练习 2（AST 构造追踪）</strong>：利用 Slide 19 的 <code>mknode / mkleaf</code> 规则，列出输入 <code>(5 + 2) * 3</code>（对应表达式文法 <code>E→E+T|T</code>, <code>T→T*F|F</code>, <code>F→(E)|id|num</code>，假设 <code>T→(E)</code> 改为 <code>F→(E)</code>）或按 Slide 19 <code>T→(E)</code> 构造 <code>(a + 4) - c</code> 的动作序列。</p>
""" + answer_details(r"""
<ol>
  <li><code>id(a)</code> → <code>p₁ = mkleaf(id, entry(a))</code>，<code>E.nptr = p₁</code>；</li>
  <li><code>num(4)</code> → <code>p₂ = mkleaf(num, 4)</code>，<code>T.nptr = p₂</code>；</li>
  <li>归约 <code>E → E + T</code> → <code>p₃ = mknode(+, p₁, p₂)</code>；</li>
  <li>归约 <code>T → ( E )</code> → 直接传递指针 <code>T.nptr := p₃</code>（括号本身不进 AST！）；<code>E→T</code> 传递 <code>E.nptr := p₃</code>；</li>
  <li><code>id(c)</code> → <code>p₄ = mkleaf(id, entry(c))</code>；</li>
  <li>归约 <code>E → E - T</code> → <strong><code>p₅ = mknode(-, p₃, p₄)</code></strong>，最终 AST 根节点为 <code>-</code>（左子树为 <code>a+4</code>，右叶子为 <code>c</code>）。</li>
</ol>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec10-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>概念</th><th>核心要点</th></tr></thead>
  <tbody>
    <tr><td>综合属性 (Synthesized)</td><td>从孩子算给父亲（自底向上），LR 栈归约时即可同步完成。</td></tr>
    <tr><td>继承属性 (Inherited)</td><td>从父亲或左兄弟传入（自顶向下/横向），如 <code>L.intype</code>。</td></tr>
    <tr><td>S-属性定义</td><td>全为综合属性，最简单（如计算器 <code>.val</code> 与 AST <code>.nptr</code>）。</td></tr>
    <tr><td>L-属性定义</td><td>继承属性只依赖父继承或严格左兄弟属性；一次 <code>DFS(A)</code> 即可求完；[[M: S \subseteq L]]。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec10-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec07_Bottom_Up_Parsing.html">Lec07</a>–<a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a></strong>：利用语法分析产生的树/LR 归约栈执行属性求值。</li>
  <li><strong>下启 <a href="Lec11_Type_System_Part1.html">Lec11</a>–<a href="Lec13_Intermediate_Code_Generation.html">Lec13</a></strong>：接下来两讲把这里的 <code>addtype / .type</code> 形式化为完整静态类型系统；Lec13 将用 <code>E.code / E.name</code> 生成三地址代码与内存偏移。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 28</td><td>Cover / Outline / End (勘误 Lecture 9)</td><td>目标覆盖 + Slide 28 勘误标注。</td></tr>
    <tr><td>Slide 3–9</td><td>SDT / Semantic rules / SDD / Attribute grammar</td><td>对应 3.1 节：SDD 与纯函数属性文法区分、三类属性表。</td></tr>
    <tr><td>Slide 10–13</td><td>S-attributed definitions &amp; Example</td><td>对应 3.2 节：计算器文法、<code>x+y*z</code> 图 10-1 及 LR 栈实现原理。</td></tr>
    <tr><td>Slide 14–17</td><td>Inherited Attributes Example</td><td>对应 3.3 节：<code>int x,y,z</code> 图 10-2 及 <code>addtype</code> 写入符号表流程。</td></tr>
    <tr><td>Slide 18–22</td><td>Syntax Trees</td><td>对应 3.4 节：<code>mknode/mkleaf</code>、<code>a-4+c</code> 图 10-3 及 Slide 21 两处勘误。</td></tr>
    <tr><td>Slide 23–27</td><td>Evaluation of Attributes / DFS / L-attributed</td><td>对应 3.5 节：<code>DFS(A)</code> 伪代码、L-属性左向约束与 <code>S ⊆ L</code>。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="lec10",
        badge="Lec10",
        short_title="语义分析：语法制导翻译（SDD & AST）",
        full_title="Lecture 10 语法制导翻译与属性文法",
        source_desc="Lec10 Semantic Analysis - Syntax-Directed Translation.pptx（共 28 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec10", "label": "Lec10 · Syntax-Directed Translation", "count": 28}],
        prev_page=("Lec09_Other_Bottom_Up_Parsing.html", "Lec09 LR(0)、LR(1) 与 LALR(1)"),
        next_page=("Lec11_Type_System_Part1.html", "Lec11 类型系统 Part 1"),
        out_path=OUT_ROOT / "Lec10_Syntax_Directed_Translation.html",
    )


# ==============================================================================
# LEC 11: TYPE SYSTEM PART 1
# ==============================================================================
def build_lec11() -> None:
    svg_ptr_arr = svg_figure(
        r"""
<rect x="295" y="12" width="170" height="28" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
<text x="380" y="30" text-anchor="middle" font-size="12.5" font-weight="700">P (有效程序 / 无 type_error)</text>

<line x1="340" y1="40" x2="180" y2="75" stroke="#64748b" stroke-width="1.5"/>
<line x1="380" y1="40" x2="380" y2="75" stroke="#64748b" stroke-width="1.5"/>
<line x1="420" y1="40" x2="555" y2="75" stroke="#64748b" stroke-width="1.5"/>

<!-- Left: D -> T id(x) -->
<rect x="85" y="75" width="190" height="28" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
<text x="180" y="93" text-anchor="middle" font-size="11.5" font-weight="700">D [addtype(x, arr(0..99, ptr(char)))]</text>
<text x="380" y="94" text-anchor="middle" font-size="15" font-weight="700">;</text>

<line x1="145" y1="103" x2="115" y2="138" stroke="#64748b" stroke-width="1.4"/>
<line x1="215" y1="103" x2="255" y2="138" stroke="#64748b" stroke-width="1.4"/>
<rect x="10" y="138" width="210" height="26" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="115" y="155" text-anchor="middle" font-size="11" font-weight="700">T₁ [array(0..99, ptr(character))]</text>
<rect x="230" y="138" width="52" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="256" y="154" text-anchor="middle" font-size="11" font-weight="700">id (x)</text>

<line x1="90" y1="164" x2="72" y2="195" stroke="#64748b" stroke-width="1.4"/>
<line x1="145" y1="164" x2="178" y2="195" stroke="#64748b" stroke-width="1.4"/>
<rect x="12" y="195" width="125" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="74" y="211" text-anchor="middle" font-size="11">T₂ [ptr(character)]</text>
<rect x="148" y="195" width="60" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="178" y="211" text-anchor="middle" font-size="11">[100]</text>

<line x1="72" y1="219" x2="72" y2="246" stroke="#64748b" stroke-width="1.4"/>
<rect x="18" y="246" width="108" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="72" y="262" text-anchor="middle" font-size="11">T₃ [character] *</text>
<line x1="50" y1="270" x2="50" y2="294" stroke="#64748b" stroke-width="1.4"/>
<rect x="20" y="294" width="60" height="22" rx="4" fill="#fef3c7" stroke="#d97706"/>
<text x="50" y="309" text-anchor="middle" font-size="11" font-weight="700">char</text>

<!-- Right: E1 -> * E2 -> * (E3[E4]) -->
<rect x="465" y="75" width="180" height="28" rx="5" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
<text x="555" y="93" text-anchor="middle" font-size="11.5" font-weight="700">E₁: *x[3] [type = character]</text>
<line x1="510" y1="103" x2="475" y2="138" stroke="#64748b" stroke-width="1.4"/>
<line x1="575" y1="103" x2="590" y2="138" stroke="#64748b" stroke-width="1.4"/>
<text x="475" y="156" text-anchor="middle" font-size="15" font-weight="700" fill="#0f766e">*</text>
<rect x="498" y="138" width="185" height="26" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.6"/>
<text x="590" y="155" text-anchor="middle" font-size="11" font-weight="700">E₂: x[3] [type = ptr(character)]</text>

<line x1="550" y1="164" x2="505" y2="198" stroke="#64748b" stroke-width="1.4"/>
<line x1="620" y1="164" x2="645" y2="198" stroke="#64748b" stroke-width="1.4"/>
<rect x="415" y="198" width="170" height="26" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="500" y="215" text-anchor="middle" font-size="10.8">E₃: x [lookup=arr(0..99,ptr(char))]</text>
<rect x="605" y="198" width="85" height="26" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="647" y="215" text-anchor="middle" font-size="11">E₄: 3 [int]</text>

<text x="555" y="260" text-anchor="middle" font-size="11" fill="#15803d">1) 先查 E₃[E₄]: array(0..99, ptr(char)) + int ⇒ ptr(char)</text>
<text x="555" y="278" text-anchor="middle" font-size="11" fill="#15803d">2) 再查 *E₂: ptr(character) ⇒ character ✓</text>
<text x="555" y="298" text-anchor="middle" font-size="10.8" fill="#cf222e">对比：若写 (*x)[3]，先 *x 会因 x 不是 pointer 而直接报 type_error！</text>
""",
        "图 11-1：Slide 28 示例 char *[100] x; *x[3] 的完整类型推导树（注意后缀 [ ] 与前缀 * 在左递归 T 中的构造次序）",
        width=760,
        height=325,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h2 id="lec11-obj">1. 学习目标与本讲路线图 """ + ppt_btn("Lec11", 2) + r"""</h2>
<ul>
  <li>理解为什么需要<strong>静态类型检查（Static Type Checking）</strong>，以及它与底层内存二进制表示（动态无标签位串 vs 动态类型标签）及运行时错误的本质分界。</li>
  <li>熟记编译器中 <strong>8 种类型表达式（Type Expressions）</strong> 的正规写法（基本类型、数组、笛卡尔积、记录、指针、函数等）。</li>
  <li>掌握程序、声明与基础表达式（<code>char</code>/<code>int</code>/<code>mod</code>/指针 <code>*</code>/数组下标 <code>[]</code>）的<strong>全部形式化类型推导规则（Typing Rules）</strong>。</li>
  <li>能够手动对复杂嵌套声明与表达式（如 Slide 28 <code>char *[100] x; *x[3]</code>）画树推导类型并排查 <code>type_error</code>。</li>
</ul>
""" + km_flow([
            ("1. 为什么做类型检查", "语法合法 ≠ 语义合法（内存位无标签）"),
            ("2. 八类类型表达式", "基础/名/array/积/record/pointer/s→t"),
            ("3. 声明与符号表规则", "D→T id 插入 addtype(id, T.type)"),
            ("4. 表达式核验规则", "lookup + mod/pointer/array 匹配或 error"),
            ("5. 复杂例子 char*[100] x", "外层 array 内包 pointer，区分 *x[3]"),
        ]) + r"""

<!-- ==================== MODULE 2: 前置知识与衔接 ==================== -->
<h2 id="lec11-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li><strong>上承 <a href="Lec10_Syntax_Directed_Translation.html">Lec10</a></strong>：继续使用 Lec10 的 SDD 属性计算模型与 <code>addtype(id.entry, T.type)</code> / <code>lookup(id.entry)</code> 符号表接口。</li>
  <li><strong>下启 <a href="Lec12_Type_System_Part2.html">Lec12</a></strong>：本讲搭建基础类型与指针/数组表达式骨架；Lec12 在此基础上扩展出<strong>布尔逻辑、控制流语句（<code>void</code>）、函数作用域及 33 步全例</strong>。</li>
</ul>

<!-- ==================== MODULE 3: 主体精讲 ==================== -->
<h2 id="lec11-body">3. 类型表达式与基础类型规则精讲</h2>

<h3 id="lec11-why">3.1 静态类型检查的本质与能力边界（Slide 3–8, 25–26） """ + ppt_btn("Lec11", 4) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 为什么机器层需要类型（Slide 4–6）？</strong><br/>
  在硬件和汇编眼中，内存里的字全都是冰冷的 <code>010101...</code> 二进制位串，它自己并不知道自己是一个 32 位整数、IEEE 754 浮点数、ASCII 字符还是内存指针。如果语言放任开发者拿“整型指令去算浮点数位串”，结果只能是灾难。</p>
  <ul>
    <li><strong>动态类型检查（Dynamic Type Checking，如 Python / JS / Lisp）</strong>：在运行时给每个值额外附带“类型标签（Type Tag）”，执行前查标签——灵活但带来内存开销与运行期减速。</li>
    <li><strong>静态类型检查（Static Type Checking，如 C / Java）</strong>：在<strong>编译期</strong>由类型系统根据语法规则自动推导一切变量与表达式的类型（Zero Runtime Overhead，不占运行期内存与时间），在运行前就拦截非法运算！</li>
  </ul>
  <p><strong>2. 【必须认清的能力边界】静态类型系统查不出什么（Slide 25–26）？</strong><br/>
  静态类型系统只检查<strong>“类型形状是否匹配”</strong>，<strong>不验证运行时“具体数值”</strong>！因此它无法在一般情形下静态拦截：① <strong>空指针解引用</strong>（<code>int *p = NULL; *p</code>——类型系统见 <code>p: pointer(integer)</code> 就判定 <code>*p: integer</code> 合法，崩溃在运行时）；② <strong>数组动态越界访问</strong>（<code>a[1000]</code> 只要下标 <code>1000</code> 类型为 <code>integer</code> 就放行）；③ <strong>除以零</strong>。</p>
</div>

<h3 id="lec11-expr">3.2 八种正规类型表达式（Type Expressions）（Slide 9–13） """ + ppt_btn("Lec11", 9) + r"""</h3>
<div class="table-wrap"><table>
  <thead><tr><th>分类（Slide 10–13）</th><th>正规写法与构造语法</th><th>语义含义与典型示例</th></tr></thead>
  <tbody>
    <tr><td><strong>1. 基础类型（Basic Types）</strong></td><td><code>integer</code>, <code>character</code>, <code>boolean</code>, <code>void</code>, <code>type_error</code></td><td>不可再分原子类型。其中 <strong><code>void</code></strong> 表示语句正确执行但无返回值；<strong><code>type_error</code></strong> 表示发现并向上传递类型冲突。</td></tr>
    <tr><td><strong>2. 类型名（Type Names）</strong></td><td>例如用户定义的命名类型（等价于把结构打包取别名）</td><td>在类型比较中作为命名实体参与匹配。</td></tr>
    <tr><td><strong>3. 指针（Pointer）</strong></td><td>[[M: \text{pointer}(T)]]</td><td>指向类型为 [[M: T]] 对象的指针。例：<code>pointer(character)</code>。</td></tr>
    <tr><td><strong>4. 数组（Array）</strong></td><td>[[M: \text{array}(I, T)]]</td><td>将索引集 [[M: I]]（常见写法 <code>0..99</code>）映射到元素类型 [[M: T]] 的构造器。例：<code>array(0..99, integer)</code>。</td></tr>
    <tr><td><strong>5. 笛卡尔积（Product）</strong></td><td>[[M: T_1 \times T_2]]</td><td>由 [[M: T_1]] 与 [[M: T_2]] 组成的有序二元组（常用于多参数列表或记录成员拼接）。</td></tr>
    <tr><td><strong>6. 记录/结构体（Record）</strong></td><td>[[M: \text{record}((f_1 \times T_1) \times (f_2 \times T_2))]]</td><td>带字段名（Field Name）的积类型，字段名成为记录类型签名的一部分。</td></tr>
    <tr><td><strong>7. 函数类型（Function）</strong></td><td>[[M: s \to t]]</td><td>由定义域（输入类型）[[M: s]] 映射到陪域（返回类型）[[M: t]]。多参数用积：<code>(integer × integer) → boolean</code>。</td></tr>
    <tr><td><strong>8. 类型变量（Type Variable）</strong></td><td>[[M: \alpha, \beta]]（多态/泛型占位，Slide 13 提及）</td><td>用于尚未实例化具体类型的泛型参数（如 <code>list(α)</code>）。</td></tr>
  </tbody>
</table></div>

<h3 id="lec11-rules">3.3 基础语言的完整类型规则（Slide 14–27） """ + ppt_btn("Lec11", 27) + r"""</h3>
<div class="concept-card">
  <p>本讲构造了一个包含声明 <code>D</code>、类型 <code>T</code> 与表达式 <code>E</code> 的标准教学子集，<strong>所有规则与符号写法（Slide 27）必须能默写：</strong></p>
  <ul>
    <li><strong>程序顶层与声明（Slide 16–20）</strong>：
      <ul>
        <li><code>P → D ; E</code>（先分析声明填充符号表，再检查主表达式 <code>E</code>；无类型属性计算）。</li>
        <li><code>D₁ → D₂ ; D₃</code>（依次处理声明序列，无附加规则）。</li>
        <li><code>D → T id</code> ⇒ <strong><code>addtype(id.entry, T.type)</code></strong>（将变量名与其计算出的类型写进符号表）。</li>
      </ul>
    </li>
    <li><strong>类型构造（Slide 17–18）</strong>：
      <ul>
        <li><code>T₁ → char</code> ⇒ <code>T₁.type := character</code>（Slide 27 写作 <code>char.type</code>，即 <code>character</code>）；<code>T₁ → int</code> ⇒ <code>integer</code>。</li>
        <li><code>T₁ → T₂ *</code> ⇒ <strong><code>T₁.type := pointer(T₂.type)</code></strong>。</li>
        <li><code>T₁ → T₂ [ num ]</code> ⇒ <strong><code>T₁.type := array(0 .. num.val - 1, T₂.type)</code></strong>。</li>
      </ul>
    </li>
    <li><strong>基本表达式（Slide 21–22）</strong>：
      <ul>
        <li><code>E → char_lit</code> ⇒ <code>E.type := character</code>；<code>E → num</code> ⇒ <code>E.type := integer</code>。</li>
        <li><code>E → id</code> ⇒ <strong><code>E.type := lookup(id.entry)</code></strong>（去符号表里查询该名字之前声明的类型！）。</li>
      </ul>
    </li>
    <li><strong>复合表达式（Slide 23–26）</strong>：
      <ul>
        <li><code>E₁ → E₂ mod E₃</code> ⇒ <code>if (E₂.type == integer and E₃.type == integer) then E₁.type := integer else E₁.type := type_error</code>。</li>
        <li><code>E₁ → * E₂</code>（指针解引用）⇒ <code>if (E₂.type == pointer(t)) then E₁.type := t else E₁.type := type_error</code>。</li>
        <li><code>E₁ → E₂ [ E₃ ]</code>（数组取下标）⇒ <code>if (E₂.type == array(i, t) and E₃.type == integer) then E₁.type := t else E₁.type := type_error</code>。</li>
      </ul>
    </li>
  </ul>
</div>

<h3 id="lec11-ex">3.4 Slide 28 经典综合例题深度剖析：<code>char *[100] x; *x[3]</code> """ + ppt_btn("Lec11", 28) + r"""</h3>
<p>注意本语言类型语法使用左递归 <code>T → T* | T[num]</code>（与经典 C 右左侧结合声明顺序略有区别，做题时务必严格按照幻灯片的 CFG 树结构走！）：</p>
<ol>
  <li><strong>声明部分 <code>char *[100] x</code></strong>：最内层 <code>T₃ → char</code> 得 <code>character</code>；向上 <code>T₂ → T₃ *</code> 得 <code>pointer(character)</code>；再向上 <code>T₁ → T₂ [100]</code> 把整个包成数组：<strong><code>array(0..99, pointer(character))</code></strong>（即 100 个字符指针构成的数组！），随后执行 <code>addtype(x, array(0..99, pointer(character)))</code>。</li>
  <li><strong>表达式部分 <code>*x[3]</code>（由运算符优先级/推导树知 <code>[]</code> 先与 <code>x</code> 结合）</strong>：
    <ul>
      <li><code>E₃ → id(x)</code> 查表得 <code>array(0..99, pointer(character))</code>；<code>E₄ → num(3)</code> 得 <code>integer</code>；</li>
      <li><code>E₂ → E₃[E₄]</code> 匹配数组规则成功，脱去外层 <code>array</code> 露出元素类型：<strong><code>E₂.type = pointer(character)</code></strong>；</li>
      <li><code>E₁ → *E₂</code> 匹配指针解引用规则成功，脱去 <code>pointer</code> 露出目标类型：<strong><code>E₁.type = character</code></strong>！</li>
    </ul>
  </li>
</ol>
""" + svg_ptr_arr + alert_box("warning", "原课件 Slide 28 语法细节提醒", "<p>Slide 28 例串写作 <code>char *[100] x; *x[3];</code>（表达式末尾多了一个分号 <code>;</code>）。而 Slide 27 定义的顶层产生式是 <code>P → D ; E</code>（表达式后无分号）。手算时剥离末尾分号按 <code>D ; E</code> 解析即可；同时注意若把式子改成 <code>(*x)[3]</code>，因为先做 <code>*x</code> 时 <code>x</code> 是 <code>array</code> 而不是 <code>pointer</code>，第一步就会直接触发 <code>type_error</code>！</p>") + r"""

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec11-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>把 <code>char *[100] x</code> 解析成“指向 char[100] 数组的指针”</strong>：在 C 语言中需加括号 <code>char (*x)[100]</code> 才是数组指针；在本课文法 <code>T₁ → T₂[num]</code> 下，先有 <code>char *</code> 再加 <code>[100]</code>，外层永远是 <code>array(0..99, pointer(character))</code>。</li>
  <li><strong>忘了数组索引下标也必须验证类型为 <code>integer</code></strong>：只看 <code>E₂</code> 是 <code>array</code> 不行，必须同时检查 <code>E₃.type == integer</code>，否则如 <code>a['c']</code>（<code>character</code>）应判为 <code>type_error</code>。</li>
  <li><strong>期待静态类型检查能拦住 <code>*p</code> 空指针崩溃或 <code>a[200]</code> 越界</strong>：明确区分<strong>编译期类型形状校验</strong>（Static Type Checking）和<strong>运行期值校验</strong>（Runtime Bounds/Null Check）。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法与标准作答步骤 ==================== -->
<h2 id="lec11-method">5. 解题方法与标准作答步骤</h2>
<ol>
  <li><strong>先构建/追踪声明树 <code>D</code></strong>：从最底层基类型 <code>char/int</code> 向上逐层套用 <code>pointer(...)</code> 或 <code>array(0..num-1, ...)</code>，并在 <code>D → T id</code> 时立刻把变量记入“符号表（Name → Type）”。</li>
  <li><strong>自底向上检查表达式 <code>E</code></strong>：遇到 <code>id</code> 立即 <code>lookup</code> 符号表；遇到运算符按严格前提条件比对（必须逐个写明 <code>if ... == ... then ... else type_error</code>）。</li>
  <li><strong>若任意子树产出了 <code>type_error</code></strong>：后续任何依赖它的节点在条件比对时均无法匹配（如 <code>type_error == integer</code> 为假），导致 <code>type_error</code> <strong>自动向根节点冒泡</strong>！</li>
</ol>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec11-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（符号表与表达式纠错）</strong>：按本讲 Slide 27 规则检查输入 <code>int [10] a; char c; *(a[c])</code>，指出类型推导在哪一步产生 <code>type_error</code>，并说明它会如何传递。</p>
""" + answer_details(r"""
<ol>
  <li>声明 <code>int [10] a</code> 写入 <code>a : array(0..9, integer)</code>；<code>char c</code> 写入 <code>c : character</code>。</li>
  <li>检查子表达式 <code>a[c]</code>：虽然 <code>a</code> 的类型符合 <code>array(0..9, integer)</code>，但下标 <code>c</code> 查表得 <code>character ≠ integer</code>！因此根据数组规则，<code>a[c]</code> 直接返回 <strong><code>type_error</code></strong>。</li>
  <li>外层解引用 <code>*(a[c])</code> 发现内层类型为 <code>type_error ≠ pointer(t)</code>，于是整棵树最终根类型也是 <code>type_error</code>。</li>
</ol>
""") + r"""

<p><strong>练习 2（8 种类型表达式写法练习）</strong>：分别写出以下描述的正规类型表达式：(a) 一个含两个字段 <code>age</code>（整型）和 <code>grade</code>（字符型）的结构体/记录；(b) 一个接收“整型和字符指针”并返回“整型”的函数。</p>
""" + answer_details(r"""
<ul>
  <li>(a) <code>record((age × integer) × (grade × character))</code></li>
  <li>(b) <code>(integer × pointer(character)) → integer</code></li>
</ul>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec11-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>构式</th><th>核心推导式</th></tr></thead>
  <tbody>
    <tr><td><code>D → T id</code></td><td><code>addtype(id.entry, T.type)</code></td></tr>
    <tr><td><code>T₁ → T₂*</code> / <code>T₂[num]</code></td><td><code>pointer(T₂.type)</code> / <code>array(0..num.val-1, T₂.type)</code></td></tr>
    <tr><td><code>E → id</code></td><td><code>lookup(id.entry)</code></td></tr>
    <tr><td><code>E₁ → *E₂</code></td><td>若 <code>E₂.type == pointer(t)</code> 得 <code>t</code>，否则 <code>type_error</code>（不查 Null！）</td></tr>
    <tr><td><code>E₁ → E₂[E₃]</code></td><td>若 <code>E₂.type == array(i,t) ∧ E₃.type == integer</code> 得 <code>t</code>，否则 <code>type_error</code>（不查越界！）</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec11-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec10_Syntax_Directed_Translation.html">Lec10</a></strong>：用 SDD 属性流把类型从叶子和声明中传递并检验。</li>
  <li><strong>下启 <a href="Lec12_Type_System_Part2.html">Lec12</a></strong>：补充布尔、语句（<code>void</code>）、函数声明/调用（词法作用域与 Modus Ponens），完成全例 33 步大追踪！</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 29</td><td>Cover / Outline / End</td><td>目标覆盖留痕。</td></tr>
    <tr><td>Slide 3–8</td><td>Semantic Analysis / Type Checking / Different Types</td><td>对应 3.1 节：动静态类型检查对比及编译期优化/安全价值。</td></tr>
    <tr><td>Slide 9–13</td><td>Type Expressions / Different Type Expressions</td><td>对应 3.2 节：8 种类型表达式全整理表。</td></tr>
    <tr><td>Slide 14–27</td><td>Type Systems / Typing Rules (D, T, E)</td><td>对应 3.1 与 3.3 节：全部声明/类型/表达式规则 + Null/越界静态边界。</td></tr>
    <tr><td>Slide 28</td><td>Example <code>char *[100] x; *x[3];</code></td><td>对应 3.4 节：完整类型树图 11-1 + 对比 <code>(*x)[3]</code> + 末尾分号说明。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="lec11",
        badge="Lec11",
        short_title="类型系统 Part 1：类型表达式与基础检查",
        full_title="Lecture 11 语义分析与类型系统（Part 1）",
        source_desc="Lec11 Semantic Analysis - Type System Part 1.pptx（共 29 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec11", "label": "Lec11 · Type System Part 1", "count": 29}],
        prev_page=("Lec10_Syntax_Directed_Translation.html", "Lec10 语法制导翻译（SDD & AST）"),
        next_page=("Lec12_Type_System_Part2.html", "Lec12 类型系统 Part 2 & Ex 2 全例"),
        out_path=OUT_ROOT / "Lec11_Type_System_Part1.html",
    )


# ==============================================================================
# LEC 12: TYPE SYSTEM PART 2 + TYPE CHECKING EXAMPLE 2
# ==============================================================================
def build_lec12() -> None:
    svg_ex2_tree = svg_figure(
        r"""
<rect x="295" y="10" width="160" height="28" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
<text x="375" y="29" text-anchor="middle" font-size="12.5" font-weight="700">P [type = void] (Acc ✓)</text>

<line x1="335" y1="38" x2="215" y2="70" stroke="#64748b" stroke-width="1.5"/>
<line x1="375" y1="38" x2="375" y2="70" stroke="#64748b" stroke-width="1.5"/>
<line x1="415" y1="38" x2="575" y2="70" stroke="#64748b" stroke-width="1.5"/>

<!-- D1 -> D2 ; D3 -->
<rect x="165" y="70" width="100" height="26" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
<text x="215" y="87" text-anchor="middle" font-size="12" font-weight="700">D₁ (声明总树)</text>
<text x="375" y="88" text-anchor="middle" font-size="14" font-weight="700">;</text>

<line x1="180" y1="96" x2="85" y2="132" stroke="#64748b" stroke-width="1.4"/>
<line x1="250" y1="96" x2="325" y2="132" stroke="#64748b" stroke-width="1.4"/>
<rect x="20" y="132" width="130" height="28" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="85" y="149" text-anchor="middle" font-size="11" font-weight="700">D₂: bool x [x→bool]</text>

<rect x="195" y="132" width="260" height="28" rx="5" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.8"/>
<text x="325" y="150" text-anchor="middle" font-size="11" font-weight="700">D₃: bool f(int a) a&lt;0 [f→(int→bool), 删 a]</text>

<line x1="250" y1="160" x2="155" y2="200" stroke="#64748b" stroke-width="1.4"/>
<line x1="315" y1="160" x2="295" y2="200" stroke="#64748b" stroke-width="1.4"/>
<line x1="395" y1="160" x2="415" y2="200" stroke="#64748b" stroke-width="1.4"/>

<rect x="100" y="200" width="110" height="24" rx="4" fill="#fef3c7" stroke="#d97706"/>
<text x="155" y="216" text-anchor="middle" font-size="10.5">T₁[bool] id₁(f)</text>
<rect x="225" y="200" width="135" height="24" rx="4" fill="#fef3c7" stroke="#d97706"/>
<text x="292" y="216" text-anchor="middle" font-size="10.5">(T₂[int] id₂(a)) +addtype(a)</text>
<rect x="372" y="200" width="120" height="24" rx="4" fill="#dcfce7" stroke="#16a34a"/>
<text x="432" y="216" text-anchor="middle" font-size="10.5" font-weight="700">E: a&lt;0 [bool == T₁!]</text>

<line x1="432" y1="224" x2="432" y2="254" stroke="#64748b" stroke-width="1.4"/>
<rect x="355" y="254" width="155" height="24" rx="4" fill="#f8fafc" stroke="#64748b"/>
<text x="432" y="270" text-anchor="middle" font-size="10.5">E[int](a) &lt; E[int](0)</text>

<!-- S -> id(x) = E(f(0)) -->
<rect x="495" y="70" width="170" height="28" rx="5" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
<text x="580" y="88" text-anchor="middle" font-size="11.5" font-weight="700">S: x = f(0) [type = void]</text>
<line x1="540" y1="98" x2="530" y2="132" stroke="#64748b" stroke-width="1.4"/>
<line x1="615" y1="98" x2="645" y2="132" stroke="#64748b" stroke-width="1.4"/>
<rect x="495" y="132" width="75" height="24" rx="4" fill="#fef3c7" stroke="#d97706"/>
<text x="532" y="148" text-anchor="middle" font-size="10.8">id(x)[bool]</text>
<rect x="585" y="132" width="140" height="24" rx="4" fill="#eff6ff" stroke="#2563eb"/>
<text x="655" y="148" text-anchor="middle" font-size="10.8">E: f(0) [bool]</text>

<line x1="630" y1="156" x2="600" y2="200" stroke="#64748b" stroke-width="1.4"/>
<line x1="675" y1="156" x2="700" y2="200" stroke="#64748b" stroke-width="1.4"/>
<rect x="530" y="200" width="115" height="24" rx="4" fill="#eff6ff" stroke="#2563eb"/>
<text x="587" y="216" text-anchor="middle" font-size="10.5">E₂(f)[int→bool]</text>
<rect x="655" y="200" width="82" height="24" rx="4" fill="#fef3c7" stroke="#d97706"/>
<text x="696" y="216" text-anchor="middle" font-size="10.5">E₃(0)[int]</text>
""",
        "图 12-1：Type Checking Example 2 完整程序 bool x; bool f(int a) a < 0; x = f(0)$ 的语义与作用域注释树",
        width=760,
        height=292,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h2 id="lec12-obj">1. 学习目标与本讲路线图 """ + ppt_btn("Lec12", 2) + r"""</h2>
<p><em>来源说明：整合 <code>Lec12 Semantic Analysis - Type System Part 2.pptx</code>（22 页）及配套独立全步推演课件 <code>Type Checking Example 2.pptx</code>（35 页，可在右上角 PPT 窗随时切换查看原片）。</em></p>
<ul>
  <li>掌握 <strong>布尔表达式（Booleans）</strong> 与 <strong>关系运算（<code>relat_op</code>）</strong> 的类型检查规则，明确比较运算返回 <code>boolean</code> 的特点。</li>
  <li>掌握 <strong>语句（Statements）</strong> 的类型设计理念——为什么正确语句的类型规定为 <strong><code>void</code></strong>，且只要出现一处类型出错便会向全局传播 <code>type_error</code>。</li>
  <li>深刻理解 <strong>函数声明与调用（Functions）</strong> 的三大重点：形参 <code>addtype</code> 注入局部作用域、返回类型比对与函数箭头类型 [[M: s \to t]] 构造、函数结束时 <code>removetype</code> 销毁形参、以及它与数理逻辑 <strong>Modus Ponens</strong> 的同构关系。</li>
  <li>完整复现 <code>Type Checking Example 2.pptx</code> 对 <code>bool x; bool f(int a) a &lt; 0; x = f(0)$</code> 的全部 33 步归约 + 符号表动态生灭生命周期。</li>
</ul>
""" + km_flow([
            ("1. 布尔与关系规则", "relat_op 要求左右相等(int/char)→bool"),
            ("2. 语句与 void 类型", "if/while 条件必为 bool，语句自身 void"),
            ("3. 函数作用域生命周期", "进函数前 addtype(形参)，出函数删形参"),
            ("4. 函数调用与逻辑", "s→t 匹配 s 得 t ≡ Modus Ponens"),
            ("5. 33 步 Ex2 全例", "看清移进-归约如何驱动符号表生灭"),
        ]) + r"""

<!-- ==================== MODULE 2: 前置知识与衔接 ==================== -->
<h2 id="lec12-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li><strong>上承 <a href="Lec11_Type_System_Part1.html">Lec11</a></strong>：延续类型表达式与 <code>addtype / lookup / type_error</code> 核心接口。</li>
  <li><strong>衔接 <a href="Lec07_Bottom_Up_Parsing.html">Lec07</a>–<a href="Lec08_SLR_Parser_Construction.html">Lec08</a></strong>：在 Example 2（35 页动画）里，每一步类型动作都是在 Shift-Reduce 归约产生式的那一瞬间被触发的！</li>
</ul>

<!-- ==================== MODULE 3: 主体精讲 ==================== -->
<h2 id="lec12-body">3. 布尔、语句、函数规则与 33 步全例精讲</h2>

<h3 id="lec12-bool">3.1 布尔类型与关系表达式（Slide 3–8） """ + ppt_btn("Lec12", 5) + r"""</h3>
<div class="concept-card">
  <ul>
    <li>新增类型 <code>T₁ → boolean</code>（结果类型记为 <code>bool</code>），以及常量 <code>E → true | false</code>（<code>E.type := bool</code>）。</li>
    <li><strong>逻辑运算</strong>：
      <ul>
        <li><code>E₁ → not E₂</code>：若 <code>E₂.type == bool</code> 则 <code>E₁.type := bool</code>，否则 <code>type_error</code>。</li>
        <li><code>E₁ → E₂ bool_op E₃</code>（如 <code>and / or</code>）：若左右均为 <code>bool</code> 则 <code>bool</code>，否则 <code>type_error</code>。</li>
      </ul>
    </li>
    <li><strong>关系运算（Slide 7）</strong>：<code>E₁ → E₂ relat_op E₃</code>（如 <code>&lt;, &gt;, ==</code>）：
      <br/>在本教学语言中允许同为整型或同为字符比较：<code>if ((E₂.type == integer and E₃.type == integer) or (E₂.type == character and E₃.type == character)) then E₁.type := bool else E₁.type := type_error</code>。</li>
  </ul>
</div>
""" + alert_box("warning", "原课件重复下标勘误（Lec12 Slide 5, 14, 20）", "<p>在 Slide 5、Slide 14 和 Slide 20 的文法总结框中，关系表达式产生式被错写成了重复下标 <code>E₁ → E₂ relat_op E₂</code>；而在具体讲解页面 Slide 7（以及 Example 2 Step 19）里均正确写作 <strong><code>E₁ → E₂ relat_op E₃</code></strong>。手写时务必使用 <code>E₂</code> 和 <code>E₃</code> 区分左右两个操作数。</p>") + r"""

<h3 id="lec12-stmt">3.2 语句（Statements）的类型检查：为什么用 <code>void</code>？（Slide 9–14） """ + ppt_btn("Lec12", 10) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 为什么语句也有 <code>S.type</code>？</strong> 语句不计算返回值，因此只要语句内部一切合法，统一赋予特殊基本类型 <strong><code>void</code></strong>；但只要语句条件或子语句里出错，就赋 <strong><code>type_error</code></strong> 并沿着控制流树继续向上传递！</p>
  <div class="table-wrap"><table>
    <thead><tr><th>语句产生式（Slide 10–14）</th><th>类型检查规则与判断条件</th></tr></thead>
    <tbody>
      <tr><td><code>S → id = E</code>（赋值）</td><td><code>if (lookup(id.entry) == E.type) then S.type := void else S.type := type_error</code></td></tr>
      <tr><td><code>S₁ → if E then S₂</code></td><td><code>if (E.type == bool) then S₁.type := S₂.type else S₁.type := type_error</code>（注意：若条件合法，结果取决于子语句 <code>S₂</code>！）</td></tr>
      <tr><td><code>S₁ → while E do S₂</code></td><td><code>if (E.type == bool) then S₁.type := S₂.type else S₁.type := type_error</code></td></tr>
      <tr><td><code>S₁ → S₂ ; S₃</code>（顺序）</td><td><code>if (S₂.type == void and S₃.type == void) then S₁.type := void else S₁.type := type_error</code></td></tr>
    </tbody>
  </table></div>
</div>

<h3 id="lec12-func">3.3 函数声明、作用域生命周期与 Modus Ponens（Slide 15–21） """ + ppt_btn("Lec12", 18) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 函数定义声明（Slide 15–18）</strong>：规则 <strong>[[M: D \to T_1\;\text{id}_1\;(\;T_2\;\text{id}_2\;)\;E]]</strong>（即返回类型为 [[M: T_1]]、函数名 [[M: \text{id}_1]]、单参数 [[M: \text{id}_2 : T_2]]、函数体为单一表达式 [[M: E]]）。</p>
  <p><strong>难点：为什么不能像普通变量那样只等 <code>D</code> 整个归约时才执行动作？</strong><br/>
  因为函数体 <code>E</code> 里会引用形参 <code>id₂</code>（如 <code>a &lt; 0</code>）！如果在 LR 归约整条 <code>D</code> 之前还没把 <code>id₂</code> 塞进符号表，检查 <code>E</code> 时 <code>lookup(a)</code> 就会失败；而函数体结束后，<code>id₂</code> 在外部世界又不该再存在！于是<strong>必须在时间上拆成两半</strong>：</p>
  <ol>
    <li><strong>进入函数体 [[M: E]] 之前（读完参数宣言 [[M: T_2\;\text{id}_2]] 时）</strong>：执行 <code>addtype(id₂.entry, T₂.type)</code>，让参数在函数作用域内生效；</li>
    <li><strong>整条函数声明归约完成时（Slide 18）</strong>：
      <ul>
        <li>核对函数体返回值与声明是否一致：<code>if (E.type == T₁.type) then addtype(id₁.entry, T₂.type → T₁.type) else addtype(id₁.entry, type_error)</code>；</li>
        <li><strong>立刻撤销形参作用域：<code>removetype(id₂.entry)</code></strong>（把形参从符号表中弹出！）。</li>
      </ul>
    </li>
  </ol>
  <p><strong>2. 函数调用规则（Slide 19）与逻辑学同构（Slide 21）</strong>：规则 <code>E₁ → E₂ ( E₃ )</code>：</p>
  [[D: \text{if } (E_2.\text{type} == s \to t \;\land\; E_3.\text{type} == s) \text{ then } E_1.\text{type} := t \text{ else } E_1.\text{type} := \text{type\_error}]]
  <p><strong>Slide 21 深刻联系（Curry-Howard 同构 / Modus Ponens）</strong>：抽掉文法符号只保留前提和结论，函数调用规则就是数理逻辑经典的<strong>肯定前件式（Modus Ponens）</strong>：已知 [[M: p \to q]] 且 [[M: p]] 成立，推出 [[M: q]] 成立（对应：有 [[M: s \to t]] 且实参有类型 [[M: s]]，推出返回值类型 [[M: t]]）！因此<strong>编译器的静态类型检查在数学本质上就是一种机械化的定理证明</strong>。</p>
</div>

<h3 id="lec12-ex2">3.4 Type Checking Example 2 完整全步推演（35 页动画，Step 0–33） """ + ppt_btn("TypeCheckingEx2", 1) + r"""</h3>
""" + alert_box("note", "Type Checking Example 2.pptx 必读前置说明（Slide 1）", r"""
<ul>
  <li>原课件 Slide 1 明确注明：配置栈中出现的红色状态号 <code>1, 2, 3...</code> 只是<strong>示意编号</strong>（工程中需按 Lec08 构表）。</li>
  <li>Slide 1 文字预告说参数动作拆在 Step 13 与 Step 21，而实际逐页动画中，<strong><code>addtype(a, integer)</code> 实际触发在 Step 12（Slide 14 移进 <code>a</code> 时），<code>remove(a)</code> 与函数注册实际触发在 Step 20（Slide 22 归约 <code>D→T₁ id₁ (T₂ id₂) E</code> 时）</strong>——点击下方关键页按钮可直接对照原片验证！</li>
</ul>
""") + svg_ex2_tree + r"""
<p><strong>输入程序</strong>：<code>bool x; bool f(int a) a &lt; 0; x = f(0)$</code>。核心里程碑步骤与符号表动态生灭表：</p>
<div class="table-wrap"><table>
  <thead><tr><th>步骤 / 原片</th><th>Parsing 动作</th><th>Type Checking 语义动作</th><th>当时符号表快照</th></tr></thead>
  <tbody>
    <tr><td>Step 0–5 """ + ppt_btn("TypeCheckingEx2", 6) + r"""</td><td><code>shift bool → T → id(x)</code>，<code>reduce D → T id</code></td><td><code>T.type := bool</code>，<code>addtype(x, bool)</code></td><td><code>{ x : bool }</code></td></tr>
    <tr><td>Step 6–12 """ + ppt_btn("TypeCheckingEx2", 14) + r"""</td><td>读入 <code>; bool f ( int a</code>（Step 12 移进 <code>a</code>）</td><td><code>T₁=bool</code>, <code>T₂=int</code>；<strong>进入函数体前 <code>addtype(a, int)</code></strong></td><td><code>{ x : bool, a : int }</code></td></tr>
    <tr><td>Step 13–19 """ + ppt_btn("TypeCheckingEx2", 21) + r"""</td><td>移进 <code>)</code>，规约 <code>a &lt; 0</code> 为 <code>E₁ → E₂ rel_op E₃</code></td><td>查表得 <code>a: int</code>，<code>0: int</code> ⇒ <strong><code>E₁.type := bool</code></strong></td><td><code>{ x : bool, a : int }</code></td></tr>
    <tr><td>Step 20–21 """ + ppt_btn("TypeCheckingEx2", 22) + r"""</td><td><strong><code>reduce D → T₁ id₁ (T₂ id₂) E</code></strong>，再 <code>D₁→D₂;D₃</code></td><td>校验 <code>E.type(bool) == T₁.type(bool)</code> ⇒ <code>addtype(f, int→bool)</code>；<strong>立即 <code>remove(a)</code></strong></td><td><strong><code>{ x : bool, f : int → bool }</code></strong>（<code>a</code> 已销毁！）</td></tr>
    <tr><td>Step 22–31 """ + ppt_btn("TypeCheckingEx2", 33) + r"""</td><td>读入 <code>; x = f ( 0 )</code>，归约 <code>E₁ → E₂(E₃)</code></td><td>查表 <code>f: int→bool</code> 且实参 <code>0: int</code>（Modus Ponens！）⇒ <strong><code>f(0).type := bool</code></strong></td><td><code>{ x : bool, f : int → bool }</code></td></tr>
    <tr><td>Step 32–33 """ + ppt_btn("TypeCheckingEx2", 35) + r"""</td><td><code>reduce S → id = E</code>，<code>reduce P → D ; S</code></td><td>查表 <code>x: bool == f(0): bool</code> ⇒ <code>S.type := void</code>，整串接受 ✓</td><td><code>{ x : bool, f : int → bool }</code></td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec12-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>在函数声明结束时忘了执行 <code>removetype(id₂.entry)</code></strong>：形参是局部变量！如果忘了删除 <code>a</code>，外部主程序误写 <code>x = a</code> 时编译器会去查出函数形参并放行，导致严重的作用域泄漏 Bug。</li>
  <li><strong>把 <code>if E then S₂</code> 的成功返回类型想成 <code>E.type (bool)</code></strong>：条件虽然要求是 <code>bool</code>，但整条语句的价值在于内部动作 <code>S₂</code> 有没有类型错误，故必须赋值 <code>S₁.type := S₂.type</code>（只有 <code>S₂</code> 合法才是 <code>void</code>）！</li>
  <li><strong>把函数体返回不一致时的错误放进“返回值”而不是函数符号表项</strong>：若 <code>bool f(int a) 1 + 2</code> 中函数体算得 <code>integer ≠ bool</code>，<code>addtype(f, type_error)</code> 会把函数自身标记失效。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法与标准作答步骤 ==================== -->
<h2 id="lec12-method">5. 解题方法与标准作答步骤</h2>
<ol>
  <li><strong>遇到多文件/大程序先找“符号表变化点”</strong>：每遇到变量声明 <code>D→Tid</code> 记下追加；每遇函数左圆括号/形参结束，推入形参作用域；函数体归约时核对 <code>E.type == T₁.type</code>、写下箭头类型 <code>T₂→T₁</code> 并立即画线划掉形参。</li>
  <li><strong>所有语句层 <code>S</code> 检查两件事</strong>：第一条件分支是否严格 <code>bool</code>，第二所有子语句是否全部返回 <code>void</code>。</li>
  <li><strong>所有函数调用 <code>f(arg)</code> 写三步证明</strong>：写出 <code>f</code> 查表所得 <code>s→t</code>、写出 <code>arg</code> 所算 <code>s'</code>、核对 <code>s == s'</code> 并得出 <code>t</code>。</li>
</ol>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec12-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（符号表与作用域查错）</strong>：紧接着 Example 2 的最后一行把 <code>x = f(0)</code> 改成 <code>x = f(a &lt; 0)</code>（即在函数外使用了形参名 <code>a</code>），结果会怎样？请指出在哪个阶段报什么错。</p>
""" + answer_details(r"""
<p>在 <strong>Step 20</strong> 函数声明 <code>D → bool f(int a) a &lt; 0</code> 归约完成时，已经执行了 <code>removetype(a)</code>，因此外部符号表里只有 <code>{x: bool, f: int→bool}</code>，根本没有 <code>a</code>！当后续扫描主语句中的 <code>a &lt; 0</code> 执行 <code>lookup(a)</code> 时，发现未定义（或 <code>type_error</code>），从而拦截非法作用域访问。</p>
""") + r"""

<p><strong>练习 2（if-then 语句错误传播）</strong>：已知 <code>int x; bool b; if (b) then x = true</code>。请按照 Slide 11 和 Slide 10 规则给出每层节点的 <code>.type</code>。</p>
""" + answer_details(r"""
<ul>
  <li>内部赋值 <code>S₂: x = true</code>：<code>lookup(x) = integer</code>，<code>true.type = bool</code>，二者不相等 ⇒ <code>S₂.type = type_error</code>。</li>
  <li>外层 <code>S₁ → if (E) then S₂</code>：虽然条件 <code>E(b).type == bool</code> 通过了判断，但规则要求 <code>S₁.type := S₂.type</code> ⇒ 整条 <code>if</code> 语句最终得到 <strong><code>type_error</code></strong>！</li>
</ul>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec12-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>规则族</th><th>核心要点</th></tr></thead>
  <tbody>
    <tr><td><code>relat_op</code></td><td><code>E₂, E₃</code> 同为 <code>int</code> 或同为 <code>char</code> ⇒ 返回 <code>bool</code>（注意下标不是两个 <code>E₂</code>）。</td></tr>
    <tr><td>语句 <code>S</code></td><td>正确结果全为 <strong><code>void</code></strong>；<code>if / while</code> 条件要 <code>bool</code> 且继承子语句类型。</td></tr>
    <tr><td>函数生命周期</td><td>进体前 <code>addtype(形参)</code> → 出体时核对 <code>E.type == T₁.type</code> → 存 <code>T₂→T₁</code> → <code>removetype(形参)</code>。</td></tr>
    <tr><td>函数调用</td><td><code>(s→t) ∧ s ⊢ t</code>，同构于数理逻辑 <strong>Modus Ponens</strong>。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec12-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec11_Type_System_Part1.html">Lec11</a></strong>：完成了从原子类型到布尔、语句和函数作用域的全部静态语义分析体系。</li>
  <li><strong>下启 <a href="Lec13_Intermediate_Code_Generation.html">Lec13</a></strong>：一旦程序通过了全部类型检查（未出现 <code>type_error</code>），编译器便正式进入下一阶段——生成与机器无关的中间代码（Three-Address Code）并分配静态/动态内存偏移量。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Lec12 Slide 1–2, 22</td><td>Cover / Outline / End</td><td>目标覆盖留痕。</td></tr>
    <tr><td>Lec12 Slide 3–8</td><td>Typing for Booleans</td><td>对应 3.1 节：<code>bool / not / bool_op / relat_op</code> 及 Slide 5 勘误。</td></tr>
    <tr><td>Lec12 Slide 9–14</td><td>Typing for Statements</td><td>对应 3.2 节：赋值/分支/循环/序列（<code>void</code> 与 <code>type_error</code> 传播）及 Slide 14 勘误。</td></tr>
    <tr><td>Lec12 Slide 15–21</td><td>Functions / Summary / Mathematical Logic</td><td>对应 3.3 节：作用域 <code>addtype/removetype</code>、函数调用、Slide 20 勘误与 Modus Ponens。</td></tr>
    <tr><td>TypeCheckingEx2 Slide 1–35</td><td>Configuration &amp; Steps 0–33</td><td>对应 3.4 节：图 12-1 全程序语义树 + Slide 1 与 Step 12/20 细节全表。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="lec12",
        badge="Lec12",
        short_title="类型系统 Part 2（布尔、语句、函数与 Ex2）",
        full_title="Lecture 12 类型系统 Part 2 & Example 2 全步演练",
        source_desc="Lec12 Semantic Analysis - Type System Part 2.pptx (22p) + Type Checking Example 2.pptx (35p)",
        body_html=body,
        ppt_decks=[
            {"tag": "Lec12", "label": "Lec12 · Type System Part 2", "count": 22},
            {"tag": "TypeCheckingEx2", "label": "Example 2 · 35p 全动画", "count": 35},
        ],
        prev_page=("Lec11_Type_System_Part1.html", "Lec11 类型系统 Part 1"),
        next_page=("Lec13_Intermediate_Code_Generation.html", "Lec13 中间代码生成与内存布局"),
        out_path=OUT_ROOT / "Lec12_Type_System_Part2.html",
    )


# ==============================================================================
# LEC 13: INTERMEDIATE CODE GENERATION & CODE OPTIMIZATION
# ==============================================================================
def build_lec13() -> None:
    svg_3ac_expr = svg_figure(
        r"""
<rect x="240" y="14" width="230" height="30" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
<text x="355" y="33" text-anchor="middle" font-size="11.5" font-weight="700">S (a = b + c * d) [code += a = temp1]</text>

<line x1="280" y1="44" x2="110" y2="85" stroke="#64748b" stroke-width="1.5"/>
<line x1="355" y1="44" x2="355" y2="85" stroke="#64748b" stroke-width="1.5"/>
<line x1="420" y1="44" x2="520" y2="85" stroke="#64748b" stroke-width="1.5"/>

<rect x="45" y="85" width="130" height="26" rx="5" fill="#fef3c7" stroke="#d97706" stroke-width="1.6"/>
<text x="110" y="102" text-anchor="middle" font-size="11.5" font-weight="700">id₁ [name = a]</text>
<text x="355" y="103" text-anchor="middle" font-size="15" font-weight="700">=</text>
<rect x="425" y="85" width="190" height="28" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
<text x="520" y="103" text-anchor="middle" font-size="11.5" font-weight="700">E₅ [name=temp1] (temp1=b+temp0)</text>

<line x1="465" y1="113" x2="365" y2="152" stroke="#64748b" stroke-width="1.5"/>
<line x1="520" y1="113" x2="520" y2="152" stroke="#64748b" stroke-width="1.5"/>
<line x1="575" y1="113" x2="645" y2="152" stroke="#64748b" stroke-width="1.5"/>

<rect x="305" y="152" width="120" height="26" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="365" y="169" text-anchor="middle" font-size="11">E₁ [name = b]</text>
<text x="520" y="170" text-anchor="middle" font-size="15" font-weight="700">+</text>
<rect x="555" y="152" width="185" height="26" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
<text x="647" y="169" text-anchor="middle" font-size="11" font-weight="700">E₄ [name=temp0] (temp0=c*d)</text>

<line x1="365" y1="178" x2="365" y2="212" stroke="#64748b" stroke-width="1.4"/>
<rect x="308" y="212" width="114" height="24" rx="5" fill="#fef3c7" stroke="#d97706"/>
<text x="365" y="228" text-anchor="middle" font-size="11">id₂ [name = b]</text>

<line x1="600" y1="178" x2="555" y2="212" stroke="#64748b" stroke-width="1.4"/>
<line x1="647" y1="178" x2="647" y2="212" stroke="#64748b" stroke-width="1.4"/>
<line x1="690" y1="178" x2="720" y2="212" stroke="#64748b" stroke-width="1.4"/>

<rect x="495" y="212" width="110" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="550" y="228" text-anchor="middle" font-size="10.8">E₂ [name = c]</text>
<text x="647" y="228" text-anchor="middle" font-size="15" font-weight="700">*</text>
<rect x="668" y="212" width="84" height="24" rx="5" fill="#eff6ff" stroke="#2563eb"/>
<text x="710" y="228" text-anchor="middle" font-size="10.8">E₃ [name = d]</text>

<line x1="550" y1="236" x2="550" y2="262" stroke="#64748b" stroke-width="1.4"/>
<rect x="495" y="262" width="110" height="22" rx="4" fill="#fef3c7" stroke="#d97706"/>
<text x="550" y="277" text-anchor="middle" font-size="10.5">id₃ [name = c]</text>
<line x1="710" y1="236" x2="710" y2="262" stroke="#64748b" stroke-width="1.4"/>
<rect x="665" y="262" width="88" height="22" rx="4" fill="#fef3c7" stroke="#d97706"/>
<text x="709" y="277" text-anchor="middle" font-size="10.5">id₄ [name = d]</text>

<!-- Final 3AC output panel -->
<rect x="18" y="155" width="235" height="122" rx="8" fill="#f8fafc" stroke="#16a34a" stroke-width="1.8"/>
<text x="135" y="177" text-anchor="middle" font-size="12" font-weight="700" fill="#15803d">最终发射的 3AC 序列（Slide 21）</text>
<text x="38" y="202" font-size="12.5" font-family="monospace" font-weight="700">1. temp0 = c * d</text>
<text x="38" y="226" font-size="12.5" font-family="monospace" font-weight="700">2. temp1 = b + temp0</text>
<text x="38" y="250" font-size="12.5" font-family="monospace" font-weight="700">3. a = temp1</text>
""",
        "图 13-1：a = b + c * d 的 S-属性语法树与 13 步解析同步生成的 3 条三地址码（Slide 21）",
        width=760,
        height=296,
    )

    svg_cfg = svg_figure(
        r"""
<defs>
  <marker id="arr13" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
    <path d="M0,0 L7,2.5 L0,5 z" fill="#475569"/>
  </marker>
</defs>
<!-- Left: WHILE CFG -->
<text x="175" y="22" text-anchor="middle" font-size="13" font-weight="700" fill="#1d4ed8">while E do S₂（Slide 23）</text>
<rect x="95" y="36" width="160" height="32" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
<text x="175" y="56" text-anchor="middle" font-size="11.5" font-weight="700">S₁.begin:  E.code</text>

<line x1="175" y1="68" x2="175" y2="96" stroke="#475569" stroke-width="1.5" marker-end="url(#arr13)"/>
<rect x="65" y="96" width="220" height="30" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.8"/>
<text x="175" y="115" text-anchor="middle" font-size="11">if E.name == 0 then goto S₁.after</text>

<line x1="175" y1="126" x2="175" y2="154" stroke="#475569" stroke-width="1.5" marker-end="url(#arr13)"/>
<text x="184" y="145" font-size="10" fill="#15803d">真(≠0)</text>
<rect x="95" y="154" width="160" height="32" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
<text x="175" y="174" text-anchor="middle" font-size="11.5" font-weight="700">S₂.code ; goto S₁.begin</text>

<!-- back edge to begin -->
<path d="M95,170 L32,170 L32,52 L92,52" fill="none" stroke="#2563eb" stroke-width="1.6" marker-end="url(#arr13)"/>
<text x="40" y="116" font-size="10" fill="#2563eb">回跳</text>

<!-- exit edge to after -->
<path d="M285,111 L322,111 L322,216 L240,216" fill="none" stroke="#dc2626" stroke-width="1.6" marker-end="url(#arr13)"/>
<text x="302" y="104" font-size="10" fill="#dc2626">假(==0)</text>
<rect x="105" y="202" width="132" height="28" rx="6" fill="#f1f5f9" stroke="#475569" stroke-width="1.6"/>
<text x="171" y="220" text-anchor="middle" font-size="11.5" font-weight="700">S₁.after: 后续指令</text>

<!-- Divider -->
<line x1="375" y1="12" x2="375" y2="238" stroke="#cbd5e1" stroke-dasharray="5 4"/>

<!-- Right: IF-THEN-ELSE CFG -->
<text x="570" y="22" text-anchor="middle" font-size="13" font-weight="700" fill="#7c3aed">if E then S₂ else S₃（Slide 25）</text>
<rect x="455" y="36" width="230" height="32" rx="6" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.8"/>
<text x="570" y="56" text-anchor="middle" font-size="11.5" font-weight="700">E.code ; if E.name==0 goto S₁.else</text>

<line x1="510" y1="68" x2="470" y2="112" stroke="#16a34a" stroke-width="1.6" marker-end="url(#arr13)"/>
<text x="468" y="94" font-size="10" fill="#15803d">真</text>
<line x1="630" y1="68" x2="670" y2="112" stroke="#dc2626" stroke-width="1.6" marker-end="url(#arr13)"/>
<text x="662" y="94" font-size="10" fill="#dc2626">假</text>

<rect x="405" y="112" width="135" height="44" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
<text x="472" y="131" text-anchor="middle" font-size="11.5" font-weight="700">S₂.code</text>
<text x="472" y="148" text-anchor="middle" font-size="10.5" fill="#15803d">goto S₁.after</text>

<rect x="595" y="112" width="145" height="44" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.8"/>
<text x="667" y="131" text-anchor="middle" font-size="11.5" font-weight="700">S₁.else:</text>
<text x="667" y="148" text-anchor="middle" font-size="10.5">S₃.code</text>

<line x1="472" y1="156" x2="545" y2="202" stroke="#475569" stroke-width="1.5" marker-end="url(#arr13)"/>
<line x1="667" y1="156" x2="595" y2="202" stroke="#475569" stroke-width="1.5" marker-end="url(#arr13)"/>
<rect x="500" y="202" width="140" height="28" rx="6" fill="#f1f5f9" stroke="#475569" stroke-width="1.6"/>
<text x="570" y="220" text-anchor="middle" font-size="11.5" font-weight="700">S₁.after: 后续指令</text>
""",
        "图 13-2：while 循环与 if-then-else 条件语句的 3AC 控制流图（Control Flow Graph, Slide 23 & 25）",
        width=760,
        height=245,
    )

    svg_mem = svg_figure(
        r"""
<defs>
  <marker id="arr13m" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
    <path d="M0,0 L7,2.5 L0,5 z" fill="#2563eb"/>
  </marker>
</defs>
<rect x="45" y="25" width="130" height="190" rx="6" fill="#f1f5f9" stroke="#475569" stroke-width="2"/>
<text x="110" y="110" text-anchor="middle" font-size="13" font-weight="700">Code</text>
<text x="110" y="130" text-anchor="middle" font-size="11" fill="#475569">Read-only area</text>

<rect x="175" y="25" width="175" height="190" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
<text x="262" y="102" text-anchor="middle" font-size="13" font-weight="700" fill="#15803d">Global variables</text>
<text x="262" y="122" text-anchor="middle" font-size="11.5" fill="#15803d">Static area</text>
<text x="262" y="142" text-anchor="middle" font-size="10.5" fill="#475569">(编译期按 offset 递增)</text>
<line x1="185" y1="236" x2="295" y2="236" stroke="#2563eb" stroke-width="2" marker-end="url(#arr13m)"/>
<text x="185" y="254" font-size="11" font-weight="700" fill="#1d4ed8">offset 初值 := start_of_static_area</text>

<rect x="350" y="25" width="160" height="190" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="430" y="102" text-anchor="middle" font-size="13" font-weight="700" fill="#1d4ed8">Heap →</text>
<text x="430" y="122" text-anchor="middle" font-size="11" fill="#1d4ed8">(Malloc 动态分配)</text>

<rect x="510" y="25" width="75" height="190" fill="#fff" stroke="#94a3b8" stroke-dasharray="4 3"/>
<text x="547" y="120" text-anchor="middle" font-size="11" fill="#64748b">自由空间</text>

<rect x="585" y="25" width="135" height="190" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="652" y="102" text-anchor="middle" font-size="13" font-weight="700" fill="#b45309">← Stack</text>
<text x="652" y="122" text-anchor="middle" font-size="11" fill="#b45309">(Function calls)</text>
<text x="652" y="142" text-anchor="middle" font-size="10.5" fill="#475569">(基于当前栈帧偏移)</text>
<text x="530" y="242" text-anchor="middle" font-size="11" font-weight="700" fill="#b45309">Dynamic area (运行时管理)</text>
""",
        "图 13-3：进程内存布局与静态/动态区偏移分配模型（Lec13 Slide 27 & 31）",
        width=760,
        height=265,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h2 id="lec13-obj">1. 学习目标与本讲路线图 """ + ppt_btn("Lec13", 2) + r"""</h2>
<ul>
  <li>理解 <strong>中间代码（Intermediate Representation, IR）</strong> 为什么能把编译器前端与后端解耦（将 [[M: M \times N]] 变为 [[M: M + N]]），以及 <strong>三地址码（Three-Address Code, 3AC）</strong> 的五大标准指令形式。</li>
  <li>掌握表达式与赋值语句的 3AC 综合属性规则（<code>.name</code> + <code>newtemp()</code> + <code>.code</code>），能够手推 <code>a = b + c * d</code> 的全部 13 步同步生成轨迹。</li>
  <li>掌握 <code>while</code> 与 <code>if-then-else</code> 控制流的 3AC 生成规则（<code>newlabel()</code> + 条件跳转 + 标号拼接）并能处理嵌套控制流。</li>
  <li>理解进程内存布局（Static vs Heap/Stack），掌握变量声明的内存字节分配规则与 <strong>Translation Scheme</strong> 初始化动作，并回扣 Lec01 的机器无关代码优化。</li>
</ul>
""" + km_flow([
            ("1. 3AC 五种指令", "每条指令至多 1 个运算符/3 个地址"),
            ("2. 表达式 3AC 生成", "E.name = newtemp() 与 E.code 拼接"),
            ("3. 控制流标号跳转", "while / if-then-else 与 newlabel()"),
            ("4. 变量声明内存分配", "P→{offset:=start} D 翻译方案(4/1/4)"),
            ("5. 回扣 Lec01 3AC 优化", "常量折叠 / 复写传播 / 死代码删除"),
        ]) + r"""

<!-- ==================== MODULE 2: 前置知识与衔接 ==================== -->
<h2 id="lec13-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li><strong>上承 <a href="Lec01_Introduction.html">Lec01（编译器后端与 3AC 优化）</a></strong>：Lec01 介绍了常量折叠与死代码消除都是在三地址码上运行的；本讲揭示这些三地址码究竟是怎么一行行产出来的！</li>
  <li><strong>上承 <a href="Lec10_Syntax_Directed_Translation.html">Lec10（SDD vs Translation Scheme）</a></strong>：本讲前两节（表达式/控制流）使用纯粹的 S-属性 SDD；第三节（内存分配器初始化 <code>offset</code>）则展示了必须把动作嵌在产生式右部最前方的 <strong>Translation Scheme</strong>！</li>
</ul>

<!-- ==================== MODULE 3: 主体精讲 ==================== -->
<h2 id="lec13-body">3. 中间代码生成与内存分配精讲</h2>

<h3 id="lec13-3ac">3.1 为什么用 3AC 及五种标准指令格式（Slide 3–5） """ + ppt_btn("Lec13", 4) + r"""</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题（Slide 3）</strong>：如果直接从 AST 生成 x86/ARM 汇编，每种源语言乘以每种 CPU 架构需要写 [[M: M \times N]] 套编译器；而通过抽象出一层独立的 <strong>三地址码（3AC）</strong>，前端只需统一翻译成 3AC，后端只需把 3AC 翻译成目标指令（[[M: M + N]]），且方便做与硬件无关的通用优化。</p>
  <p><strong>2. 为什么叫“三地址码”（Slide 4）？</strong> 因为它把复杂表达式拆解成极简单的底层指令：每条指令<strong>至多包含一个运算符</strong>和<strong>至多三个地址（操作数/结果，如 <code>x, y, z</code>）</strong>。课程定义了以下 <strong>5 种标准格式</strong>：</p>
  <ol>
    <li>二元运算：<code>x = y op z</code>（如 <code>temp0 = c * d</code>）</li>
    <li>一元运算：<code>x = op y</code>（如 <code>temp0 = -b</code>）</li>
    <li>复写/赋值：<code>x = y</code>（如 <code>a = temp1</code>）</li>
    <li>无条件跳转：<code>goto L</code>（<code>L</code> 是目标指令标号 label）</li>
    <li>条件跳转：<code>if x relop y goto L</code>（以及控制流模板使用的 <code>if t == 0 then goto L</code>）</li>
  </ol>
</div>

<h3 id="lec13-expr">3.2 表达式与赋值的 3AC 属性规则与 13 步全追踪（Slide 5–21） """ + ppt_btn("Lec13", 6) + r"""</h3>
<div class="concept-card">
  <p>每个表达式节点维护两个综合属性（Slide 5–7）：<strong><code>E.name</code></strong>（存放求值结果的变量名或 <code>newtemp()</code> 生成的临时变量）和 <strong><code>E.code</code></strong>（算出该结果的一串 3AC 指令序列，符号 <code>||</code> 表示顺序拼接）。<strong>规则表如下</strong>：</p>
  <div class="table-wrap"><table>
    <thead><tr><th>产生式</th><th><code>.name</code> 规则</th><th><code>.code</code> 拼接规则</th></tr></thead>
    <tbody>
      <tr><td><code>S → id = E</code></td><td><em>（无 <code>S.name</code>，赋值不返回值）</em></td><td><code>E.code || id.name = E.name</code></td></tr>
      <tr><td><code>E₁ → E₂ + E₃</code> / <code>E₂ * E₃</code></td><td><code>E₁.name := newtemp()</code></td><td><code>E₂.code || E₃.code || E₁.name = E₂.name op E₃.name</code></td></tr>
      <tr><td><code>E₁ → - E₂</code></td><td><code>E₁.name := newtemp()</code></td><td><code>E₂.code || E₁.name = - E₂.name</code></td></tr>
      <tr><td><code>E₁ → ( E₂ )</code></td><td><code>E₁.name := E₂.name</code></td><td><code>E₂.code</code></td></tr>
      <tr><td><code>E₁ → id</code></td><td><code>E₁.name := id.name</code>（固有属性）</td><td><code>""</code>（空指令，叶子直接可用）</td></tr>
    </tbody>
  </table></div>
</div>
""" + svg_3ac_expr + r"""
<p><strong>Slide 8–21 完整实算追踪：<code>a = b + c * d</code> 的 13 步解析同步生成（Slide 21 最终状态）：</strong></p>
<div class="table-wrap"><table>
  <thead><tr><th>步骤 / 原片</th><th>栈状态</th><th>动作</th><th>新属性赋值与发射的 3AC 指令</th></tr></thead>
  <tbody>
    <tr><td>Step 0–3 (S8–11)</td><td><code>id = id</code></td><td>移进 <code>a</code>, <code>=</code>, <code>b</code></td><td>记录固有名字：<code>id₁.name=a</code>，<code>id₂.name=b</code></td></tr>
    <tr><td>Step 4 (S12)</td><td><code>id = E</code></td><td><code>reduce E₁ → id₂</code></td><td><code>E₁.name = b</code>，<code>E₁.code = ""</code></td></tr>
    <tr><td>Step 5–7 (S13–15)</td><td><code>id = E + E</code></td><td>移进 <code>+</code>, <code>c</code>；归约 <code>E₂ → id₃</code></td><td><code>id₃.name = c</code> ⇒ <code>E₂.name = c</code>，<code>E₂.code = ""</code></td></tr>
    <tr><td>Step 8–10 (S16–18)</td><td><code>id = E + E * E</code></td><td>移进 <code>*</code>, <code>d</code>；归约 <code>E₃ → id₄</code></td><td><code>id₄.name = d</code> ⇒ <code>E₃.name = d</code>，<code>E₃.code = ""</code></td></tr>
    <tr><td><strong>Step 11</strong> """ + ppt_btn("Lec13", 19) + r"""</td><td><code>id = E + E</code></td><td><strong><code>reduce E₄ → E₂ * E₃</code></strong></td><td>分配 <strong><code>E₄.name = temp0</code></strong>；发射：<code>temp0 = c * d</code></td></tr>
    <tr><td><strong>Step 12</strong> """ + ppt_btn("Lec13", 20) + r"""</td><td><code>id = E</code></td><td><strong><code>reduce E₅ → E₁ + E₄</code></strong></td><td>分配 <strong><code>E₅.name = temp1</code></strong>；拼接发射：<code>temp1 = b + temp0</code></td></tr>
    <tr><td><strong>Step 13</strong> """ + ppt_btn("Lec13", 21) + r"""</td><td><code>S</code></td><td><strong><code>reduce S → id₁ = E₅</code></strong></td><td>末尾拼接：<code>a = temp1</code>（完成全串！）</td></tr>
  </tbody>
</table></div>

<h3 id="lec13-ctrl">3.3 控制流翻译：while 与 if-then-else（Slide 22–26） """ + ppt_btn("Lec13", 23) + r"""</h3>
<div class="concept-card">
  <p>为生成分支跳转，引入新标号函数 <strong><code>newlabel()</code></strong>，为每条控制语句预先分配 <code>begin / else / after</code> 标号属性：</p>
  <ul>
    <li><strong><code>S₁ → while E do S₂</code>（Slide 23）</strong>：
      <code>S₁.begin := newlabel()</code>；<code>S₁.after := newlabel()</code>；<br/>
      <code>S₁.code := S₁.begin : || E.code || if E.name == 0 then goto S₁.after || S₂.code || goto S₁.begin || S₁.after :</code>
    </li>
    <li><strong><code>S₁ → if E then S₂ else S₃</code>（Slide 25）</strong>：
      <code>S₁.else := newlabel()</code>；<code>S₁.after := newlabel()</code>；<br/>
      <code>S₁.code := E.code || if E.name == 0 then goto S₁.else || S₂.code || goto S₁.after || S₁.else : || S₃.code || S₁.after :</code>
    </li>
  </ul>
</div>
""" + svg_cfg + r"""
<div class="table-wrap"><table>
  <thead><tr><th>Slide 24: <code>while a + b do x = y * z</code></th><th>Slide 26: <code>if a + b then x = y * z else u = v - w</code></th></tr></thead>
  <tbody>
    <tr><td><pre>L0:
    t0 = a + b
    if t0 == 0 then goto L1
    t1 = y * z
    x = t1
    goto L0
L1:</pre></td><td><pre>    t0 = a + b
    if t0 == 0 then goto L0
    t1 = y * z
    x = t1
    goto L1
L0:
    t2 = v - w
    u = t2
L1:</pre></td></tr>
  </tbody>
</table></div>

<h3 id="lec13-mem">3.4 变量声明、内存布局与 Translation Scheme（Slide 27–31） """ + ppt_btn("Lec13", 27) + r"""</h3>
""" + svg_mem + r"""
<div class="concept-card">
  <p><strong>1. 为什么声明初始化规则是一个 Translation Scheme 而非 SDD（Slide 28）？</strong><br/>
  看顶层产生式：<strong><code>P → { offset := start_of_static_area } D</code></strong>。注意那段 <code>offset := ...</code> <strong>并不是等 <code>D</code> 分析完才算，而是在进入解析任何变量声明 <code>D</code> 之前就要立刻执行的动作！</strong>一旦规定了动作插入符号右部之间的执行次序，它就属于 <strong>Translation Scheme</strong>。</p>
  <p><strong>2. 32 位机器上的声明类型与字节大小规则（Slide 29–30）</strong>：</p>
  <ul>
    <li><code>T → int</code> ⇒ <code>T.type := integer</code>，<strong><code>T.size := 4</code></strong>；<code>T → char</code> ⇒ <code>character</code>，<strong><code>T.size := 1</code></strong>；</li>
    <li><code>T₁ → T₂ *</code> ⇒ <code>pointer(T₂.type)</code>，<strong><code>T₁.size := 4</code></strong>（32 位指针统一占 4 字节，不管指向什么类型！）；</li>
    <li><code>T₁ → T₂ [ num ]</code> ⇒ <code>array(0..num.val-1, T₂.type)</code>，<strong><code>T₁.size := num.val * T₂.size</code></strong>；</li>
    <li><code>D → T id</code> ⇒ <strong><code>addtype(id.entry, T.type, T.size, offset); offset := offset + T.size</code></strong>。</li>
  </ul>
  <p><strong>【补充手算示例】</strong>设静态区起始地址 <code>start = 1000</code>，依次声明 <code>int a; char b; int[10] c; char* p;</code>，符号表分得结果如下：</p>
  <ul>
    <li><code>a</code>：<code>type=integer, size=4, offset=1000</code>（之后 <code>offset=1004</code>）</li>
    <li><code>b</code>：<code>type=character, size=1, offset=1004</code>（之后 <code>offset=1005</code>，课件模型不考虑字节对齐 padding）</li>
    <li><code>c</code>：<code>type=array(0..9, integer), size=40, offset=1005</code>（之后 <code>offset=1045</code>）</li>
    <li><code>p</code>：<code>type=pointer(character), size=4, offset=1045</code>（之后 <code>offset=1049</code>）</li>
  </ul>
  <p><strong>3. 动态变量与回扣 <a href="Lec01_Introduction.html#lec01-ir-backend">Lec01（代码优化）</a>（Slide 31）</strong>：局部变量放在运行栈（Stack）上，<code>offset</code> 相对于当前栈帧起始；注意变量的 <code>type</code> 和 <code>size</code> 全都在<strong>编译期</strong>算出，运行时芯片根本不知什么是 <code>type</code>，只认偏移地址！生成好的 3AC 在送往后端前还会做 <strong>常量折叠</strong>、<strong>复写传播</strong>（例如若前文是 <code>t1 = c * d; x = t1</code> 且 <code>t1</code> 不再使用，可直简化为 <code>x = c * d</code>）与 <strong>死代码消除</strong>。</p>
</div>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec13-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>把表达式 <code>S → id = E</code> 也赋予 <code>S.name</code></strong>：赋值语句本身作为语句而非值，<strong>没有 <code>S.name</code></strong>（Slide 6 明确指出）。</li>
  <li><strong><code>if-then-else</code> 里真分支走完忘了写 <code>goto S₁.after</code></strong>：若漏掉那条无条件跳转，真分支执行完后会顺着指令流“穿透掉进（fall through）” <code>S₁.else:</code> 去重复执行 <code>else</code> 代码块！</li>
  <li><strong>误算指针数组的字节大小或混用指针自身大小与目标大小</strong>：指针永远占 <strong>4 字节</strong>（32 位机器）；例如 <code>char *[10]</code>（10 个字符指针数组）占 [[M: 10 \times 4 = 40]] 字节，而非 [[M: 10 \times 1 = 10]] 字节！</li>
</ol>

<!-- ==================== MODULE 5: 解题方法与标准作答步骤 ==================== -->
<h2 id="lec13-method">5. 解题方法与标准作答步骤</h2>
<ol>
  <li><strong>翻译表达式</strong>：先画自底向上的树，每个叶子设好 <code>.name</code>、置空 <code>.code</code>；每归约一次二元/一元运算符，自增编号 <code>t0, t1, ...</code>（或 <code>temp0...</code>）并拼接左、右子节点代码后再加新一行三地址码。</li>
  <li><strong>翻译控制流</strong>：先一口气申领该节点所需的全部标号（<code>begin/after</code> 或 <code>else/after</code>），再按固定结构拼装：条件测试 → 假跳 → 真体 → 跳过/回跳 → 结束标号。若遇到嵌套结构，先算内层子语句各自的 <code>S.code</code> 块，再整块塞进外层模板！</li>
  <li><strong>计算内存偏移</strong>：初始化 <code>offset = start</code>，按从左到右声明顺序逐个累加 <code>size</code>（填表列清楚 <code>id, type, size, offset</code>）。</li>
</ol>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec13-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（嵌套控制流翻译）</strong>：严格按 Slide 23 与 Slide 25 的规则，写出 <code>while a do if b then x = 1 else x = 2</code> 的三地址码（假设标号顺序自 <code>L0</code> 起）。</p>
""" + answer_details(r"""
<pre>L0:
    if a == 0 then goto L1      // while begin=L0, after=L1
    if b == 0 then goto L2      // inner if else=L2, after=L3
    x = 1
    goto L3
L2:
    x = 2
L3:
    goto L0                     // while 体结束跳回条件判断 L0
L1:</pre>
<p><strong>检查点</strong>：内层 <code>if</code> 的 <code>after</code> 标号 <code>L3</code> 后紧接着外层循环的回跳 <code>goto L0</code>，无论走 <code>x=1</code> 还是 <code>x=2</code> 都能正确汇合回到循环头！</p>
""") + r"""

<p><strong>练习 2（复杂类型大小与偏移计算）</strong>：设在 32 位机器下静态区起始 <code>offset = 0</code>，依次声明：<code>int[5] a; char*[4] p; int* q;</code>。请列出每个变量的 <code>type</code>、<code>size</code> 与分配的 <code>offset</code>。</p>
""" + answer_details(r"""
<ul>
  <li><code>a</code>：<code>type = array(0..4, integer)</code>，<code>size = 5 × 4 = 20</code>，<code>offset = 0</code>（新 <code>offset = 20</code>）。</li>
  <li><code>p</code>：<code>type = array(0..3, pointer(character))</code>（4 个指针），<code>size = 4 × 4 = 16</code>，<code>offset = 20</code>（新 <code>offset = 36</code>）。</li>
  <li><code>q</code>：<code>type = pointer(integer)</code>，<code>size = 4</code>，<code>offset = 36</code>（新 <code>offset = 40</code>）。</li>
</ul>
""") + r"""

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec13-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>模块</th><th>核心模板 / 数值</th></tr></thead>
  <tbody>
    <tr><td>3AC 5 种形式</td><td><code>x=y op z</code>, <code>x=op y</code>, <code>x=y</code>, <code>goto L</code>, <code>if x relop y goto L</code></td></tr>
    <tr><td>表达式属性</td><td><code>E.name = newtemp()</code>，<code>E.code = E₂.code || E₃.code || ...</code>（<code>S→id=E</code> 无 <code>.name</code>）</td></tr>
    <tr><td><code>while</code> / <code>if</code></td><td><code>newlabel()</code>；假跳退出/跳 else，真体末尾务必跳回 <code>begin</code> 或跳过 <code>else</code> 到 <code>after</code></td></tr>
    <tr><td>32 位尺寸</td><td><code>int = 4B</code>，<code>char = 1B</code>，<code>ptr = 4B</code>，<code>arr[N] = N × base.size</code>，静态区 <code>offset</code> 编译期递增</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec13-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec10_Syntax_Directed_Translation.html">Lec10</a>–<a href="Lec12_Type_System_Part2.html">Lec12</a></strong>：以语义属性与翻译方案完成前端全部工作，生成线性化 3AC 与内存符号表。</li>
  <li><strong>闭环回扣 <a href="Lec01_Introduction.html">Lec01</a>（全课程总收官）</strong>：3AC 从这里送入机器无关优化阶段（常数折叠/复写传播）及目标代码生成，走完“前端词法 → 前端语法 → 前端语义/IR → 后端优化与生成”完整编译链路！</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 32</td><td>Cover / Outline / End of lecture 13</td><td>目标覆盖留痕。</td></tr>
    <tr><td>Slide 3–7</td><td>Intermediate Code / Three Address Code</td><td>对应 3.1–3.2 节：前端后端解耦、5 种 3AC 形式及表达式/赋值属性规则。</td></tr>
    <tr><td>Slide 8–21</td><td>Example <code>a=b+c*d</code></td><td>对应 3.2 节：图 13-1 完整树 + 13 步同步生成全轨迹。</td></tr>
    <tr><td>Slide 22–26</td><td>Control Sequence / While / If</td><td>对应 3.3 节：<code>while</code> 与 <code>if-then-else</code> 规则、图 13-2 CFG 与双实例代码。</td></tr>
    <tr><td>Slide 27–31</td><td>Variable Declaration &amp; Memory Layout</td><td>对应 3.4 节：图 13-3 内存分区、<code>P→{offset:=start} D</code> 翻译方案及 32 位尺寸分配表。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="lec13",
        badge="Lec13",
        short_title="中间代码生成（3AC）与内存偏移分配",
        full_title="Lecture 13 中间代码生成与代码优化衔接",
        source_desc="Lec13 Intermediate Code Generation  Code Optimization.pptx（共 32 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec13", "label": "Lec13 · Intermediate Code Gen", "count": 32}],
        prev_page=("Lec12_Type_System_Part2.html", "Lec12 类型系统 Part 2 & Ex 2"),
        next_page=None,
        out_path=OUT_ROOT / "Lec13_Intermediate_Code_Generation.html",
    )


if __name__ == "__main__":
    build_lec10()
    build_lec11()
    build_lec12()
    build_lec13()
    print("Batch 4 (Lec10-Lec13) built successfully.")
