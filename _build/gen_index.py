"""Generate index.html master catalog and course dependency map for COMP3173."""

from __future__ import annotations

from pathlib import Path
import sys

BUILD_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BUILD_DIR))

from template_shell import alert_box, km_flow, render_page, svg_figure

OUT_ROOT = BUILD_DIR.parent


def build_index() -> None:
    svg_pipeline = svg_figure(
        r"""
<defs>
  <marker id="arr_idx" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <path d="M0,0 L8,3 L0,6 z" fill="#475569"/>
  </marker>
</defs>
<!-- Row 1: Phase boxes -->
<rect x="20" y="20" width="130" height="60" rx="8" fill="#f1f5f9" stroke="#475569" stroke-width="2"/>
<text x="85" y="44" text-anchor="middle" font-size="12.5" font-weight="700">Lec01 总览与骨架</text>
<text x="85" y="64" text-anchor="middle" font-size="10.5" fill="#475569">6 大阶段 / 乔姆斯基</text>

<line x1="150" y1="50" x2="180" y2="50" stroke="#475569" stroke-width="1.8" marker-end="url(#arr_idx)"/>

<rect x="184" y="20" width="165" height="60" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="2"/>
<text x="266" y="43" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1d4ed8">Lec02–03 词法前端</text>
<text x="266" y="63" text-anchor="middle" font-size="10.5" fill="#1e40af">RE → ε-NFA → DFA → 最小化</text>

<line x1="349" y1="50" x2="379" y2="50" stroke="#475569" stroke-width="1.8" marker-end="url(#arr_idx)"/>

<rect x="383" y="20" width="175" height="60" rx="8" fill="#f3e8ff" stroke="#7c3aed" stroke-width="2"/>
<text x="470" y="43" text-anchor="middle" font-size="12.5" font-weight="700" fill="#6d28d9">Lec04–06 自顶向下</text>
<text x="470" y="63" text-anchor="middle" font-size="10.5" fill="#5b21b6">CFG/PDA → 消左递归 → LL(1)</text>

<line x1="558" y1="50" x2="588" y2="50" stroke="#475569" stroke-width="1.8" marker-end="url(#arr_idx)"/>

<rect x="592" y="20" width="150" height="60" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
<text x="667" y="43" text-anchor="middle" font-size="12.5" font-weight="700" fill="#b45309">Lec07–09 自底向上</text>
<text x="667" y="63" text-anchor="middle" font-size="10.5" fill="#92400e">LR(0)/SLR/LALR/LR(1)</text>

<!-- Down arrow to Semantic / IR -->
<path d="M667,80 L667,118 L430,118 L430,140" fill="none" stroke="#475569" stroke-width="1.8" marker-end="url(#arr_idx)"/>
<path d="M470,80 L470,118" fill="none" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="4 3"/>

<rect x="235" y="144" width="240" height="64" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
<text x="355" y="168" text-anchor="middle" font-size="12.5" font-weight="700" fill="#15803d">Lec10–12 语义分析与类型系统</text>
<text x="355" y="188" text-anchor="middle" font-size="10.5" fill="#166534">S/L-属性 SDD · AST · 类型推导 · Ex2 33 步</text>

<line x1="475" y1="176" x2="520" y2="176" stroke="#475569" stroke-width="1.8" marker-end="url(#arr_idx)"/>

<rect x="524" y="144" width="218" height="64" rx="8" fill="#fee2e2" stroke="#dc2626" stroke-width="2"/>
<text x="633" y="168" text-anchor="middle" font-size="12.5" font-weight="700" fill="#b91c1c">Lec13 中间代码与后端衔接</text>
<text x="633" y="188" text-anchor="middle" font-size="10.5" fill="#991b1b">3AC 五格式 · 控制流 · 静态偏移分配</text>

<!-- Feedback loop back to Lec01 optimization -->
<path d="M633,208 L633,234 L85,234 L85,84" fill="none" stroke="#0f766e" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#arr_idx)"/>
<text x="355" y="227" text-anchor="middle" font-size="11" font-weight="700" fill="#0f766e">生成出的 3AC 送入 Lec01 介绍的机器无关优化与目标代码生成，构成编译器完整闭环</text>
""",
        "图 0-1：COMP3173 编译原理全课程 13 讲知识依赖与编译器前后端流水线总图",
        width=760,
        height=252,
    )

    body = (
        r"""
<!-- ==================== MODULE 1: 使用说明与学习路线 ==================== -->
<h2 id="idx-guide">1. 全课程复习总览与使用指引</h2>
<p>本系列复习讲义严格对照 UIC <strong>COMP3173 Compiler Construction（编译原理）</strong> 全套 <strong>13 讲（共 14 份演示文稿，合计 435 页原版幻灯片）</strong> 与官方精讲/习题材料编写。每讲 HTML 均采用统一的 <strong>8 模块复习闭环</strong>（学习目标 → 前置衔接 → 原理/算法 7 步精讲 → 易错点诊断 → 标准作答步骤 → 题答分离自测 → 速查表 → 逐页覆盖核对）。</p>
""" + km_flow([
            ("第一步：查知识地图", "看清本讲属于词法/语法/语义哪一环"),
            ("第二步：精读原理与算法", "区分【构造阶段】与【使用阶段】"),
            ("第三步：分屏对照原版 PPT", "点击任意标题旁 📊 按钮直达对应页"),
            ("第四步：遮蔽答案手算自测", "做完练习再点展开核对与自检清单"),
            ("第五步：涂色标注重点", "右上角 🖍️ 重点自动保存在本地浏览器"),
        ]) + r"""

<h2 id="idx-map">2. 全课程依赖关系与流水线架构</h2>
""" + svg_pipeline + r"""

<h2 id="idx-catalog">3. Lecture 与输出 HTML 对应清单及前置知识（13 讲 · 435 页全覆盖）</h2>
<div class="table-wrap"><table>
  <thead><tr><th>讲次</th><th>复习页面链接</th><th>原始材料与精确页数</th><th>核心算法 / 知识点</th><th>前置依赖</th></tr></thead>
  <tbody>
    <tr><td><strong>Lec01</strong></td><td><a href="Lec01_Introduction.html">Lec01 编译器导论</a></td><td><code>Lec01 Introduction.pptx</code>（41p）</td><td>编译器 6 阶段、编译器 vs 解释器、交叉编译、3AC 局部优化、乔姆斯基谱系</td><td>课程起点</td></tr>
    <tr><td><strong>Lec02</strong></td><td><a href="Lec02_Regular_Expression.html">Lec02 正则表达式</a></td><td><code>Lec02 Lexical Analysis - Regular Expression.pptx</code>（33p）</td><td>Pattern/Lexeme/Token、最长匹配+优先规则、RE 定义与优先级、等价性、Pumping Lemma 前导/非正则判定</td><td><a href="Lec01_Introduction.html">Lec01</a></td></tr>
    <tr><td><strong>Lec03</strong></td><td><a href="Lec03_Finite_Automata.html">Lec03 有限自动机</a></td><td><code>Lec03 Lexical Analysis - Finite Automata.pptx</code>（40p）</td><td>NFA/DFA/ε-NFA、Thompson 构造、子集构造（ε-closure + move）、DFA 最小化等价划分（6态反例+4态正例）、Pumping Lemma 严格证明</td><td><a href="Lec02_Regular_Expression.html">Lec02</a></td></tr>
    <tr><td><strong>Lec04</strong></td><td><a href="Lec04_Context_Free_Grammar.html">Lec04 上下文无关文法与 PDA</a></td><td><code>Lec04 Syntax Analysis - Context-Free Grammar.pptx</code>（25p）</td><td>CFG 四元组、最左/最右推导、语法树 vs AST、二义性证明与消除（优先级/结合性/悬空 else）、NPDA 六元组与 <code>0011</code> 追踪</td><td><a href="Lec02_Regular_Expression.html">Lec02</a>–<a href="Lec03_Finite_Automata.html">Lec03</a></td></tr>
    <tr><td><strong>Lec05</strong></td><td><a href="Lec05_Top_Down_Parsing.html">Lec05 自顶向下分析</a></td><td><code>Lec05 Syntax Analysis - Top-Down Parsing.pptx</code>（29p）</td><td>回溯递归下降（<code>match_A</code>）、LL(k) 含义、左因子提取、直接/间接左递归消除、消除左递归对结合性与 AST 的影响</td><td><a href="Lec04_Context_Free_Grammar.html">Lec04</a></td></tr>
    <tr><td><strong>Lec06</strong></td><td><a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06 FIRST、FOLLOW 与 LL(1)</a></td><td><code>Lec06 Syntax Analysis - Nonrecursive Parser.pptx</code>（60p）</td><td>LL(1) 表驱动、NULLABLE/FIRST/FOLLOW 迭代算法、多可空串传播、SELECT 集、预测分析表与冲突、<code>(id+id)*id$</code> 24 步全迹</td><td><a href="Lec05_Top_Down_Parsing.html">Lec05</a></td></tr>
    <tr><td><strong>Lec07</strong></td><td><a href="Lec07_Bottom_Up_Parsing.html">Lec07 自底向上分析与 LR 运行</a></td><td><code>Lec07 ... Bottom-Up Parsing.pptx</code>（26p）+ 中文精讲补注</td><td>Shift/Reduce/Handle、逆向最右推导、<code>abbcbcde</code> 树生长、LR(k) 双栈配置、<code>ACTION/GOTO</code> 驱动 14 步与 <code>ε</code> 零弹栈归约</td><td><a href="Lec04_Context_Free_Grammar.html">Lec04</a>–<a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06</a></td></tr>
    <tr><td><strong>Lec08</strong></td><td><a href="Lec08_SLR_Parser_Construction.html">Lec08 SLR(1) 分析表构造</a></td><td><code>Lec08 ... SLR Parser Construction.pptx</code>（24p）</td><td>增广文法、LR(0) 内核/非内核/完成项、<code>CLOSURE/GOTO</code>、12 状态 DFA、SLR(1) 构表四规则与 <code>ε</code> 产生式实战</td><td><a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06</a>, <a href="Lec07_Bottom_Up_Parsing.html">Lec07</a></td></tr>
    <tr><td><strong>Lec09</strong></td><td><a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09 LR(0)、LR(1) 与 LALR(1)</a></td><td><code>Lec09 ... Other Bottom-Up Parsing.pptx</code>（11p）</td><td>LR(0) 无前瞻构表及正反例、指针文法 SLR 冲突（<code>ACTION[2,=]</code>）、LR(1) 精确前瞻 14 状态、LALR(1) 同心核合并与四家族对比</td><td><a href="Lec08_SLR_Parser_Construction.html">Lec08</a></td></tr>
    <tr><td><strong>Lec10</strong></td><td><a href="Lec10_Syntax_Directed_Translation.html">Lec10 语法制导翻译（SDD）</a></td><td><code>Lec10 ... Syntax-Directed Translation.pptx</code>（28p）</td><td>SDD/属性文法/翻译方案、综合/继承/固有属性、计算器、<code>int x,y,z</code> 符号表注入、<code>mknode/mkleaf</code> AST、<code>DFS(A)</code> 与 <code>S ⊆ L</code></td><td><a href="Lec07_Bottom_Up_Parsing.html">Lec07</a>–<a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a></td></tr>
    <tr><td><strong>Lec11</strong></td><td><a href="Lec11_Type_System_Part1.html">Lec11 类型系统 Part 1</a></td><td><code>Lec11 ... Type System Part 1.pptx</code>（29p）</td><td>动/静态类型检查与运行时极限（Null/越界）、8 类类型表达式、声明/指针/数组规则、<code>char *[100] x; *x[3]</code> 类型推导树</td><td><a href="Lec10_Syntax_Directed_Translation.html">Lec10</a></td></tr>
    <tr><td><strong>Lec12</strong></td><td><a href="Lec12_Type_System_Part2.html">Lec12 类型系统 Part 2 &amp; Ex2</a></td><td><code>Lec12 ... Part 2.pptx</code>（22p）+ <code>Type Checking Example 2.pptx</code>（35p）</td><td>布尔/关系式、<code>void</code> 与控制流语句、函数作用域（<code>addtype</code>→Body→箭头类型→<code>removetype</code>）、Modus Ponens、Ex2 33 步全迹</td><td><a href="Lec11_Type_System_Part1.html">Lec11</a></td></tr>
    <tr><td><strong>Lec13</strong></td><td><a href="Lec13_Intermediate_Code_Generation.html">Lec13 中间代码生成与内存分配</a></td><td><code>Lec13 Intermediate Code Generation ...pptx</code>（32p）</td><td>3AC 5 格式、<code>E.name/E.code</code> 13 步轨迹（<code>a=b+c*d</code>）、<code>while/if</code> 控制流 CFG、静态/动态区布局、32 位字节偏移 Translation Scheme</td><td><a href="Lec01_Introduction.html">Lec01</a>, <a href="Lec10_Syntax_Directed_Translation.html">Lec10</a>–<a href="Lec12_Type_System_Part2.html">Lec12</a></td></tr>
  </tbody>
</table></div>

<h2 id="idx-cards">4. 快速卡片导航</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(265px,1fr));gap:14px;margin:18px 0">
  <a class="concept-card" href="Lec01_Introduction.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec01 · 编译器导论与总览</strong><br/><span style="font-size:12.5px;color:var(--text-2)">6 阶段流水线、T 图交叉编译、IR 优化样例与乔姆斯基文法四层级。</span></a>
  <a class="concept-card" href="Lec02_Regular_Expression.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec02 · 词法分析：正则表达式</strong><br/><span style="font-size:12.5px;color:var(--text-2)">Token 三元组、最长匹配/优先原则、RE 运算符优先级、代数恒等式。</span></a>
  <a class="concept-card" href="Lec03_Finite_Automata.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec03 · 有限自动机与 Pumping Lemma</strong><br/><span style="font-size:12.5px;color:var(--text-2)">Thompson 构造、子集构造、DFA 最小化等价划分与非正则严谨反证。</span></a>
  <a class="concept-card" href="Lec04_Context_Free_Grammar.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec04 · 上下文无关文法与 PDA</strong><br/><span style="font-size:12.5px;color:var(--text-2)">最左/最右推导、Parse Tree vs AST、二义性拆分改造及 NPDA 栈轨迹。</span></a>
  <a class="concept-card" href="Lec05_Top_Down_Parsing.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec05 · 自顶向下分析</strong><br/><span style="font-size:12.5px;color:var(--text-2)">回溯 DFS 缺陷、LL(k) 预测、提左因子与直接/间接左递归消除全解析。</span></a>
  <a class="concept-card" href="Lec06_Nonrecursive_Predictive_Parser.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec06 · FIRST、FOLLOW 与 LL(1)</strong><br/><span style="font-size:12.5px;color:var(--text-2)">非递归栈驱动、迭代求集、多可空串传播、SELECT 集与 24 步完整轨迹。</span></a>
  <a class="concept-card" href="Lec07_Bottom_Up_Parsing.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec07 · 自底向上分析与 LR 运行</strong><br/><span style="font-size:12.5px;color:var(--text-2)">Handle、逆向最右推导、LR 双栈驱动 14 步与 ε 零弹栈归约机制。</span></a>
  <a class="concept-card" href="Lec08_SLR_Parser_Construction.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec08 · SLR(1) 分析表构造</strong><br/><span style="font-size:12.5px;color:var(--text-2)">增广文法、CLOSURE/GOTO、12 状态 DFA 全边图与 FOLLOW 归约精髓。</span></a>
  <a class="concept-card" href="Lec09_Other_Bottom_Up_Parsing.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec09 · LR(0)、SLR 冲突、LR(1) 与 LALR</strong><br/><span style="font-size:12.5px;color:var(--text-2)">LR(0) 正反例、指针 S-R 冲突、14 状态 LR(1) 精确解围与 LALR 合并。</span></a>
  <a class="concept-card" href="Lec10_Syntax_Directed_Translation.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec10 · 语法制导翻译（SDD &amp; AST）</strong><br/><span style="font-size:12.5px;color:var(--text-2)">综合 vs 继承属性、int x,y,z 符号表注入、mknode/mkleaf 与 L-属性。</span></a>
  <a class="concept-card" href="Lec11_Type_System_Part1.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec11 · 类型系统 Part 1</strong><br/><span style="font-size:12.5px;color:var(--text-2)">8 种类型表达式、指针与数组规则、char*[100] x 与 *x[3] 树推导。</span></a>
  <a class="concept-card" href="Lec12_Type_System_Part2.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec12 · 类型系统 Part 2 &amp; Ex2</strong><br/><span style="font-size:12.5px;color:var(--text-2)">布尔、void 语句、函数形参作用域生灭、Modus Ponens 与 33 步动画全解。</span></a>
  <a class="concept-card" href="Lec13_Intermediate_Code_Generation.html" style="display:block;text-decoration:none;color:inherit"><strong>Lec13 · 中间代码生成（3AC）与内存偏移</strong><br/><span style="font-size:12.5px;color:var(--text-2)">5 类 3AC 指令、a=b+c*d 13 步生成、while/if CFG 及 32 位内存偏移分配。</span></a>
</div>

<h2 id="idx-errata">5. 全课程约定说明与原版 PPT 已核实勘误总览</h2>
""" + alert_box("info", "课程核心符号统一约定", r"""
<ul>
  <li><strong>输入结束符</strong>：统一使用 <strong><code>$</code></strong> 标记输入 token 流末尾（增广文法接受条件均为 <code>ACTION[s, $] = acc</code>）。</li>
  <li><strong>分析栈方向</strong>：LL(1) 栈底在左（<code>$</code>）、栈顶在右（与 <code>Lec06</code> 同步）；LR 双栈栈底 <code>0</code> 在左、当前栈顶状态在右。</li>
  <li><strong>可空性判断</strong>：按 <code>Lec06</code> 原片直接把 <code>ε ∈ FIRST(X)</code> 视为可空标志，并在多符号串计算时逐个穿透检查。</li>
</ul>
""") + r"""
<div class="table-wrap"><table>
  <thead><tr><th>出处位置</th><th>原课件笔误或差异内容</th><th>已核实修正 / 处理说明（详见各讲警告框）</th></tr></thead>
  <tbody>
    <tr><td><a href="Lec02_Regular_Expression.html">Lec02</a> Slide 24</td><td>例图表达式写成 <code>a | b</code> 但文字演示展开倾向歧义</td><td>已在 Lec02 核实原片图像与匹配示例，分别标注语言集。</td></tr>
    <tr><td><a href="Lec03_Finite_Automata.html">Lec03</a> Slide 26 / 31</td><td>Slide 26 漏连/标错起点 <code>q₀</code> 与 <code>C</code>；Slide 31 6 状态最小化缺少中间等价说明</td><td>在 Lec03 中重绘等价 DFA 并用程序验证给出 3 划分全表。</td></tr>
    <tr><td><a href="Lec04_Context_Free_Grammar.html">Lec04</a> Slide 18 / 22</td><td>Slide 18 示例串漏写条件匹配细节；Slide 22 NPDA 把终止集 <code>F</code> 印作小写 <code>f</code></td><td>在 Lec04 修正记号并补全悬空 else 两棵对比语法树。</td></tr>
    <tr><td><a href="Lec05_Top_Down_Parsing.html">Lec05</a> Slide 21–23, 28</td><td>Slide 21 多分号 <code>A→id;</code>；Slide 22 写成 <code>⇒*</code>（应 <code>⇒+</code>）；Slide 23 说明缺 <code>ε</code> 后果；Slide 28 措辞歧义</td><td>已在 Lec05 第 3 章逐条澄清（预测递归下降仍需 1 个 lookahead）。</td></tr>
    <tr><td><a href="Lec06_Nonrecursive_Predictive_Parser.html">Lec06</a> Slide 6 / 40 / 51</td><td>Slide 6 写 <code>id+id*id</code>，Slide 7–30 实际跑的是 <code>(id+id)*id$</code>；Slide 40 FOLLOW 措辞混入终结符；Slide 51 表格 <code>M[E',+]</code></td><td>在 Lec06 用 <code>algo_verifier</code> 同时给出 24 步与 17 步两条完整轨迹。</td></tr>
    <tr><td><a href="Lec08_SLR_Parser_Construction.html">Lec08</a> Slide 13</td><td>公式编辑器漏掉 <code>F → •(E)</code> 外围括号</td><td>在本讲与 DFA 图中统一采用正确产生式 <code>F → •(E)</code>。</td></tr>
    <tr><td><a href="Lec10_Syntax_Directed_Translation.html">Lec10</a> Slide 21 / 28</td><td>Slide 21 错写 <code>T.intype</code> 与 <code>E₁.nprt</code>；Slide 28 末页误印 <code>End of lecture 9</code></td><td>在 Lec10 警告框明确列出正确属性名 <code>.nptr</code> 与讲次纠偏。</td></tr>
    <tr><td><a href="Lec11_Type_System_Part1.html">Lec11</a> Slide 28</td><td><code>char *[100] x; *x[3];</code> 末尾多一个分号（规则为 <code>P→D;E</code>）</td><td>说明剥离末分号解析，并对比 <code>(*x)[3]</code> 的 <code>type_error</code>。</td></tr>
    <tr><td><a href="Lec12_Type_System_Part2.html">Lec12</a> S5,14,20 &amp; Ex2 S1</td><td>关系式错印重复下标 <code>E₂ relat_op E₂</code>（Slide 7 正确为 <code>E₃</code>）；Ex2 红状态号仅为示意，且动画 <code>addtype/remove</code> 实际发生在 Step 12/20</td><td>在 Lec12 全部对照说明，挂载双课件 57 页随时点阅核对。</td></tr>
  </tbody>
</table></div>
"""
    )

    render_page(
        page_id="index",
        badge="总目录",
        short_title="全课程知识图谱与复习总览",
        full_title="COMP3173 编译原理全课程复习总目录",
        source_desc="覆盖 Lec01–Lec13 及配套 Type Checking Ex2（合计 435 页原版幻灯片）",
        body_html=body,
        ppt_decks=[],
        prev_page=None,
        next_page=("Lec01_Introduction.html", "Lec01 编译器导论"),
        out_path=OUT_ROOT / "index.html",
    )


if __name__ == "__main__":
    build_index()
    print("index.html built successfully.")
