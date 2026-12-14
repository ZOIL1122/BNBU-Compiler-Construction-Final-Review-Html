# -*- coding: utf-8 -*-
"""
第一批讲义生成器：Lec01 (编译器概论), Lec02 (正则表达式), Lec03 (有限自动机)
严格遵循：8 大复习闭环模块、7 步概念讲解法、7 要素算法全过程、中英双语重点、原片逐页覆盖。
"""

from __future__ import annotations
from pathlib import Path
import sys

BUILD_DIR = Path(__file__).resolve().parent
OUT_ROOT = BUILD_DIR.parent
sys.path.insert(0, str(BUILD_DIR))

from template_shell import (
    render_page, tex_inline, tex_display, alert_box, code_block,
    ppt_btn, km_flow, answer_details, svg_figure
)


# ==============================================================================
# LEC 01: Introduction
# ==============================================================================

def build_lec01() -> None:
    svg_pipeline = svg_figure(
        """
        <defs>
          <marker id="arr1" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="#1d4ed8"/>
          </marker>
        </defs>
        <rect x="12" y="18" width="446" height="170" rx="10" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5"/>
        <text x="24" y="38" font-size="12" font-weight="bold" fill="#1e40af">Front End 前端（面向源语言，机器无关）</text>
        <rect x="24" y="54" width="112" height="54" rx="8" fill="#fff" stroke="#2563eb"/>
        <text x="80" y="77" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#0f172a">词法分析 Lexer</text>
        <text x="80" y="95" text-anchor="middle" font-size="10.5" fill="#475569">字符流 → Token流</text>
        <line x1="136" y1="81" x2="176" y2="81" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr1)"/>
        <rect x="178" y="54" width="118" height="54" rx="8" fill="#fff" stroke="#2563eb"/>
        <text x="237" y="77" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#0f172a">语法分析 Parser</text>
        <text x="237" y="95" text-anchor="middle" font-size="10.5" fill="#475569">Token流 → Parse Tree</text>
        <line x1="296" y1="81" x2="334" y2="81" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr1)"/>
        <rect x="336" y="54" width="110" height="54" rx="8" fill="#fff" stroke="#2563eb"/>
        <text x="391" y="77" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#0f172a">语义分析</text>
        <text x="391" y="95" text-anchor="middle" font-size="10.5" fill="#475569">类型检查 / 符号表</text>

        <rect x="472" y="18" width="134" height="170" rx="10" fill="#f5f3ff" stroke="#c4b5fd" stroke-width="1.5"/>
        <text x="539" y="38" text-anchor="middle" font-size="12" font-weight="bold" fill="#5b21b6">IR 接口</text>
        <rect x="484" y="54" width="110" height="54" rx="8" fill="#fff" stroke="#7c3aed"/>
        <text x="539" y="77" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#0f172a">中间代码生成</text>
        <text x="539" y="95" text-anchor="middle" font-size="10.5" fill="#475569">3AC / SSA</text>
        <line x1="446" y1="81" x2="482" y2="81" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr1)"/>

        <rect x="620" y="18" width="188" height="170" rx="10" fill="#f0fdf4" stroke="#86efac" stroke-width="1.5"/>
        <text x="714" y="38" text-anchor="middle" font-size="12" font-weight="bold" fill="#166534">Back End 后端（面向目标机）</text>
        <rect x="634" y="54" width="76" height="54" rx="8" fill="#fff" stroke="#16a34a"/>
        <text x="672" y="77" text-anchor="middle" font-size="12" font-weight="bold" fill="#0f172a">代码优化</text>
        <text x="672" y="95" text-anchor="middle" font-size="10" fill="#475569">更快/更小</text>
        <line x1="594" y1="81" x2="632" y2="81" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr1)"/>
        <line x1="710" y1="81" x2="726" y2="81" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr1)"/>
        <rect x="728" y="54" width="68" height="54" rx="8" fill="#fff" stroke="#16a34a"/>
        <text x="762" y="77" text-anchor="middle" font-size="12" font-weight="bold" fill="#0f172a">目标生成</text>
        <text x="762" y="95" text-anchor="middle" font-size="9.5" fill="#475569">汇编/机器码</text>

        <rect x="24" y="132" width="772" height="44" rx="8" fill="#fffbeb" stroke="#fcd34d" stroke-width="1.4"/>
        <text x="410" y="152" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#92400e">贯穿全程的两大共享模块：Symbol Table Manager（符号表管理器） &amp; Error Handler（错误处理程序）</text>
        <text x="410" y="168" text-anchor="middle" font-size="11" fill="#78350f">外围工具链（如 C）：Source (.c) → Preprocessor（宏与头文件展开）→ Compiler → Assembler（可重定位目标码 .o）→ Linker（链接库与地址重定位）→ 可执行文件</text>
        """,
        caption="图 1-1：编译器前后端六阶段流水线、共享模块与 C 工具链全景（对应 Lec01 Slide 12–13, 28, 34, 39–40）",
        width=820, height=205
    )

    svg_trees = svg_figure(
        """
        <rect x="10" y="10" width="365" height="225" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
        <text x="192" y="30" text-anchor="middle" font-size="13" font-weight="bold" fill="#1e40af">Parse Tree 语法分析树（保留非终结符）</text>
        <circle cx="192" cy="58" r="18" fill="#dbeafe" stroke="#2563eb"/><text x="192" y="62" text-anchor="middle" font-size="11" font-weight="bold">&lt;assign&gt;</text>
        <line x1="176" y1="70" x2="72" y2="108" stroke="#64748b"/><line x1="184" y1="74" x2="132" y2="108" stroke="#64748b"/>
        <line x1="200" y1="74" x2="242" y2="108" stroke="#64748b"/><line x1="208" y1="70" x2="312" y2="108" stroke="#64748b"/>
        <rect x="42" y="108" width="60" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="72" y="124" text-anchor="middle" font-size="11">id (num)</text>
        <rect x="118" y="108" width="28" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="132" y="124" text-anchor="middle" font-size="12">=</text>
        <circle cx="242" cy="120" r="16" fill="#dbeafe" stroke="#2563eb"/><text x="242" y="124" text-anchor="middle" font-size="11" font-weight="bold">&lt;AE&gt;</text>
        <rect x="298" y="108" width="28" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="312" y="124" text-anchor="middle" font-size="12">;</text>
        <line x1="230" y1="132" x2="188" y2="164" stroke="#64748b"/><line x1="242" y1="136" x2="242" y2="164" stroke="#64748b"/><line x1="254" y1="132" x2="296" y2="164" stroke="#64748b"/>
        <circle cx="188" cy="178" r="14" fill="#dbeafe" stroke="#2563eb"/><text x="188" y="182" text-anchor="middle" font-size="11">&lt;AE&gt;</text>
        <rect x="230" y="166" width="24" height="24" rx="5" fill="#fff" stroke="#475569"/><text x="242" y="182" text-anchor="middle" font-size="12">+</text>
        <circle cx="296" cy="178" r="14" fill="#dbeafe" stroke="#2563eb"/><text x="296" y="182" text-anchor="middle" font-size="11">&lt;AE&gt;</text>
        <line x1="188" y1="192" x2="188" y2="206" stroke="#64748b"/><line x1="296" y1="192" x2="296" y2="206" stroke="#64748b"/>
        <text x="188" y="220" text-anchor="middle" font-size="11" fill="#0f172a">int_literal(1)</text>
        <text x="296" y="220" text-anchor="middle" font-size="11" fill="#0f172a">int_literal(23)</text>

        <rect x="395" y="10" width="355" height="225" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
        <text x="572" y="30" text-anchor="middle" font-size="13" font-weight="bold" fill="#15803d">Syntax Tree (AST) 抽象语法树（运算符作父节点）</text>
        <circle cx="572" cy="68" r="18" fill="#dcfce7" stroke="#16a34a"/><text x="572" y="73" text-anchor="middle" font-size="14" font-weight="bold">=</text>
        <line x1="558" y1="80" x2="485" y2="125" stroke="#64748b"/><line x1="586" y1="80" x2="650" y2="125" stroke="#64748b"/>
        <rect x="445" y="125" width="80" height="28" rx="6" fill="#fff" stroke="#16a34a"/><text x="485" y="143" text-anchor="middle" font-size="11.5">id (num)</text>
        <circle cx="650" cy="139" r="18" fill="#dcfce7" stroke="#16a34a"/><text x="650" y="144" text-anchor="middle" font-size="14" font-weight="bold">+</text>
        <line x1="636" y1="152" x2="592" y2="195" stroke="#64748b"/><line x1="664" y1="152" x2="704" y2="195" stroke="#64748b"/>
        <rect x="546" y="195" width="88" height="26" rx="6" fill="#fff" stroke="#16a34a"/><text x="590" y="212" text-anchor="middle" font-size="11">int_literal(1)</text>
        <rect x="658" y="195" width="88" height="26" rx="6" fill="#fff" stroke="#16a34a"/><text x="702" y="212" text-anchor="middle" font-size="11">int_literal(23)</text>
        """,
        caption="图 1-2：num = 1 + 23; 的语法分析树（左）与抽象语法树（右）对比（对应 Lec01 Slide 18–19）",
        width=760, height=245
    )

    body = f"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h1>Lecture 01 · 编译器概论与工作阶段（Introduction）</h1>
<p><span class="source-tag">来源：Lec01 Introduction.pptx（第 1–41 张幻灯片）</span> <span class="supp-tag">含 Assignment 1 Q1 错误分类补充例题</span></p>

<h2 id="lec01-goals">1. 学习目标</h2>
<ul>
  <li>能够用准确的中英文定义<strong>编译器（Compiler）</strong>与<strong>语义等价（Semantic Equivalence）</strong>，并辨析编译与解释、前置预处理/汇编/链接的边界。</li>
  <li>能够按输入、职责与输出完整串起编译器<strong>前端（Front End）</strong>、<strong>中间代码生成器（Intermediate Code Generator）</strong>与<strong>后端（Back End）</strong>六阶段，并手算给出简单表达式在各阶段的表示形式。</li>
  <li>能够将程序中的常见错误准确归类为<strong>词法错误（Lexical Error）</strong>、<strong>语法错误（Syntax Error）</strong>或<strong>语义错误（Semantic Error）</strong>，并说明判定依据。</li>
  <li>能够解释后端代码生成三大核心问题（指令选择、指令调度、寄存器分配）的目标与权衡。</li>
</ul>
{km_flow([
    ("源程序字符流", "Source Program"),
    ("词法分析 Lexer", "切分 lexeme，输出 token"),
    ("语法分析 Parser", "构建 Parse Tree / AST"),
    ("语义分析", "类型检查、符号表、显式转换"),
    ("中间代码 & 优化", "3AC 生成与等价提速"),
    ("后端代码生成", "指令选择 / 调度 / 寄存器分配")
])}

<!-- ==================== MODULE 2: 前置知识 ==================== -->
<h2 id="lec01-prereq">2. 前置知识与背景说明</h2>
<p>本讲为 COMP3173 课程第 1 讲，无需前序课程讲义。只需具备以下基础编程与离散数学直觉：</p>
<ul>
  <li>熟悉 C 语言基础语法（变量声明、赋值、算术表达式、<code>float</code> 到 <code>int</code> 的类型转换）。</li>
  <li>了解基本的树结构与表达式树（Expression Tree）概念，知道计算机 CPU 通过寄存器和指令流水线执行汇编指令。</li>
  <li><strong>行政与背景页留痕（Slide 1–7, 41）</strong>：原片第 3–6 页包含课程联系信息、评分构成（Assignment 20%、Project 40%、Final Exam 40% 及最低期末分限制）、学术诚信与 LLM 使用准则（视为 24 小时教师，可问原理不可代写），第 7 页列出参考教材《龙书》(Dragon Book) 与《虎书》(Tiger Book)，属于课程管理信息，不构成知识考点。</li>
</ul>

<!-- ==================== MODULE 3: 主体讲解 ==================== -->
<h2 id="lec01-body">3. 主体精讲</h2>

<h3 id="lec01-def">3.1 编译器的定义与核心任务（Slide 8–12） {ppt_btn("Lec01", 10)}</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：高级语言（如 C、Java）适合人类编写与维护，但微处理器只能执行低级机器指令。如何把源语言（Source Language）程序自动转换为另一种语言，且保证运行行为完全一致？</p>
  <p><strong>2. 直觉理解</strong>：编译器就像一位精通两种语言的技术翻译：它不能只按词典逐字替换单词（否则无法处理语序、类型和运算优先级），必须先<strong>读懂原意（分析 Front End）</strong>，再<strong>用目标语言地道地重写（综合 Back End）</strong>。</p>
  <p><strong>3. 正式定义（Formal Definition）</strong>：A <strong>compiler</strong> is a program that reads a program written in one programming language (the <em>source language</em>) and translates it into an <strong>equivalent</strong> program in another programming language (the <em>target language</em>).</p>
  <ul>
    <li><strong>等价（Equivalent）</strong>：指目标程序执行与源程序<strong>完全相同的事情（语义相同）</strong>，而非字面相似。例如把 <code>x = 2 + 3</code> 翻译成 <code>x = 5</code> 保持了含义；翻成 <code>x = 6</code> 即使语法合法也是错误编译。</li>
    <li><strong>目标语言的范围（Slide 10）</strong>：不限于机器码，还可以是 C/C++/Java 等高级语言、汇编语言，或打印机使用的领域专用语言（如 PostScript）。</li>
    <li><strong>错误检测职责（Slide 11）</strong>：若源程序有错，编译器必须尽可能检测并报告错误，而不能静默产出错误程序。</li>
  </ul>
  <p><strong>4. 边界与辨析——编译器（Compiler） vs 解释器（Interpreter）（Slide 22）</strong>：编译器先把整份程序翻译成目标程序后再运行；解释器（如 Python、浏览器 JS 引擎）则直接按源程序逐句执行操作，不产出独立的目标程序文件。现代语言运行环境常同时结合编译与解释（如字节码+JIT），不可武断地认为某门语言只能编译或只能解释。</p>
</div>
{svg_pipeline}

<h3 id="lec01-frontend">3.2 前端三大分析阶段与三类错误诊断（Slide 13–22） {ppt_btn("Lec01", 14)}</h3>
<p>前端（<strong>Front End / Source Code Analysis</strong>）只关心源语言规则，与目标 CPU 无关，分为依次协作的三步：</p>

<h4>① 词法分析（Lexical Analysis）——由 Lexer / Scanner 完成（Slide 14–16）</h4>
<ul>
  <li><strong>要解决的问题</strong>：源程序本质上是一长串字符（character stream）。若直接按单字符做语法分析，规则会爆炸。因此需要先把字符流切成“单词”。</li>
  <li><strong>核心概念</strong>：
    <ul>
      <li><strong>词素（Lexeme）</strong>：源程序中切分出的最小有意义字符序列（如 <code>num</code>、<code>23</code>、<code>=</code>）。</li>
      <li><strong>词法单元 / 记号（Token）</strong>：词素的类别名称，常见 6 类：<code>identifier</code>（用户定义变量/函数名）、<code>keyword</code>（语言保留字如 <code>if</code>）、<code>separator</code>（分隔符如 <code>{{}}</code>）、<code>operator</code>（运算符如 <code>+</code>）、<code>literal</code>（字面量如 <code>true</code>, <code>123</code>）、<code>comment</code>（注释）。</li>
      <li>词法分析器通常跳过空白字符（spaces）和注释，并将标识符登记入符号表，底层用<strong>正则表达式（Regular Expression）</strong>实现（详见 <a href="Lec02_Regular_Expression.html">Lec02</a>、<a href="Lec03_Finite_Automata.html">Lec03</a>）。</li>
    </ul>
  </li>
  <li><strong>Slide 15 原例核算 <code>num=1+23;</code></strong>：共 <strong>9 个字符</strong>（<code>n,u,m,=,1,+,2,3,;</code>），切分为 <strong>6 个 lexeme</strong>，对应 <strong>5 种不同 token</strong>（<code>1</code> 与 <code>23</code> 同属 <code>int_literal</code>）：
    <code>num → identifier</code>，<code>= → ass_opt</code>，<code>1 → int_literal</code>，<code>+ → plus_opt</code>，<code>23 → int_literal</code>，<code>; → semicolon</code>。
  </li>
</ul>

<h4>② 语法分析（Syntax Analysis）——由 Parser 完成（Slide 17–19）</h4>
<ul>
  <li><strong>要解决的问题</strong>：单词拼写都对，但排列顺序合法吗？例如 <code>int x 5=;</code> 每个词法单元都合法，却不符合语句结构。</li>
  <li><strong>工作原理</strong>：依据<strong>上下文无关文法（CFG）</strong>将 token 流组织成嵌套的层次结构，输出<strong>语法分析树（Parse Tree）</strong>。</li>
  <li><strong>Parse Tree vs Syntax Tree（AST，抽象语法树）</strong>：在 Parse Tree 中，<strong>内部节点（internal vertices）是非终结符（non-terminals）</strong>，<strong>叶节点（leaves）是终结符（terminals / tokens）</strong>。当树过于庞大时，去掉冗余中间非终结符节点、让运算符直接充当父节点，即得到精简的 <strong>Syntax Tree（AST）</strong>（类似离散数学中的表达式树）。</li>
</ul>
{svg_trees}

<h4>③ 语义分析（Semantic Analysis）与三大错误分类（Slide 20–21）</h4>
<p>语义分析以语法树为输入，检查程序“是否有意义”（检查未定义变量、未初始化变量、重复声明、运算与函数参数类型是否匹配），并在必要时插入<strong>隐式类型转换</strong>（如 C 中 <code>float x = 3.5; int y = x;</code> 会在赋值前插入类型转换）。</p>
<div class="table-wrap"><table>
  <thead><tr><th>示例代码（Slide 21）</th><th>错误类别（Error Type）</th><th>判定依据（判断边界）</th></tr></thead>
  <tbody>
    <tr><td><code>int 2esd=5;</code></td><td><strong>Lexical error（词法错误）</strong></td><td>字符序列 <code>2esd</code> 以数字开头且后接字母，既不是合法数字字面量也不是合法标识符，<strong>无法构成任何 token</strong>。</td></tr>
    <tr><td><code>int x 5;</code> / <code>int x 5=;</code></td><td><strong>Syntax error（语法错误）</strong></td><td>每个单词本身都合法（<code>int</code>, <code>x</code>, <code>5</code>, <code>=</code>, <code>;</code> 都是合法 token），但<strong>token 排列顺序违反文法规则</strong>。</td></tr>
    <tr><td><code>int x="Hello";</code></td><td><strong>Semantic error（语义错误）</strong></td><td>词法、语法均完全合法（<code>类型 id = 字面量;</code>），但<strong>类型不相容</strong>（将字符串赋给整型变量）。</td></tr>
    <tr><td><code>int x=5; int x=3;</code></td><td><strong>Semantic error（语义错误）</strong></td><td>两条语句各自的词法语法都合法，但<strong>同一作用域内重复声明（Multiple declaration）</strong>违反语义规则。</td></tr>
  </tbody>
</table></div>

{alert_box("tip", "【补充讲解】源代码分析的其他应用 & Assignment 1 Q1 同型错误分层实战", '''
<p>Slide 22 指出源代码分析不止用于编译器，还广泛用于：<strong>结构编辑器（Structure Editors）</strong>（语法高亮、括号匹配跳转）、<strong>代码格式化器（Pretty Printers）</strong>（缩进与排版）、<strong>静态检查器（Static Checkers）</strong>（不运行代码直接排查 Bug）和<strong>解释器（Interpreters）</strong>。</p>
<p><strong>实战判别法（源自 <code>COMP3173 26F Assignment 1.pdf</code> Q1）</strong>：排查一段 C 代码（如 <code>bool Even = 0; int 0dd = 1; if Even ...</code>）中的所有错误时，必须<strong>严格按前端流水线顺序逐层过筛</strong>：</p>
<ol>
  <li><strong>第一层查词法</strong>：看有没有拼不进任何 token 的非法记号（如 <code>0dd</code> 数字开头接字母 → Lexical error）。</li>
  <li><strong>第二层查语法</strong>：把合法 token 串代入 C 文法（如 <code>if Even</code> 缺括号 <code>(...)</code>，或内层 <code>if</code> 后缺 <code>{{</code> 导致多出一个 <code>}}</code> → Syntax error）。</li>
  <li><strong>第三层查语义</strong>：语法能成树之后，查未声明类型/变量（如标准 C 未引入 <code>&lt;stdbool.h&gt;</code> 时 <code>bool</code> 未定义）、类型冲突、作用域越界（<code>if</code> 块内声明的 <code>a</code> 在悬空/外层不匹配等）→ Semantic error。</li>
</ol>
''')}

<h3 id="lec01-ir-backend">3.3 中间代码生成与后端综合（Slide 23–33） {ppt_btn("Lec01", 23)}</h3>
<p><strong>1. 中间代码（Intermediate Representation, IR）的价值（Slide 23–25）</strong>：语法树太高层，直接翻成各种 CPU 汇编不仅困难，还会导致 <em>M</em> 种源语言 × <em>N</em> 种目标机需要写 <em>M × N</em> 个编译器。引入统一的 IR 接口后，只需写 <em>M</em> 个前端 + <em>N</em> 个后端（即 <em>M + N</em>，如 GCC 支持多语言多平台）。</p>
<ul>
  <li><strong>优良 IR 的三个标准</strong>：易于从带类型语法树生成、易于翻译为目标语言、语义清晰简单便于优化。</li>
  <li><strong>常见 IR 形式</strong>：工业界常用<strong>静态单赋值（SSA, Static Single Assignment）</strong>；本课程重点学习<strong>三地址码（Three-Address Code, 3AC）</strong>。</li>
  <li><strong>三地址码定义（Slide 26–27）</strong>：每条指令<strong>至多包含 3 个变量（地址）和至多 1 个运算符</strong>。生成 3AC 只需做两件事：① 决定运算发生顺序（如先乘后加）；② 为中间结果生成临时变量名（<code>temp1</code>, <code>temp2</code>...）。</li>
  <li><strong>边界提醒（Slide 27）</strong>：若目标语言是另一种高级语言，通常由语法树直接翻译，无需经低级 IR 与汇编后端。</li>
</ul>

<p><strong>2. 后端综合（Synthesis / Back End）（Slide 28–33）</strong>：包括<strong>代码优化（Code Optimization）</strong>与<strong>代码生成（Code Generation）</strong>。</p>
<ul>
  <li><strong>代码优化（Slide 29）</strong>：等价改写 IR 以提升性能（通常指运行更快 <em>faster</em>，嵌入式系统有时追求体积更小 <em>smaller</em>）。例如将常量类型转换与乘法合并为浮点立即数运算。</li>
  <li><strong>目标代码生成三大子问题（Slide 30–33）</strong>——均属于 <strong>NP-hard</strong> 优化问题，工程中使用启发式近似求解：
    <ol>
      <li><strong>指令选择（Instruction Selection）</strong>：同一语义有多条指令可选（如 <code>x * 2</code> vs <code>x + x</code> vs <code>x &lt;&lt; 1</code>），但复杂嵌套表达式中局部最快未必全局最优。</li>
      <li><strong>指令调度（Instruction Scheduling）</strong>：利用微处理器<strong>指令流水线（Pipelining）</strong>重排无数据依赖的指令以消除流水线停顿。例如 Slide 32 中 <code>MULI R1, R2; MULI R2, R5; MULI R3, R4</code> 在两级流水线（取指 Fetch / 执行 Execute）下，把独立的 <code>MULI R3, R4</code> 提前到中间，可消去对 <code>R2</code> 的等待，总周期从 <strong>5 个时钟周期缩短为 4 个</strong>！</li>
      <li><strong>寄存器分配（Register Allocation）</strong>：CPU 寄存器数量极少，需在“保留在寄存器供后续复用”与“溢出写回内存（spill）或丢弃重算”之间权衡。</li>
    </ol>
  </li>
</ul>

<h3 id="lec01-trace">3.4 共享模块与贯穿全流程完整例题（Slide 34–40） {ppt_btn("Lec01", 37)}</h3>
<ul>
  <li><strong>符号表管理器（Symbol Table Manager, Slide 35）</strong>：记录所有标识符的属性（类型 <code>type</code>、作用域 <code>scope</code>、行号 <code>line number</code>）。词法分析器发现标识符时插入表项，后续语义阶段填充/查询类型，后端据此确定栈帧内存大小。</li>
  <li><strong>错误处理器（Error Handler, Slide 36）</strong>：使编译器在遇到第一个错误后能恢复现场继续扫描，一次编译尽可能找出所有错误。</li>
  <li><strong>C 语言完整工具链（Slide 39–40）</strong>：<code>带宏源码 → Preprocessor（宏替换与 #include 拷贝粘贴）→ 无宏源码 → Compiler → 汇编代码 → Assembler（生成可重定位目标文件 object files）→ Linker（链接库文件并修正内存地址为绝对地址）→ 可执行程序</code>。</li>
</ul>

<p><strong>贯穿全例追踪（Slide 37–38）：<code>position = initial + rate * 60;</code></strong>（假定三个变量均为浮点型 <code>float</code>）</p>
<div class="table-wrap"><table>
  <thead><tr><th>阶段</th><th>输入</th><th>处理动作</th><th>输出表示</th></tr></thead>
  <tbody>
    <tr><td>1. 词法分析</td><td>字符流 <code>position=initial+rate*60;</code></td><td>识别标识符与运算符，登记符号表</td><td>Token 流：<code>id1 = id2 + id3 * 60 ;</code></td></tr>
    <tr><td>2. 语法分析</td><td>Token 流</td><td>按运算符优先级（<code>*</code> 高于 <code>+</code>）建树</td><td>AST：<code>=</code> 为根，左子 <code>id1</code>，右子 <code>+</code>（下挂 <code>id2</code> 与 <code>*(id3, 60)</code>）</td></tr>
    <tr><td>3. 语义分析</td><td>AST + 符号表</td><td>查表发现 <code>id3</code> 为浮点而 <code>60</code> 为整型，插入显式类型转换</td><td>带类型标注的树：在 <code>60</code> 上方插入 <code>inttoreal(60)</code></td></tr>
    <tr><td>4. 中间代码生成</td><td>带类型标注的树</td><td>按树后序遍历生成临时变量与 3AC</td><td><code>temp1 = inttoreal(60)</code><br><code>temp2 = id3 * temp1</code><br><code>temp3 = id2 + temp2</code><br><code>id1 = temp3</code></td></tr>
    <tr><td>5. 代码优化</td><td>4 条 3AC</td><td>编译期常量折叠 <code>inttoreal(60) → 60.0</code> 并消去冗余赋值</td><td><code>temp1 = id3 * 60.0</code><br><code>id1 = id2 + temp1</code></td></tr>
    <tr><td>6. 目标代码生成</td><td>2 条优化 3AC</td><td>选取浮点指令并分配寄存器 <code>R1, R2</code></td><td><code>MOVF id3, R2</code><br><code>MULF #60.0, R2</code><br><code>MOVF id2, R1</code><br><code>ADDF R2, R1</code><br><code>MOVF R1, id1</code></td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec01-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>错把编译等价理解为“代码结构相同”</strong>
    <ul>
      <li><strong>错误表现</strong>：认为优化器把 <code>temp1 = inttoreal(60); temp2 = id3 * temp1</code> 改写成 <code>temp1 = id3 * 60.0</code> 改变了指令数就不等价。</li>
      <li><strong>正确依据</strong>：等价只要求目标程序在可观测行为（语义）上与源程序完全一致（Slide 10）。</li>
    </ul>
  </li>
  <li><strong>混淆词法错误、语法错误与语义错误</strong>
    <ul>
      <li><strong>错误表现</strong>：看到 <code>int x = "Hello";</code> 就说是语法错误，或者看到 <code>int 2esd = 5;</code> 也说是语法错误。</li>
      <li><strong>正确依据</strong>：按“先切词 → 再组句 → 后查意”判定：<code>2esd</code> 切不出合法 token 属<strong>词法错误</strong>；<code>int x 5;</code> token 合法但语序违法属<strong>语法错误</strong>；<code>int x = "Hello";</code> 语法成树但类型不合属<strong>语义错误</strong>（Slide 21）。</li>
    </ul>
  </li>
  <li><strong>误以为“阶段”等于“扫描文件遍数 (Passes)”</strong>
    <ul>
      <li><strong>错误表现</strong>：认为编译器必须把源码文件完整读一遍做完词法，再从头读一遍做语法。</li>
      <li><strong>正确依据</strong>：阶段（Phase）划分的是逻辑职责。实践中（如 Lec02 Slide 26 所示）语法分析器按需调用 <code>getNextToken()</code>，各阶段往往交织在一次或少数几遍（Pass）扫描中协同完成。</li>
    </ul>
  </li>
  <li><strong>忽略 <code>inttoreal</code> 隐式转换导致 3AC 漏步</strong>
    <ul>
      <li><strong>错误表现</strong>：在混合类型表达式 <code>rate * 60</code> 中直接生成 <code>temp1 = id3 * 60</code> 而跳过语义阶段的转换节点。</li>
      <li><strong>正确依据</strong>：未经优化前的中间代码忠实反映带类型标注的语义树，必须体现 <code>temp1 = inttoreal(60)</code>，常量折叠到 <code>60.0</code> 属于代码优化阶段的职责（Slide 37–38）。</li>
    </ul>
  </li>
</ol>

<!-- ==================== MODULE 5: 解题方法 ==================== -->
<h2 id="lec01-methods">5. 解题方法与标准作答步骤</h2>
<div class="concept-card">
  <h4>题型一：错误分类与排错题（Error Classification）</h4>
  <ol>
    <li><strong>逐行分词</strong>：遇到数字开头的标识符、未闭合字符、非法符号 → 判为 <code>Lexical error</code>。</li>
    <li><strong>检查结构</strong>：若所有词素都能对应合法 token，检查括号配对、缺少分号、运算符缺失/错位 → 判为 <code>Syntax error</code>。</li>
    <li><strong>核对语义</strong>：若语句结构合法，检查未声明、重复声明、赋值/运算/参数类型不匹配 → 判为 <code>Semantic error</code>。</li>
  </ol>
  <h4>题型二：贯穿多阶段翻译追踪题（Compilation Phases Trace）</h4>
  <ol>
    <li><strong>词法输出</strong>：按词素替换标识符为 <code>id1, id2, ...</code>，保留运算符、字面量与分号。</li>
    <li><strong>语法与语义树</strong>：先画按优先级分层的树，再检查符号表类型是否一致，不一致处补写转换节点（如 <code>inttoreal</code>）。</li>
    <li><strong>3AC 与优化</strong>：严格遵守“每行至多 1 个运算符、至多 3 个变量名”，先生成未优化 3AC，再做常量折叠与冗余临时变量消除。</li>
  </ol>
</div>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec01-quiz">6. 自测与练习（先独立作答，再展开答案）</h2>

<p><strong>练习 1（概念辨析）</strong>：编译器中的中间代码（IR）必须存在吗？如果某编译器把 Python 源码直接翻译成 Go 语言源码，是否一定需要三地址码和指令调度？为什么？</p>
{answer_details('''
<p><strong>参考答案</strong>：不一定需要三地址码与指令调度。</p>
<p><strong>依据（Lec01 Slide 27）</strong>：中间代码和后端优化/目标代码生成主要面向<strong>目标语言是低级语言（机器码或汇编）</strong>的场景；当目标语言是另一种高级语言（如源到源转译 Python → Go）时，编译器通常可以直接从带类型标注的语法树生成目标高级语言代码，寄存器分配与指令流水线调度交由目标语言后续的原生编译器完成。</p>
''')}

<p><strong>练习 2（错误诊断）</strong>：判断下列 4 段 C 代码各自触发哪一类编译错误（Lexical / Syntax / Semantic），并给出具体判断依据：<br/>
(a) <code>float 1st_val = 2.5;</code> &nbsp; (b) <code>int a = 3 + ;</code> &nbsp; (c) <code>int a = 3; float a = 4.0;</code> &nbsp; (d) <code>int x = 10; x = "ok";</code></p>
{answer_details('''
<ul>
  <li><strong>(a) Lexical error（词法错误）</strong>：<code>1st_val</code> 以数字开头且紧跟字母 <code>st_val</code>，既不是合法数字字面量也不是合法标识符，词法分析阶段即失败。</li>
  <li><strong>(b) Syntax error（语法错误）</strong>：<code>int</code>, <code>a</code>, <code>=</code>, <code>3</code>, <code>+</code>, <code>;</code> 都是合法 token，但二元运算符 <code>+</code> 后缺少右操作数直接遇到 <code>;</code>，违反语法规则。</li>
  <li><strong>(c) Semantic error（语义错误）</strong>：两条声明各自词法语法均合法，但在同一作用域内重复声明标识符 <code>a</code>（Multiple declaration）。</li>
  <li><strong>(d) Semantic error（语义错误）</strong>：<code>x = "ok";</code> 符合“标识符 = 字面量 ;”语法，但符号表中 <code>x</code> 为整型，不能接收字符串类型的值。</li>
</ul>
''')}

<p><strong>练习 3（手工计算：全流程追踪）</strong>：已知 <code>a</code> 为 <code>float</code> 型，<code>b, c</code> 为 <code>int</code> 型，写出语句 <code>a = b + c * 10;</code> 依次经过词法分析（用 <code>id1, id2, id3</code>）、语义标注树（写出关键类型转换）、未优化三地址码、优化后三地址码的完整结果。</p>
{answer_details('''
<ol>
  <li><strong>词法分析</strong>：<code>id1 = id2 + id3 * 10 ;</code>（共 8 个 token）。</li>
  <li><strong>语义分析</strong>：<code>c</code> 与 <code>10</code> 均为整型，乘法 <code>id3 * 10</code> 为整型；<code>b</code> 为整型，加法 <code>id2 + (id3 * 10)</code> 为整型；但赋值左侧 <code>a (id1)</code> 为 <code>float</code> 型，因此在赋值前插入 <code>inttoreal</code> 转换节点。</li>
  <li><strong>未优化 3AC</strong>：
    <pre>temp1 = id3 * 10
temp2 = id2 + temp1
temp3 = inttoreal(temp2)
id1 = temp3</pre>
  </li>
  <li><strong>优化后 3AC</strong>（合并冗余复制 <code>temp3</code> 到 <code>id1</code>）：
    <pre>temp1 = id3 * 10
temp2 = id2 + temp1
id1 = inttoreal(temp2)</pre>
  </li>
</ol>
<p><strong>检查点</strong>：每条 3AC 是否满足至多 1 个运算符、至多 3 个地址？乘法是否排在加法之前？类型转换是否发生在整数运算完成之后、赋值之前？全部符合。</p>
''')}

<p><strong>练习 4（解释原因）</strong>：说明为什么在两级流水线中，<code>MULI R1, R2; MULI R3, R4; MULI R2, R5</code> 比 <code>MULI R1, R2; MULI R2, R5; MULI R3, R4</code> 更快（结合 Slide 32 解释）。</p>
{answer_details('''
<p><strong>参考答案</strong>：第二条指令 <code>MULI R2, R5</code> 需要读取或修改第一条指令涉及的寄存器 <code>R2</code>，存在数据依赖（必须等第一条指令的 Execute 阶段完成后才能执行）。把与 <code>R1, R2</code> 无关的独立指令 <code>MULI R3, R4</code> 调度到中间执行，恰好填补了第一条指令执行期间的流水线空泡（气泡），使两级流水线连续吞吐，总执行周期由 5 个时钟周期降为 4 个。</p>
''')}

<p><strong>练习 5（工具链分工）</strong>：在 C 语言编译中，宏展开（<code>#define</code>）、生成可重定位目标文件（<code>.o</code>）、解析库函数绝对地址分别由哪三个外围组件完成？</p>
{answer_details('''
<ul>
  <li>宏展开与 <code>#include</code> 文件包含：<strong>Preprocessor（预处理器）</strong>（在编译器之前）。</li>
  <li>汇编代码转二进制机器指令（生成可重定位 <code>.o</code> 文件）：<strong>Assembler（汇编器）</strong>（在编译器之后）。</li>
  <li>合并库文件并将相对地址重定位为可执行文件中的绝对内存地址：<strong>Linker（链接器）</strong>。</li>
</ul>
''')}

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec01-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>核心概念</th><th>关键要点与必背英文</th></tr></thead>
  <tbody>
    <tr><td>Compiler 编译器</td><td>将 source program 翻译为 <strong>equivalent</strong>（等价语义）的 target program。</td></tr>
    <tr><td>Front End 前端</td><td>Lexical（字符→token）→ Syntax（token→parse tree）→ Semantic（符号表、类型检查与转换）。</td></tr>
    <tr><td>IR 中间表示</td><td>解耦前端与后端（<em>M+N</em> 架构）；本课使用 <strong>Three-Address Code (3AC)</strong>：每行 ≤ 3 变量、≤ 1 运算。</td></tr>
    <tr><td>Back End 后端</td><td>Code Optimizer（更快/更小）+ Code Generator（Instruction Selection / Scheduling / Register Allocation，均 NP-hard）。</td></tr>
    <tr><td>共享组件</td><td><strong>Symbol Table Manager</strong>（记录 type, scope, line number）&amp; <strong>Error Handler</strong>（错误恢复以继续检测）。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec01-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>后续课程映射</strong>：词法分析详见 <a href="Lec02_Regular_Expression.html">Lec02</a> 与 <a href="Lec03_Finite_Automata.html">Lec03</a>；语法分析详见 <a href="Lec04_Context_Free_Grammar.html">Lec04</a>–<a href="Lec09_Other_Bottom_Up_Parsing.html">Lec09</a>；语义分析与类型检查详见 <a href="Lec10_Syntax_Directed_Translation.html">Lec10</a>–<a href="Lec12_Type_System_Part2.html">Lec12</a>；三地址码与代码优化详见 <a href="Lec13_Intermediate_Code_Generation.html">Lec13</a>。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–7, 41</td><td>Cover / Outline / Contact / Assessment / Regulations / LLM / Textbook / End</td><td>前置说明中留痕（行政与课程参考信息，不虚构为考试知识点）。</td></tr>
    <tr><td>Slide 8–12</td><td>Some Reasons / Intro / Definition / Error Handling / Main Phases</td><td>对应 3.1 节：编译器定义、语义等价、错误检测职责、前后端总图。</td></tr>
    <tr><td>Slide 13–22</td><td>Analysis (Front End) / Lexical / Tokens / Syntax / Semantic / Errors / Apps</td><td>对应 3.2 节：前端三阶段、<code>num=1+23;</code>、Parse Tree vs AST、三大错误表、辅助工具。</td></tr>
    <tr><td>Slide 23–27</td><td>Intermediate Code Generator / Three-address Code</td><td>对应 3.3 节前半：IR 作用、SSA 与 3AC 规则、生成次序与高级目标语言边界。</td></tr>
    <tr><td>Slide 28–33</td><td>Synthesis (Back End) / Optimization / Code Gen (Selection, Scheduling, RegAlloc)</td><td>对应 3.3 节后半：优化目标、三大 NP-hard 问题及流水线调度周期对比。</td></tr>
    <tr><td>Slide 34–40</td><td>Other Components / Symbol Table / Error Handler / Overall flow / Other Phases</td><td>对应 3.4 节：符号表与错误恢复、<code>position=initial+rate*60;</code> 全程推演、预处理/汇编/链接。</td></tr>
  </tbody>
</table></div>
"""

    render_page(
        page_id="lec01",
        badge="Lec01",
        short_title="编译器概论与工作阶段",
        full_title="Lecture 01 编译器概论与工作阶段",
        source_desc="Lec01 Introduction.pptx（共 41 页）+ Assignment 1 Q1 补充方法",
        body_html=body,
        ppt_decks=[{"tag": "Lec01", "label": "Lec01 · Introduction", "count": 41}],
        prev_page=("index.html", "课程总目录"),
        next_page=("Lec02_Regular_Expression.html", "Lec02 正则表达式与正则定义"),
        out_path=OUT_ROOT / "Lec01_Introduction.html",
    )


# ==============================================================================
# LEC 02: Regular Expression
# ==============================================================================

def build_lec02() -> None:
    svg_chomsky = svg_figure(
        """
        <ellipse cx="360" cy="128" rx="330" ry="114" fill="#f8fafc" stroke="#64748b" stroke-width="1.6"/>
        <text x="360" y="34" text-anchor="middle" font-size="12" font-weight="bold" fill="#334155">Type-0：递归可枚举语言 (Recursively Enumerable) — 图灵机 TM</text>
        <ellipse cx="360" cy="138" rx="285" ry="92" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5"/>
        <text x="360" y="64" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#1e40af">递归语言 (Recursive) — 必停机图灵机 Decider（Slide 13）</text>
        <ellipse cx="360" cy="148" rx="235" ry="72" fill="#f5f3ff" stroke="#a78bfa" stroke-width="1.5"/>
        <text x="360" y="96" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#5b21b6">Type-1：上下文有关语言 (CSL) — 线性有界自动机 LBA（语义背景）</text>
        <ellipse cx="360" cy="158" rx="185" ry="52" fill="#ecfdf5" stroke="#34d399" stroke-width="1.5"/>
        <text x="360" y="128" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#065f46">Type-2：上下文无关语言 (CFL / CFG) — 下推自动机 PDA（语法分析）</text>
        <ellipse cx="360" cy="168" rx="125" ry="30" fill="#fef3c7" stroke="#f59e0b" stroke-width="1.8"/>
        <text x="360" y="172" text-anchor="middle" font-size="12" font-weight="bold" fill="#92400e">Type-3：正则语言 — RE / FA（词法分析）</text>
        """,
        caption="图 2-1：乔姆斯基语言层级（Chomsky Hierarchy）包含关系与编译器各阶段对应关系（对应 Lec02 Slide 13）",
        width=720, height=250
    )

    body = f"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h1>Lecture 02 · 词法分析：正则表达式与正则定义（Regular Expression）</h1>
<p><span class="source-tag">来源：Lec02 Lexical Analysis - Regular Expression.pptx（第 1–33 张幻灯片）</span> <span class="supp-tag">含闭包性质与 Pumping Lemma 补充证明、最长匹配补充</span></p>

<h2 id="lec02-goals">1. 学习目标</h2>
<ul>
  <li>能够清晰区分<strong>字母表 {tex_inline(r"\Sigma")}</strong>、<strong>符号（Symbol）</strong>、<strong>字符串（String）</strong>、<strong>语言（Language）</strong>与<strong>正则表达式（Regular Expression, RE）</strong>五个不同层级的概念。</li>
  <li>能够准确运用 {tex_inline(r"\varepsilon")}、{tex_inline(r"\emptyset")}、{tex_inline(r"\{\varepsilon\}")} 与并（{tex_inline("|")}）、连接、Kleene 星号（{tex_inline("*")}）、正闭包（{tex_inline("+")}），并按严格优先级 {tex_inline("* > \text{连接} > |")} 解析表达式。</li>
  <li>能够将复杂词法规则编写为无前向递归的<strong>正则定义（Regular Definition）</strong>，并利用反例法验证正则表达式是否正确。</li>
  <li>能够解释<strong>词法单元（Token）</strong>、<strong>模式（Pattern）</strong>、<strong>词素（Lexeme）</strong>的三角关系，并说明词法分析器的最长匹配与优先级消歧原则。</li>
  <li>能够使用 Pumping Lemma 严格证明简单非正则语言（如 {tex_inline(r"\{0^n1^n \mid n \ge 0\}")}）的局限性。</li>
</ul>
{km_flow([
    ("形式语言基础", "字母表 Σ → 字符串 s → 语言 L"),
    ("集合运算", "并 ∪、连接 LM、Kleene 闭包 L*"),
    ("正则表达式 RE", "描述正则语言的模式"),
    ("正则定义", "只引用前面符号的分层命名"),
    ("词法分析应用", "Pattern / Lexeme / Token 产出")
])}

<!-- ==================== MODULE 2: 前置知识 ==================== -->
<h2 id="lec02-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li>回顾 <a href="Lec01_Introduction.html#lec01-frontend">Lec01 第 3.2 节</a>：词法分析器（Lexer）负责从源程序字符流中跳过空白与注释，切分出 lexeme 并分类为 token 返回给语法分析器。</li>
  <li>基础集合论：集合并集、笛卡尔积、幂集与数学归纳法。</li>
  <li><strong>行政与提纲页留痕（Slide 1–2, 33）</strong>：封面、Outline（对应龙书第 3.1 与 3.4 节）及结束页，无独立知识考点。</li>
</ul>

<!-- ==================== MODULE 3: 主体讲解 ==================== -->
<h2 id="lec02-body">3. 主体精讲</h2>

<h3 id="lec02-formal">3.1 字母表、符号、字符串与语言（Slide 3–13） {ppt_btn("Lec02", 3)}</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：要让计算机自动切分“单词”，必须先建立一套精确的数学语言，说清楚“合法的字符有哪些”“什么是空词”“什么是单词的集合”。</p>
  <p><strong>2. 直觉理解与层级对应</strong>：把编译器想象成一本字典的编纂规则：<strong>字母表</strong>就是允许使用的字母表（如 ASCII），<strong>符号</strong>是单个字母，<strong>字符串</strong>是一个具体的词，<strong>语言</strong>是符合某类词法的所有合法单词组成的集合，而<strong>正则表达式</strong>则是写给机器看的“造词公式”。</p>
  <p><strong>3. 正式定义（Slide 3–11）</strong>：</p>
  <ul>
    <li><strong>字母表（Alphabet, {tex_inline(r"\Sigma")}）</strong>：有限的符号集合。例如 C 语言用 ASCII，Java 用 Unicode，二进制语言用 {tex_inline(r"\Sigma = \{0, 1\}")}。</li>
    <li><strong>字符串（String）与长度 {tex_inline("|s|")}</strong>：字母表中符号组成的有限序列。长度为 0 的特殊字符串记为 <strong>{tex_inline(r"\varepsilon")}（空串, empty string）</strong>，即 {tex_inline(r"|\varepsilon| = 0")}。</li>
    <li><strong>子串相关定义（Slide 5–6，注意本课真子串约定！）</strong>：
      <ul>
        <li><strong>前缀（Prefix）</strong>：去掉末尾 0 个或多个符号；<strong>后缀（Suffix）</strong>：去掉开头 0 个或多个符号；<strong>子串（Substring）</strong>：去掉前导前缀和末尾后缀。任何串都是自身的前缀/后缀/子串，且 {tex_inline(r"\varepsilon")} 也是任意串的前缀/后缀/子串。</li>
        <li><strong>真前缀/真后缀/真子串（Proper Prefix / Suffix / Substring）</strong>：Slide 5 明确要求是<strong>非空</strong>串 {tex_inline("t")}（{tex_inline(r"t \neq \varepsilon")}）且 {tex_inline(r"t \neq s")}！例如对 <code>"Goliath"</code>，真前缀为 <code>Goliat, Golia, Goli, Gol, Go, G</code>（不含 <code>Goliath</code> 和 {tex_inline(r"\varepsilon")}）。</li>
      </ul>
    </li>
    <li><strong>字符串连接与幂（Slide 7）</strong>：连接 {tex_inline("st")} 为将 {tex_inline("t")} 接在 {tex_inline("s")} 后；幂运算递归定义为 {tex_inline(r"s^0 = \varepsilon")}，{tex_inline(r"s^i = s^{i-1}s")}（{tex_inline("i > 0")}）。注意 {tex_inline(r"\varepsilon s = s \varepsilon = s")}。</li>
    <li><strong>语言（Language）</strong>：字母表 {tex_inline(r"\Sigma")} 上字符串的集合（可有限也可无限）。</li>
  </ul>
</div>

<h4>易混辨析：{tex_inline(r"\varepsilon")} vs {tex_inline(r"\emptyset")} vs {tex_inline(r"\{\varepsilon\}")}（Slide 8–9）</h4>
<div class="table-wrap"><table>
  <thead><tr><th>对象</th><th>类型</th><th>含义与元素个数</th><th>连接行为举例（设 {tex_inline(r"L = \{a\}")}）</th></tr></thead>
  <tbody>
    <tr><td>{tex_inline(r"\varepsilon")}</td><td><strong>字符串</strong>（或 RE）</td><td>长度为 0 的空字符串（0 个字符）。</td><td>作为串：{tex_inline(r"a\varepsilon = a")}；作为 RE：匹配语言 {tex_inline(r"\{\varepsilon\}")}。</td></tr>
    <tr><td>{tex_inline(r"\{\varepsilon\}")}</td><td><strong>语言（集合）</strong></td><td>只含 1 个元素（即空串）的语言，基数 {tex_inline(r"|\{\varepsilon\}| = 1")}。</td><td>{tex_inline(r"L\{\varepsilon\} = \{a\}")}，且 {tex_inline(r"L^0 = \{\varepsilon\}")}（集合连接的单位元）。</td></tr>
    <tr><td>{tex_inline(r"\emptyset")}</td><td><strong>语言（空集）</strong></td><td>不包含任何字符串的空语言，基数 {tex_inline(r"|\emptyset| = 0")}。</td><td>{tex_inline(r"L\emptyset = \emptyset")}（零元：任何语言与空集连接还是空集）。</td></tr>
  </tbody>
</table></div>

<h4>语言上的核心集合运算（Slide 9–11）</h4>
<ul>
  <li><strong>并（Union）</strong>：{tex_inline(r"L \cup M = \{s \mid s \in L \lor s \in M\}")}。</li>
  <li><strong>连接（Concatenation）</strong>：{tex_inline(r"LM = \{st \mid s \in L \land t \in M\}")}。例如 {tex_inline(r"L = \{a, ab\}, M = \{b, bb\}")}，则 {tex_inline(r"LM = \{ab, abb, abbb\}")}（<code>abb</code> 可由 <code>a·bb</code> 和 <code>ab·b</code> 产生，集合去重后只留一份）。</li>
  <li><strong>幂与 Kleene 闭包（Kleene Closure）</strong>：{tex_inline(r"L^0 = \{\varepsilon\}")}（注意 {tex_inline(r"L^0 \neq \emptyset")}！即使 {tex_inline(r"\emptyset^0 = \{\varepsilon\}")}）；{tex_inline(r"L^i = L^{i-1}L")}。<strong>Kleene Closure</strong> 定义为：
    {tex_display(r"L^* = \bigcup_{i=0}^{\infty} L^i = L^0 \cup L^1 \cup L^2 \cup \cdots")}
    读作“{tex_inline("L")} 中字符串连接 0 次、1 次、2 次……的所有结果之并”，因此 <strong>{tex_inline(r"L^*")} 永远包含 {tex_inline(r"\varepsilon")}</strong>。此外，对字母表 {tex_inline(r"\Sigma")} 本身也可取 {tex_inline(r"\Sigma^*")}，表示 {tex_inline(r"\Sigma")} 上所有可能字符串的集合。
  </li>
</ul>

<h4>形式语言与“三位一体”等价性（Slide 12–13）</h4>
<p>一个形式语言（Formal Language）的描述在课程中具有三面等价性：<strong>语言（集合）</strong> ⟺ <strong>文法（Grammar，生成规则）</strong> ⟺ <strong>自动机/识别机器（Machine，判定规则）</strong>（即 Soundness 正确性与 Completeness 完备性）。</p>
{svg_chomsky}

<h3 id="lec02-re">3.2 正则表达式（Regular Expression, RE）（Slide 14–18） {ppt_btn("Lec02", 14)}</h3>
<div class="concept-card">
  <p><strong>1. 递归定义（Recursive Definition, Slide 14–15）</strong>：</p>
  <ul>
    <li><strong>基础情况（Base cases）</strong>：① {tex_inline(r"\varepsilon")} 是 RE，表示语言 {tex_inline(r"\{\varepsilon\}")}；② 若 {tex_inline(r"a \in \Sigma")}，则 {tex_inline("a")} 是 RE，表示语言 {tex_inline(r"\{a\}")}。（注意区分：符号 <code>a</code>、单字符字符串 <code>"a"</code>、以及表示语言 {tex_inline(r"\{a\}")} 的正则表达式 <code>a</code>。）</li>
    <li><strong>归纳步骤（Recursion）</strong>：设 {tex_inline("r, s")} 分别表示语言 {tex_inline("L(r), L(s)")}，则：
      <ul>
        <li>选择/并：{tex_inline("(r)|(s)")} 表示 {tex_inline(r"L(r) \cup L(s)")}</li>
        <li>连接：{tex_inline("(r)(s)")} 表示 {tex_inline("L(r)L(s)")}</li>
        <li>Kleene 星号：{tex_inline("(r)^*")} 表示 {tex_inline("L(r)^*")}（0 次或多次）</li>
      </ul>
    </li>
    <li><strong>常见简写</strong>：{tex_inline("r^+ = rr^*")}（至少 1 次）；{tex_inline(r"r? = r \mid \varepsilon")}（0 次或 1 次）；字符类 <code>[0-9]</code>（Slide 21）。</li>
  </ul>
  <p><strong>2. 运算符优先级与结合性（Slide 16）</strong>：</p>
  {tex_display(r"\text{最高：} * \text{（以及 } +, ?\text{）} \quad > \quad \text{其次：连接（Concatenation）} \quad > \quad \text{最低：} |")}
  <p>三者均为<strong>左结合（left-associative）</strong>。因此 <code>ab*</code> 意为 <code>a(b*)</code> 而非 <code>(ab)*</code>；<code>a|bc*</code> 意为 <code>a|(b(c*))</code>；改变运算顺序必须加括号。</p>
  <p><strong>3. 代数性质（Slide 17）</strong>：{tex_inline("|")} 满足交换律与结合律；连接满足结合律但不满足交换律；连接对 {tex_inline("|")} 满足左、右分配律（{tex_inline(r"r(s|t) = rs|rt")}）；{tex_inline(r"\varepsilon")} 是连接的单位元（{tex_inline(r"\varepsilon r = r = r\varepsilon")}），但不是 {tex_inline("|")} 的单位元；星号吸收空串且幂等（{tex_inline(r"r^* = (r|\varepsilon)^*")}，{tex_inline(r"(r^*)^* = r^*")}）。</p>
</div>

<p><strong>4. 典型例题解析与反例检查（Slide 18, 24）</strong>：</p>
<ul>
  <li>{tex_inline(r"0^*10^*")} = 恰好含有一个 <code>1</code> 的二进制串；{tex_inline(r"\Sigma^*1\Sigma^*")} = 至少含有一个 <code>1</code>；{tex_inline(r"(\Sigma\Sigma)^*")} = 偶数长度串；{tex_inline(r"(\Sigma\Sigma\Sigma)^*")} = 长度为 3 的倍数的串。</li>
  <li>{tex_inline(r"(0|1)(0|1) = 00|01|10|11 = \{00, 01, 10, 11\}")} —— 说明<strong>同一个正则语言对应的 RE 并不唯一</strong>。</li>
  <li><strong>Slide 24 课堂练习完整解答（{tex_inline(r"\Sigma = \{a, b\}")}）</strong>：
    <ol>
      <li><code>a(a|b)*a</code>：所有以 <code>a</code> 开头且以 <code>a</code> 结尾、长度至少为 2 的字符串（注意最短串是 <code>aa</code>，单个 <code>a</code> 不在内）。</li>
      <li><code>a*ba*ba*ba*</code>：恰好包含 3 个 <code>b</code> 的字符串（<code>b</code> 前后及之间可出现任意个 <code>a</code>）。</li>
      <li><code>(a|b)*bb(a|b)*</code>：至少包含一个连续子串 <code>bb</code> 的字符串。</li>
      <li><code>a*a*</code>：只由 <code>a</code> 组成的字符串（0 个或多个 <code>a</code>，等价于 <code>a*</code>）。</li>
    </ol>
  </li>
</ul>

{alert_box("warning", "原课件易误读勘误（Lec02 Slide 18 & Slide 30）", f'''
<ul>
  <li><strong>Slide 18 <code>(01+)*</code> 的口头描述不严谨</strong>：原片写为 <code>{{w | every 0 in w is followed by at least one 1}}</code>。严格检查反例：字符串 <code>"1"</code> 或 <code>"101"</code> 中确实“每个 0 后面都至少跟一个 1”（对 <code>"1"</code> 而言空真成立），但 <code>"1"</code> <strong>不能</strong>由 <code>(01+)*</code> 产生！<code>(01+)*</code> 的精确语言应是：<strong>由若干个“单个 <code>0</code> 后跟至少一个 <code>1</code>”的块拼接而成的串（含 {tex_inline(r"\varepsilon")}）</strong>，例如以 <code>1</code> 开头的串就不在其中。</li>
  <li><strong>Slide 30 字符计数笔误</strong>：原片对 <code>num=1+23;</code> 写为 <code>has 13 characters, 6 lexemes, and 5 different tokens</code>。对比 Lec01 Slide 15 完全相同的代码实为 <strong>9 个字符</strong>（13 是原片排版笔误，即便算入换行/空白也未显示）。</li>
</ul>
''')}

<h3 id="lec02-regdef">3.3 正则定义（Regular Definition）与构造练习（Slide 19–22, 25） {ppt_btn("Lec02", 19)}</h3>
<p><strong>正式定义（Slide 19）</strong>：正则定义是形如下列序列的一组命名产生式：</p>
{tex_display(r"d_1 \to r_1,\quad d_2 \to r_2,\quad \dots,\quad d_n \to r_n")}
<p>必须同时满足两条硬约束：① 每个 {tex_inline("d_i")} 是互不相同且不在 {tex_inline(r"\Sigma")} 中的新符号；② 每个右部 {tex_inline("r_i")} 只能是<strong>字母表 {tex_inline(r"\Sigma \cup \{d_1, \dots, d_{i-1}\}")} 上的正则表达式</strong>（即<strong>严禁出现自递归或相互递归</strong>，只能向前引用已定义的名字！）。</p>
<p><strong>Slide 20–21 有符号有理数逐步化简示例</strong>：在 {tex_inline(r"\Sigma = \{+, -, 0, \dots, 9, .\}")} 上，直接把整条表达式写成一行是极其冗长的 <code>(+|-|ε)(0|1|...|9)+(.(0|1|...|9)+|ε)</code>。利用正则定义分层命名后，再用 <code>[0-9]</code> 与 <code>r? = r|ε</code> 进一步精简：</p>
{code_block("Slide 20–21 有符号有理数正则定义对比", """// Slide 20：基础正则定义分层
digit             -> 0|1|2|3|4|5|6|7|8|9
natural           -> digit+
unsigned_rational -> natural ( ε | . natural )
signed_rational   -> (+ | - | ε) unsigned_rational

// Slide 21：引入字符类 [0-9] 与可选符 ? (= r|ε) 化简
digit             -> [0-9]
natural           -> digit+
unsigned_rational -> natural (. natural)?
signed_rational   -> (+ | -)? unsigned_rational""")}
<p><strong>等价性定理（Slide 22）</strong>：正则定义与正则表达式表达能力完全等价。证明思路（双向构造）：① 任一 RE {tex_inline("r")} 可平凡写成单条规则 {tex_inline(r"d \to r")}；② 对任一正则定义序列，从 {tex_inline("d_1")} 起自上而下将右部中所有 {tex_inline("d_i")} 逐一替换为其对应的 {tex_inline("r_i")}（因无循环依赖，替换必在有限步内消尽所有非终结符），最终 {tex_inline("r_n")} 即为纯 {tex_inline(r"\Sigma")} 上的等价 RE。</p>

<p><strong>Slide 25 经典构造题完整推导（含反例自检）</strong>：</p>
<div class="concept-card">
  <p><strong>题目 1（C 注释 <code>Comments</code>）</strong>：构造 {tex_inline(r"\Sigma = [0\text{-}9] \cup [a\text{-}zA\text{-}Z] \cup \{-, *, /\}")} 上以 <code>/*</code> 开头、以 <code>*/</code> 结尾且<strong>中间不出现 <code>*/</code></strong> 的字符串集合的正则定义。</p>
  <ul>
    <li><strong>思路拆解</strong>：最容易犯的错误是直接写 <code>/* (normal | * | /)* */</code>，因为这会放行 <code>/* a */ b */</code> 中间的 <code>*/</code>！核心难点在于：注释体内部可以出现单独的 <code>/</code>，也可以出现若干个 <code>*</code>，但<strong><code>*</code> 后面绝对不能紧跟 <code>/</code></strong>（除非它是整个注释的结尾）。</li>
    <li><strong>分步构造</strong>：
      {code_block("Regular Definition (Comments)", """other   -> [0-9] | [a-z] | [A-Z] | -          // 非 * 非 / 的普通字符
// 在注释体内部，* 后面若接字符，只能接 other（不能接 /）；
// 或者单独出现一个 /（前面不是 *）也是安全的
body    -> ( other | / | *+ other )*
comment -> / * body *+ /
// 反例检验："/**/" -> body取ε，结尾*+取*，匹配 /* * / ？等等！""")}
    </li>
    <li><strong>用反例检验边界</strong>：看上面如果写 <code>/ * body *+ /</code>，那 <code>/**/</code>（空注释，2 个星号）如何匹配？前面 <code>/*</code> 吃掉第一个 <code>*</code>，结尾 <code>*+ /</code> 至少还要吃一个 <code>*</code>，所以 <code>/**/</code> 匹配成功！再验 <code>/***/</code>：<code>*+</code> 吃掉中间和末尾所有连续 <code>*</code>，匹配成功！再验 <code>/* a*b/c **/</code>：<code>*+ other</code> 吃掉 <code>*b</code>，<code>/</code> 单独被吃掉，最后 <code>**</code> 被结尾 <code>*+</code> 吃掉，匹配成功！再验非法串 <code>/* a */ b */</code>：在第一个 <code>*/</code> 处，<code>*+</code> 后面遇到了 <code>/</code>，既不能作为 <code>*+ other</code>（因为 <code>/</code> 不是 <code>other</code>），若当成结尾 <code>*+/</code> 则后面还剩 <code> b */</code> 无法匹配，因此被正确拒绝！</li>
    <li><strong>最严谨写法</strong>（直接允许尾部在结尾前可以有多余连续星号，或将 <code>/*</code> 内部的所有块拆清）：
      <code>other -> [0-9] | [a-z] | [A-Z] | -</code><br/>
      <code>comment -> / * ( other | / | *+ other )* *+ /</code><br/>
      补充验证：<code>/*/*/</code>？第一个 <code>/*</code> 之后剩下 <code>/*/</code>：若 <code>/</code> 被 <code>body</code> 吃掉，后面剩下 <code>*/</code>，被 <code>*+/</code> 吃掉？<strong>注意！<code>/*/*/</code> 中间并没有闭合的 <code>*/</code> 吗？</strong> 有！索引 2–3 就是 <code>*/</code>（因为位置 0 是 <code>/</code>，1 是 <code>*</code>，2 是 <code>/</code>，3 是 <code>*</code>，4 是 <code>/</code>，即 <code>/*</code> + <code>/</code> + <code>*/</code>，中间没有 <code>*/</code>，它是合法注释！如果是 <code>/**//*/</code> 则位置 2–3 出现了 <code>*/</code>，而上式无法生成 <code>/**//*/</code>，因为 <code>*/</code> 后还剩 <code>/*/</code> 无法匹配！）。</li>
  </ul>
  <p><strong>题目 2（偶数个 <code>a</code>）</strong>：在 {tex_inline(r"\Sigma = \{a, b\}")} 上构造含偶数个 <code>a</code>（0, 2, 4...）的正则定义。</p>
  <ul>
    <li><strong>思路</strong>：把任意多的 <code>b</code> 看作隔离填充物 <code>b*</code>，把 <code>a</code> <strong>两两成对打包</strong>：每一对 <code>a</code> 的形式为 <code>b* a b* a b*</code>，整个串就是 <code>b* (a b* a b*)*</code>（即先允许任意个 <code>b</code>，之后每次必须成对出现两个 <code>a</code>）。</li>
    <li><strong>正则定义</strong>：
      <code>even_a -> b* ( a b* a b* )*</code>（验算：<code>ε</code>（0 个 <code>a</code>）、<code>bbb</code>（0 个 <code>a</code>）、<code>baab</code>（2 个 <code>a</code>）均匹配；<code>a</code>、<code>bab</code>（1 个 <code>a</code>）无法成对故拒绝）。</li>
  </ul>
</div>

<h3 id="lec02-nonreg">3.4 正则语言的局限、闭包性质与 Pumping Lemma（Slide 22–23） {ppt_btn("Lec02", 23)}</h3>
<p><strong>为什么正则表达式不能描述所有语言（Slide 23）？</strong>考虑语言 {tex_inline(r"L = \{0^n 1^n \mid n \ge 0\}")}（如程序中的左右括号配对）。尝试写 {tex_inline(r"0^n 1^n")} 是非法的（RE 无变量指数）；若尝试写正则定义 {tex_inline(r"d \to 0d1")}，则违背了“右部不能包含左部自身”的约束（那已是上下文无关文法而非正则定义）。</p>

{alert_box("important", "【补充讲解】正则语言的闭包性质与 Pumping Lemma 非正则性证明", f'''
<p>Slide 23 提到“要证明一个语言不是正则语言，需要计算理论中的 Pumping Lemma（本课不作正式证明要求）”。为使读者彻底理解为什么 <code>{{0^n 1^n}}</code> 不是正则语言并能独立应对相关概念/证明题，此处补充完整框架：</p>
<p><strong>1. 正则语言的常见闭包性质（Closure Properties）</strong>：若 {tex_inline("L_1, L_2")} 是正则语言，则它们的<strong>并 {tex_inline(r"L_1 \cup L_2")}、连接 {tex_inline(r"L_1L_2")}、Kleene 闭包 {tex_inline("L_1^*")}、补集 {tex_inline(r"\overline{L_1}")}、交集 {tex_inline(r"L_1 \cap L_2")}</strong> 均仍为正则语言（由 RE 定义与 DFA 乘积/补状态构造保证）。</p>
<p><strong>2. Pumping Lemma（泵引理）定理（用于反证非正则性，方向：正则 ⇒ 必可泵；逆否：不可泵 ⇒ 非正则）</strong>：</p>
<ul>
  <li><strong>定理陈述（注意严格量词顺序！）</strong>：若 {tex_inline("L")} 是正则语言，则<strong>存在（∃）</strong>一个泵长度 {tex_inline(r"p \ge 1")}，使得对于<strong>任意（∀）</strong>满足 {tex_inline(r"|s| \ge p")} 的串 {tex_inline(r"s \in L")}，<strong>存在（∃）</strong>一种划分 {tex_inline("s = xyz")} 满足三个条件：
    <ol>
      <li>{tex_inline(r"|xy| \le p")}（前两段总长不超过 {tex_inline("p")}）；</li>
      <li>{tex_inline(r"|y| \ge 1")}（可泵段 {tex_inline("y")} 必须非空）；</li>
      <li>对<strong>任意（∀）</strong>整数 {tex_inline(r"i \ge 0")}，{tex_inline(r"xy^iz \in L")}。</li>
    </ol>
  </li>
  <li><strong>博弈视角（谁选择什么）</strong>：反证法就像你（证明者）与对手（假设 {tex_inline("L")} 正则的维护者）博弈：
    <ol>
      <li><strong>对手选 {tex_inline("p")}</strong>：你不能指定 {tex_inline("p")} 具体是 5 还是 100，只能当作已知常数。</li>
      <li><strong>你选 {tex_inline("s")}</strong>：你必须构造一个依赖 {tex_inline("p")} 的串 {tex_inline(r"s \in L")} 且 {tex_inline(r"|s| \ge p")}。</li>
      <li><strong>对手选 {tex_inline("x, y, z")}</strong>：只要满足 {tex_inline(r"|xy| \le p")} 与 {tex_inline(r"|y| \ge 1")}，对手可任选划分，你必须对<strong>所有</strong>合法划分都导出矛盾。</li>
      <li><strong>你选 {tex_inline("i")}</strong>：选定一个 {tex_inline(r"i \ge 0")}（常用 {tex_inline("i=0")} 抽去或 {tex_inline("i=2")} 泵增），证明 {tex_inline(r"xy^iz \notin L")}，产生矛盾！</li>
    </ol>
  </li>
  <li><strong>完整证明演示：{tex_inline(r"L = \{0^n1^n \mid n \ge 0\}")} 不是正则语言</strong>：
    <ol>
      <li>反设 {tex_inline("L")} 是正则语言，由 Pumping Lemma 存在泵长度 {tex_inline(r"p \ge 1")}。</li>
      <li>我们选取字符串 {tex_inline("s = 0^p 1^p")}。显然 {tex_inline(r"s \in L")} 且 {tex_inline(r"|s| = 2p \ge p")}。</li>
      <li>由条件 (1) {tex_inline(r"|xy| \le p")}，而 {tex_inline("s")} 的前 {tex_inline("p")} 个字符全都是 <code>0</code>，因此无论对手如何划分 {tex_inline("s = xyz")}，{tex_inline("x")} 和 {tex_inline("y")} 都<strong>只能全部由 <code>0</code> 组成</strong>！由条件 (2) {tex_inline(r"|y| = k \ge 1")}，可知 {tex_inline("y = 0^k")}（{tex_inline(r"k \ge 1")}）。</li>
      <li>我们取 {tex_inline("i = 2")}，则 {tex_inline("xy^2z = 0^{p+k} 1^p")}。因为 {tex_inline(r"k \ge 1")}，所以 <code>0</code> 的个数 {tex_inline("p+k > p")}（<code>0</code> 比 <code>1</code> 多），故 {tex_inline(r"xy^2z \notin L")}，与条件 (3) 矛盾！因此假设不成立，{tex_inline("L")} 不是正则语言。</li>
    </ol>
  </li>
</ul>
''')}

<h3 id="lec02-lexer">3.5 词法分析工程概念：Pattern、Lexeme、Token 与消歧（Slide 26–32） {ppt_btn("Lec02", 26)}</h3>
<ul>
  <li><strong>为什么词法分析与语法分析要分离（Slide 27）？</strong>① 职责分离使两边实现都更简单；② 独立词法分析器可用输入缓冲（buffering）极大提速；③ 语言更换特殊字符或关键字时，只需改词法层不影响语法分析器。</li>
  <li><strong>按需调用模型（Slide 26）</strong>：实际编译器中语法分析器不会等全文件都切成 token 才开工，而是每需要下一个词时调用 <code>getNextToken()</code>。</li>
  <li><strong>三概念精确对应（Slide 28–31）</strong>：
    <ul>
      <li><strong>Pattern（模式）</strong>：描述某一类 token 字符串集合的数学规则（即正则表达式）。</li>
      <li><strong>Lexeme（词素）</strong>：源程序中与某个 pattern 匹配的具体字符串实例（如 <code>num</code>, <code>23</code>）。</li>
      <li><strong>Token（词法单元）</strong>：一个包含所有同类 lexeme 的集合（即一种正则语言），如 <code>identifier</code> 是无限集，<code>if</code> 是只含一个词素的单元素有限集。</li>
      <li><strong>返回值格式（Slide 31）</strong>：词法分析器向语法分析器返回二元组 <code>&lt;token_name, attribute_value&gt;</code>，例如 <code>&lt;identifier, 指向符号表中 num 表项的指针&gt;</code>、<code>&lt;int_literal, 23&gt;</code>、<code>&lt;plus_opt, null&gt;</code>。</li>
      <li><strong>标识符 <code>id</code> 标准正则定义（Slide 32）</strong>：<code>digit -&gt; [0-9]</code>，<code>letter -&gt; [a-zA-Z]</code>，<code>id -&gt; letter (letter | digit)*</code>（即首字符必须为字母，后续可接任意个字母或数字）。</li>
    </ul>
  </li>
  <li><strong>合并规则与实际消歧原则（Slide 29 + 补充讲解）</strong>：由于正则语言对并运算封闭，词法分析器会把所有 token 的正则表达式用 <code>|</code> 合并成一个大机器运行。若出现一个输入同时匹配多个 pattern，工业扫描器遵循两条标准规则（<span class="supp-tag">补充讲解</span>）：
    <ol>
      <li><strong>最长匹配原则（Longest Match / Maximal Munch）</strong>：永远选择能匹配最长前缀的规则（如看到 <code>>=</code> 匹配单个关系运算符而非拆成 <code>></code> 和 <code>=</code>；看到 <code>if1</code> 匹配单个 <code>identifier</code> 而非拆成 <code>if</code> 和 <code>1</code>）。</li>
      <li><strong>规则优先级（Rule Priority）</strong>：若同一最长前缀同时匹配多个规则（如 <code>if</code> 既匹配关键字 <code>if</code> 又匹配标识符规则 <code>letter(letter|digit)*</code>），则选择写在词法规范中<strong>位置更靠前（优先级更高）</strong>的规则——关键字规则必须排在标识符规则之前。</li>
    </ol>
  </li>
</ul>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec02-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>混淆 {tex_inline(r"\emptyset")} 与 {tex_inline(r"\{\varepsilon\}")}</strong>：把语言连接 {tex_inline(r"L\emptyset")} 错算成 {tex_inline("L")}。<strong>诊断</strong>：空集 {tex_inline(r"\emptyset")} 没有元素，故与任何语言连接结果仍为 {tex_inline(r"\emptyset")}；只有 {tex_inline(r"\{\varepsilon\}")} 才是连接单位元。</li>
  <li><strong>混淆 <code>proper prefix</code> 与普通 <code>prefix</code></strong>：在 Slide 5–6 题中把 <code>"Goliath"</code> 或 {tex_inline(r"\varepsilon")} 写进真前缀。<strong>诊断</strong>：本课约定 proper 要求非空（{tex_inline(r"\neq \varepsilon")}）且真包含（{tex_inline(r"\neq s")}）。</li>
  <li><strong>写正则定义时出现递归</strong>：如把偶数个 <code>a</code> 错写成 <code>E -> bE | aO</code>, <code>O -> bO | aE</code>。<strong>诊断</strong>：正则定义 {tex_inline("d_i \\to r_i")} 禁止引用自身或后面的 {tex_inline("d_j")}（否则就变成了 CFG）。</li>
  <li><strong>忽视正则表达式运算符优先级</strong>：把 <code>0|1*</code> 当成 <code>(0|1)*</code>。<strong>诊断</strong>：{tex_inline("*")} 优先级高于连接与 {tex_inline("|")}，<code>0|1*</code> 表示 <code>0</code> 或任意个 <code>1</code>，不能生成 <code>01</code>！</li>
</ol>

<!-- ==================== MODULE 5: 解题方法 ==================== -->
<h2 id="lec02-methods">5. 解题方法与标准作答步骤</h2>
<div class="concept-card">
  <h4>题型一：根据语言写正则表达式 / 正则定义</h4>
  <ol>
    <li><strong>明确字母表与空串</strong>：先问清楚 {tex_inline(r"\Sigma")} 是什么，{tex_inline(r"\varepsilon")} 是否在语言内。</li>
    <li><strong>找结构骨架与最小不可拆单元</strong>：例如“注释”是 <code>/* ... */</code>；“偶数个 <code>a</code>”把两个 <code>a</code> 配对为基本块。</li>
    <li><strong>双向反例检验（Slide 25）</strong>：① <strong>漏网之鱼检查</strong>——找最短合法串（如 <code>ε</code>, <code>/**/</code>, <code>aa</code>）看能否生成；② <strong>假阳性检查</strong>——故意拼一个不合法边界串（如中间含 <code>*/</code>、奇数个 <code>a</code>）看会不会被误匹配。</li>
  </ol>
  <h4>题型二：Assignment 1 Q2 / Q3 同类带转义字符串构造思路</h4>
  <ol>
    <li>先写<strong>字符串数组骨架</strong>：如列表 <code>item ( , item )*</code>，再包上外层括号 <code>{{ ... }}</code>。</li>
    <li>再写<strong>单个带转义字符串</strong>：把“普通字符”和“转义对 <code>\\x</code>”作为并列的原子单元 <code>( normal | \\ any_allowed )*</code>，从根本上杜绝未转义的孤立引号 <code>"</code> 或未配对的反斜杠 <code>\\</code>。</li>
  </ol>
</div>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec02-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（集合与语言运算）</strong>：设 {tex_inline(r"L = \{\varepsilon, a\}")}，{tex_inline(r"M = \{b, ab\}")}，求 {tex_inline(r"LM")}、{tex_inline(r"L^2")} 与 {tex_inline(r"M^0")}。</p>
{answer_details(f'''
<ul>
  <li>{tex_inline(r"LM = \{\varepsilon b, \varepsilon ab, ab, aab\} = \{b, ab, aab\}")}（注意 <code>ε·ab</code> 和 <code>a·b</code> 都得到 <code>ab</code>，集合去重）。</li>
  <li>{tex_inline(r"L^2 = LL = \{\varepsilon, a, aa\}")}。</li>
  <li>{tex_inline(r"M^0 = \{\varepsilon\}")}（任何语言的 0 次幂都是只含空串的集合，不是 {tex_inline(r"\emptyset")}）。</li>
</ul>
''')}

<p><strong>练习 2（RE 语义与反例诊断）</strong>：某同学用正则表达式 {tex_inline(r"(0^*10^*1)^*")} 来描述“{tex_inline(r"\Sigma = \{0, 1\}")} 上含有偶数个 1 的所有字符串”。该写法正确吗？若不正确，给出一个反例并修正。</p>
{answer_details(f'''
<p><strong>结论：不正确</strong>。</p>
<p><strong>反例</strong>：字符串 <code>"110"</code> 或 <code>"0"</code>（末尾有 <code>0</code>！）。该正则要求若串非空，最后一个字符必须是 <code>1</code>（因为最外层星号每次重复结尾都是 <code>1</code>），所以 <code>"0"</code>、<code>"110"</code> 都在语言内却无法生成！</p>
<p><strong>修正</strong>：在最后补上任意个尾随 <code>0</code>，即 {tex_inline(r"(0^*10^*1)^*0^*")}（或 {tex_inline(r"0^*(10^*10^*)^*")}）。</p>
''')}

<p><strong>练习 3（正则定义合法性判断）</strong>：判断规则组 {tex_inline(r"A \to aB \mid \varepsilon,\; B \to bA")} 是否为合法的正则定义（Regular Definition）？为什么？</p>
{answer_details(f'''
<p><strong>结论：不是合法的正则定义</strong>。</p>
<p><strong>依据（Lec02 Slide 19）</strong>：正则定义要求第 {tex_inline("i")} 条规则 {tex_inline(r"d_i \to r_i")} 的右部只能出现字母表 {tex_inline(r"\Sigma")} 及编号在它<strong>之前</strong>的定义名 {tex_inline(r"\{d_1, \dots, d_{i-1}\}")}。而此处 {tex_inline("A")} 引用了后面的 {tex_inline("B")}，且 {tex_inline("B")} 又回引用了 {tex_inline("A")}，构成相互递归，违反了非递归条件。</p>
''')}

<p><strong>练习 4（Pumping Lemma 证明，补充拓展）</strong>：试用 Pumping Lemma 证明 {tex_inline(r"L = \{a^n b^{2n} \mid n \ge 0\}")} 不是正则语言。</p>
{answer_details(f'''
<ol>
  <li>反设 {tex_inline("L")} 是正则语言，设泵长度为 {tex_inline(r"p \ge 1")}。</li>
  <li>选取字符串 {tex_inline("s = a^p b^{2p}")}，显然 {tex_inline(r"s \in L")} 且 {tex_inline(r"|s| = 3p \ge p")}。</li>
  <li>对任意满足 {tex_inline(r"|xy| \le p")} 且 {tex_inline(r"|y| \ge 1")} 的划分 {tex_inline("s = xyz")}，由于前 {tex_inline("p")} 个字符全为 <code>a</code>，故 {tex_inline("y = a^k")}（{tex_inline(r"k \ge 1")}）。</li>
  <li>取 {tex_inline("i = 0")}（抽去 {tex_inline("y")}），得 {tex_inline("xy^0z = a^{p-k} b^{2p}")}。因 {tex_inline("2(p-k) < 2p")}，<code>b</code> 的数量不再是 <code>a</code> 的 2 倍，故 {tex_inline(r"xy^0z \notin L")}，矛盾！</li>
  <li>因此 {tex_inline("L")} 不是正则语言。</li>
</ol>
''')}

<p><strong>练习 5（词法分析实操）</strong>：若词法规则顺序为：① <code>while -> while</code>，② <code>id -> [a-zA-Z][a-zA-Z0-9]*</code>。对输入 <code>while1 = while;</code>，词法分析器根据最长匹配与优先级规则会切出哪几个 lexeme？</p>
{answer_details('''
<p>切出 4 个 lexeme：<code>while1</code>（<code>id</code>）、<code>=</code>（赋值符）、<code>while</code>（关键字 <code>while</code>）、<code>;</code>（分号）。</p>
<p><strong>检查点</strong>：对 <code>while1</code>，虽前缀 <code>while</code> 匹配规则①，但 <code>while1</code> 是更长匹配且符合规则②，按<strong>最长匹配原则</strong>整个切为 <code>id</code>；对后面的 <code>while</code>，最长匹配长度为 5，同时满足①与②，按<strong>规则优先级</strong>（①排在②前）归为关键字 <code>while</code>。</p>
''')}

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec02-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>考点</th><th>快速记忆要点</th></tr></thead>
  <tbody>
    <tr><td>三空辨析</td><td>{tex_inline(r"\varepsilon")} 是空串（长 0）；{tex_inline(r"\{\varepsilon\}")} 是含 1 串的语言（连接单位元）；{tex_inline(r"\emptyset")} 是含 0 串的语言（连接零元，但 {tex_inline(r"\emptyset^* = \{\varepsilon\}")}）。</td></tr>
    <tr><td>优先级</td><td>{tex_inline(r"* \;(\text{及 } +, ?) > \text{连接} > |")}，全为左结合。</td></tr>
    <tr><td>正则定义约束</td><td>只能引用 {tex_inline(r"\Sigma")} 和<strong>编号更靠前</strong>的 {tex_inline("d_j (j < i)")}，禁止任何递归。</td></tr>
    <tr><td>词法三元组</td><td><strong>Pattern</strong>（RE 规则）→ 匹配出具体串 <strong>Lexeme</strong> → 归入类别 <strong>Token</strong>，返回 <code>&lt;token, attr&gt;</code>。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec02-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec01_Introduction.html">Lec01</a></strong>：细化前端第一阶段（词法分析）的数学工具。</li>
  <li><strong>下启 <a href="Lec03_Finite_Automata.html">Lec03</a> &amp; <a href="Lec04_Context_Free_Grammar.html">Lec04</a></strong>：正则表达式将通过 Thompson 构造法变成 NFA 并最小化为 DFA 扫描器；正则语言无法处理配对递归，引出 Lec04 上下文无关文法。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 33</td><td>Cover / Outline / End</td><td>前置说明中留痕。</td></tr>
    <tr><td>Slide 3–13</td><td>Alphabet / Strings / Language / Kleene Closure / Formal Language</td><td>对应 3.1 节：五层级概念、真前缀非空约定、集合运算与乔姆斯基层级图。</td></tr>
    <tr><td>Slide 14–18</td><td>Regular Expression</td><td>对应 3.2 节：RE 递归定义、优先级、代数性质及 Slide 18 <code>(01+)*</code> 勘误。</td></tr>
    <tr><td>Slide 19–25</td><td>Regular definition / Properties / Exercise</td><td>对应 3.3–3.4 节：正则定义约束、等价性证明思路、非正则性与 Slide 24/25 全解。</td></tr>
    <tr><td>Slide 26–32</td><td>Lexical Analysis / Token</td><td>对应 3.5 节：分离优势、按需调用、Pattern/Lexeme/Token、Slide 30 字符数勘误与 <code>id</code> 定义。</td></tr>
  </tbody>
</table></div>
"""

    render_page(
        page_id="lec02",
        badge="Lec02",
        short_title="词法分析：正则表达式与正则定义",
        full_title="Lecture 02 正则表达式与正则定义",
        source_desc="Lec02 Lexical Analysis - Regular Expression.pptx（共 33 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec02", "label": "Lec02 · Regular Expression", "count": 33}],
        prev_page=("Lec01_Introduction.html", "Lec01 编译器概论与工作阶段"),
        next_page=("Lec03_Finite_Automata.html", "Lec03 有限自动机与扫描器实现"),
        out_path=OUT_ROOT / "Lec02_Regular_Expression.html",
    )


# ==============================================================================
# LEC 03: Finite Automata
# ==============================================================================

def build_lec03() -> None:
    # SVG 1: Simple DFA (0|1)*1 (Slide 4-9)
    svg_dfa1 = svg_figure(
        """
        <defs>
          <marker id="arr3" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="#0f172a"/>
          </marker>
        </defs>
        <line x1="40" y1="90" x2="96" y2="90" stroke="#0f172a" stroke-width="2" marker-end="url(#arr3)"/>
        <circle cx="125" cy="90" r="24" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
        <text x="125" y="95" text-anchor="middle" font-size="14" font-weight="bold">q₀</text>
        <path d="M 112 68 C 102 25, 148 25, 138 68" fill="none" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arr3)"/>
        <text x="125" y="34" text-anchor="middle" font-size="13" font-weight="bold">0</text>

        <circle cx="295" cy="90" r="24" fill="#dcfce7" stroke="#15803d" stroke-width="2"/>
        <circle cx="295" cy="90" r="19" fill="none" stroke="#15803d" stroke-width="1.6"/>
        <text x="295" y="95" text-anchor="middle" font-size="14" font-weight="bold">q₁</text>
        <path d="M 282 68 C 272 25, 318 25, 308 68" fill="none" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arr3)"/>
        <text x="295" y="34" text-anchor="middle" font-size="13" font-weight="bold">1</text>

        <path d="M 148 80 Q 210 55 271 80" fill="none" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arr3)"/>
        <text x="210" y="60" text-anchor="middle" font-size="13" font-weight="bold">1</text>
        <path d="M 272 100 Q 210 125 149 100" fill="none" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arr3)"/>
        <text x="210" y="130" text-anchor="middle" font-size="13" font-weight="bold">0</text>
        """,
        caption="图 3-1：识别语言 L = {w ∈ {0,1}* | w 以 1 结尾} 的两状态 DFA（对应 Lec03 Slide 4–9）",
        width=420, height=155
    )

    # SVG 2: Unified NFA for (0|1)*01 (Slide 14)
    svg_nfa_01 = svg_figure(
        """
        <defs>
          <marker id="arr3b" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
            <polygon points="0 0, 7 2.5, 0 5" fill="#0f172a"/>
          </marker>
        </defs>
        <line x1="12" y1="120" x2="42" y2="120" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arr3b)"/>
        <circle cx="62" cy="120" r="18" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/><text x="62" y="124" text-anchor="middle" font-size="12" font-weight="bold">q₀</text>
        <circle cx="140" cy="120" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="140" y="124" text-anchor="middle" font-size="12">q₁</text>
        <circle cx="220" cy="70" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="220" y="74" text-anchor="middle" font-size="12">q₂</text>
        <circle cx="305" cy="70" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="305" y="74" text-anchor="middle" font-size="12">q₄</text>
        <circle cx="220" cy="170" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="220" y="174" text-anchor="middle" font-size="12">q₃</text>
        <circle cx="305" cy="170" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="305" y="174" text-anchor="middle" font-size="12">q₅</text>
        <circle cx="385" cy="120" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="385" y="124" text-anchor="middle" font-size="12">q₆</text>
        <circle cx="470" cy="120" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="470" y="124" text-anchor="middle" font-size="12">q₇</text>
        <circle cx="555" cy="120" r="18" fill="#fff" stroke="#0f172a" stroke-width="1.6"/><text x="555" y="124" text-anchor="middle" font-size="12">q₈</text>
        <circle cx="640" cy="120" r="18" fill="#dcfce7" stroke="#15803d" stroke-width="1.8"/>
        <circle cx="640" cy="120" r="14" fill="none" stroke="#15803d" stroke-width="1.4"/><text x="640" y="124" text-anchor="middle" font-size="12" font-weight="bold">q₉</text>

        <line x1="80" y1="120" x2="120" y2="120" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="100" y="114" text-anchor="middle" font-size="11.5">ε</text>
        <line x1="155" y1="109" x2="203" y2="79" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="174" y="88" text-anchor="middle" font-size="11.5">ε</text>
        <line x1="155" y1="131" x2="203" y2="161" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="174" y="158" text-anchor="middle" font-size="11.5">ε</text>
        <line x1="238" y1="70" x2="285" y2="70" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="262" y="64" text-anchor="middle" font-size="11.5" font-weight="bold">0</text>
        <line x1="238" y1="170" x2="285" y2="170" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="262" y="164" text-anchor="middle" font-size="11.5" font-weight="bold">1</text>
        <line x1="321" y1="79" x2="369" y2="109" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="350" y="88" text-anchor="middle" font-size="11.5">ε</text>
        <line x1="321" y1="161" x2="369" y2="131" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="350" y="158" text-anchor="middle" font-size="11.5">ε</text>
        <line x1="403" y1="120" x2="450" y2="120" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="427" y="114" text-anchor="middle" font-size="11.5">ε</text>
        <line x1="488" y1="120" x2="535" y2="120" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="512" y="114" text-anchor="middle" font-size="11.5" font-weight="bold">0</text>
        <line x1="573" y1="120" x2="620" y2="120" stroke="#0f172a" stroke-width="1.5" marker-end="url(#arr3b)"/><text x="597" y="114" text-anchor="middle" font-size="11.5" font-weight="bold">1</text>

        <path d="M 380 102 Q 262 10 145 102" fill="none" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#arr3b)"/>
        <text x="262" y="34" text-anchor="middle" font-size="11.5" fill="#1d4ed8" font-weight="bold">ε（回环）</text>
        <path d="M 70 137 Q 265 225 460 137" fill="none" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#arr3b)"/>
        <text x="265" y="206" text-anchor="middle" font-size="11.5" fill="#1d4ed8" font-weight="bold">ε（跳过 0 次循环）</text>
        """,
        caption="图 3-2：贯穿全讲的同一简单语言 L = {w | w 以 01 结尾} 对应的 Thompson NFA（对应 Lec03 Slide 14）",
        width=690, height=225
    )

    # SVG 3: Minimized DFA for (0|1)*01 (Slide 30)
    svg_min_01 = svg_figure(
        """
        <defs>
          <marker id="arr3c" markerWidth="7" markerHeight="5" refX="6" refY="2.5" orient="auto">
            <polygon points="0 0, 7 2.5, 0 5" fill="#0f172a"/>
          </marker>
        </defs>
        <line x1="30" y1="95" x2="78" y2="95" stroke="#0f172a" stroke-width="1.8" marker-end="url(#arr3c)"/>
        <circle cx="105" cy="95" r="24" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/><text x="105" y="99" text-anchor="middle" font-size="12" font-weight="bold">{U₀,U₂}</text>
        <path d="M 92 73 C 82 32, 128 32, 118 73" fill="none" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr3c)"/>
        <text x="105" y="40" text-anchor="middle" font-size="12" font-weight="bold">1</text>

        <circle cx="255" cy="95" r="24" fill="#fff" stroke="#0f172a" stroke-width="1.8"/><text x="255" y="99" text-anchor="middle" font-size="12" font-weight="bold">{U₁}</text>
        <path d="M 242 73 C 232 32, 278 32, 268 73" fill="none" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr3c)"/>
        <text x="255" y="40" text-anchor="middle" font-size="12" font-weight="bold">0</text>

        <circle cx="405" cy="95" r="24" fill="#dcfce7" stroke="#15803d" stroke-width="2"/>
        <circle cx="405" cy="95" r="19" fill="none" stroke="#15803d" stroke-width="1.5"/><text x="405" y="99" text-anchor="middle" font-size="12" font-weight="bold">{U₃}</text>

        <line x1="129" y1="95" x2="229" y2="95" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr3c)"/><text x="179" y="88" text-anchor="middle" font-size="12" font-weight="bold">0</text>
        <path d="M 277 85 Q 330 62 382 85" fill="none" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr3c)"/><text x="330" y="66" text-anchor="middle" font-size="12" font-weight="bold">1</text>
        <path d="M 382 105 Q 330 128 278 105" fill="none" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr3c)"/><text x="330" y="130" text-anchor="middle" font-size="12" font-weight="bold">0</text>
        <path d="M 392 117 Q 255 178 118 117" fill="none" stroke="#0f172a" stroke-width="1.6" marker-end="url(#arr3c)"/><text x="255" y="162" text-anchor="middle" font-size="12" font-weight="bold">1</text>
        """,
        caption="图 3-3：L = {w | w 以 01 结尾} 最小化后的 3 状态 DFA（{U₀, U₂} 合并为一个状态，对应 Lec03 Slide 30）",
        width=490, height=185
    )

    body = f"""
<!-- ==================== MODULE 1: 学习目标 ==================== -->
<h1>Lecture 03 · 词法分析：有限自动机与扫描器实现（Finite Automata）</h1>
<p><span class="source-tag">来源：Lec03 Lexical Analysis - Finite Automata.pptx（第 1–40 张幻灯片）</span> <span class="supp-tag">全部子集构造与最小化例题已由 Python 程序验算核对</span></p>

<h2 id="lec03-goals">1. 学习目标</h2>
<ul>
  <li>能够准确叙述 <strong>DFA</strong> 与 <strong>NFA</strong> 的五元组定义、状态转移机制及字符串接受/拒绝条件。</li>
  <li>能够使用 <strong>Thompson 构造法</strong>将任意正则表达式递归转化为等价的 ε-NFA。</li>
  <li>能够手工完整执行 <strong>{tex_inline(r"\varepsilon\text{-closure}")}</strong> 与<strong>子集构造算法（Subset Construction）</strong>，将 NFA 转化为 DFA 并明确标出每个 DFA 状态对应的 NFA 状态集及初态/接受态。</li>
  <li>能够执行 <strong>DFA 最小化划分算法</strong>，逐轮给出等价类拆分依据并合并等价状态。</li>
  <li>能够读懂并编写基于 DFA 状态转移表（<code>switch</code> + <code>while</code>）的词法扫描器代码，说明“回退字符（<code>resume_last_input</code>）”的作用。</li>
</ul>
{km_flow([
    ("正则表达式 RE", "(0|1)*01"),
    ("Thompson 构造", "递归搭积木得 ε-NFA"),
    ("子集构造算法", "ε-closure + move 得 DFA"),
    ("DFA 最小化", "按后继等价类迭代拆分"),
    ("扫描器代码实现", "switch 状态机 + 字符回退")
])}

<!-- ==================== MODULE 2: 前置知识 ==================== -->
<h2 id="lec03-prereq">2. 前置知识与课程衔接</h2>
<ul>
  <li>回顾 <a href="Lec02_Regular_Expression.html#lec02-re">Lec02</a>：正则语言、正则表达式的三类基本运算（并 {tex_inline("|")}、连接、Kleene 星号 {tex_inline("*")}）及运算符优先级；词法分析器需要回答“给定串是否为某 token 的合法 lexeme”。</li>
  <li><strong>贯穿主线语言约定</strong>：本讲选用同一个简单语言 {tex_inline(r"L = \{w \in \{0, 1\}^* \mid w \text{ 以 } 01 \text{ 结尾}\}")}（对应 RE 为 {tex_inline("(0|1)^*01")}，样例串：接受 <code>01</code>, <code>1001</code>；拒绝 {tex_inline(r"\varepsilon")}, <code>0</code>, <code>10</code>），完整串联“语言描述 → RE → NFA → 子集构造 DFA → 最小化 DFA”。</li>
  <li><strong>行政与提纲页留痕（Slide 1–2, 40）</strong>：封面、Outline（对应龙书第 3.6–3.7 节）与结束页。</li>
</ul>

<!-- ==================== MODULE 3: 主体讲解 ==================== -->
<h2 id="lec03-body">3. 主体精讲</h2>

<h3 id="lec03-dfa">3.1 确定性有限自动机 DFA（Slide 3–10） {ppt_btn("Lec03", 4)}</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：正则表达式擅长“生成”合法串，但编译器读到源码字符流时，需要一台“只向前看当前字符、占用固定有限状态”的机器，快速判定输入串是否属于目标 token。</p>
  <p><strong>2. 直觉理解</strong>：DFA 就像一台带指示灯的老式机械闸机：它只有有限个状态灯，每刷进一个字符，当前位置与字符唯一决定下一个亮起的灯；读完所有字符时，若停在“绿灯（双圆圈接受态）”，则放行接受。</p>
  <p><strong>3. 正式定义（Slide 4）</strong>：DFA 是一个五元组 {tex_inline(r"M = (Q, \Sigma, \delta, q_0, F)")}：</p>
  <ul>
    <li>{tex_inline("Q")}：有限状态集合（finite set of states）；</li>
    <li>{tex_inline(r"\Sigma")}：有限输入字母表（alphabet）；</li>
    <li>{tex_inline(r"\delta : Q \times \Sigma \to Q")}：状态转移函数（<strong>每个状态对每个输入符号有且仅有一个后继状态</strong>）；</li>
    <li>{tex_inline(r"q_0 \in Q")}：唯一初始状态（start / initial state，图中由指向它的无尾箭头表示）；</li>
    <li>{tex_inline(r"F \subseteq Q")}：接受/终态集合（accept / final states，图中画作双圆圈）。</li>
  </ul>
  <p><strong>4. 接受与拒绝条件（Slide 5–9）</strong>：对字符串 {tex_inline(r"s = s_0 s_1 \dots s_n")}，若存在状态序列 {tex_inline(r"q'_0, q'_1, \dots, q'_{n+1}")} 满足 {tex_inline(r"q'_0 = q_0")}、{tex_inline(r"\delta(q'_i, s_i) = q'_{i+1}")} 且 {tex_inline(r"q'_{n+1} \in F")}，则接受 {tex_inline("s")}；若读完后停在非接受态（如 <code>0110</code> 在图 3-1 停在 {tex_inline("q_0")}），或遇到不在 {tex_inline(r"\Sigma")} 的符号导致无路可走（如 <code>01a1</code>），则<strong>拒绝（reject）</strong>。</p>
</div>
{svg_dfa1}
<p><strong>追踪样例（Slide 5, 7）</strong>：输入 <code>01011</code>：{tex_inline(r"q_0 \xrightarrow{0} q_0 \xrightarrow{1} q_1 \xrightarrow{0} q_0 \xrightarrow{1} q_1 \xrightarrow{1} q_1 \in F")} → <strong>Accept</strong>。输入 <code>0110</code>：{tex_inline(r"q_0 \to q_0 \to q_1 \to q_1 \to q_0 \notin F")} → <strong>Reject</strong>。</p>

<p><strong>Slide 10 课堂四图识别练习完整解答（已逐图视觉核对）</strong>：</p>
<div class="table-wrap"><table>
  <thead><tr><th>图号</th><th>状态与接受态结构</th><th>所识别语言（英文描述 + 中文说明）</th></tr></thead>
  <tbody>
    <tr><td><strong>a</strong></td><td>{tex_inline("q_0")} 读 <code>0</code>→{tex_inline("q_1")}（自环 <code>0</code>，遇 <code>1</code> 进死态 {tex_inline("q_3")}）；读 <code>1</code>→{tex_inline("q_2")}（自环 <code>1</code>，遇 <code>0</code> 进死态 {tex_inline("q_3")}）；{tex_inline(r"F=\{q_1, q_2\}")}。</td><td>{tex_inline(r"0^+ \mid 1^+")}：由 1 个及以上全 <code>0</code> 或全 <code>1</code> 组成的非空串（不含 {tex_inline(r"\varepsilon")}，也不能 0、1 混杂）。</td></tr>
    <tr><td><strong>b</strong></td><td>{tex_inline(r"q_0 \in F")}（0 自环，1 跳 {tex_inline("q_1")}）；{tex_inline(r"q_1 \notin F")}（0 自环，1 回 {tex_inline("q_0")}）。</td><td>所有包含<strong>偶数个 <code>1</code></strong>（含 0 个 <code>1</code>）的二进制串。</td></tr>
    <tr><td><strong>c</strong></td><td>{tex_inline(r"q_0 \xrightarrow{1} q_1 \xrightarrow{0} q_2 \xrightarrow{0} q_3 \in F")}，并配回退边匹配最近后缀。</td><td>所有以 <strong><code>100</code> 结尾</strong>的二进制串（等价 RE：{tex_inline("(0|1)^*100")}）。</td></tr>
    <tr><td><strong>d</strong></td><td>{tex_inline(r"q_0 \in F")} 读 <code>0</code> 或 <code>1</code> 均进入非接受死态 {tex_inline("q_1")} 且不再返回。</td><td>仅包含<strong>空串 {tex_inline(r"\{\varepsilon\}")}</strong>（长度为 0 的语言）。</td></tr>
  </tbody>
</table></div>

<h3 id="lec03-nfa">3.2 非确定性有限自动机 NFA 与子集构造算法（Slide 11–20） {ppt_btn("Lec03", 11)}</h3>
<div class="concept-card">
  <p><strong>1. NFA 正式定义（Slide 11）</strong>：NFA 允许同一状态读同一符号转移到 0 个、1 个或多个状态，且允许不消耗任何输入字符的 <strong>{tex_inline(r"\varepsilon")}-转移（{tex_inline(r"\varepsilon")}-transitions / {tex_inline(r"\varepsilon")}-moves）</strong>。转移函数写作幂集映射：</p>
  {tex_display(r"\delta : Q \times (\Sigma \cup \{\varepsilon\}) \to \mathcal{P}(Q)")}
  <p><em>（注：原片 Slide 11 把 {tex_inline(r"\varepsilon")} 口头说成“被视作字母表符号”而写作 {tex_inline(r"Q \times \Sigma \to \mathcal{P}(Q)")}，严格理解 {tex_inline(r"\varepsilon")} 是不消耗输入字符的空转移标签，而非实际输入串中的符号。）</em></p>
  <p><strong>2. NFA / ε-NFA 的正式接受与拒绝条件</strong>：对输入串 {tex_inline("w")}，如果在自动机中<strong>存在至少一条</strong>从 {tex_inline("q_0")} 出发、按顺序消耗 {tex_inline("w")} 中各字符（中间可穿插任意次 {tex_inline(r"\varepsilon")} 转移）并最终停在某个接受态 {tex_inline(r"q_f \in F")} 的路径，则 NFA <strong>接受</strong> {tex_inline("w")}；反之，当且仅当<strong>所有可能分支</strong>要么在读完前卡死（无对应出边）、要么读完后全都停在非接受态时，NFA 才<strong>拒绝</strong> {tex_inline("w")}。</p>
  <ul>
    <li><strong>在图 3-2 NFA 上直观追踪</strong>：输入 <code>001</code> 时，NFA 有一条幸运分支：{tex_inline(r"q_0 \xrightarrow{\varepsilon} q_1 \xrightarrow{\varepsilon} q_2 \xrightarrow{0} q_4 \xrightarrow{\varepsilon} q_6 \xrightarrow{\varepsilon} q_7 \xrightarrow{0} q_8 \xrightarrow{1} q_9 \in F")}（虽然读第一个 <code>0</code> 时另一分支去 {tex_inline("q_8")} 后卡死，但只要存在一条到达 {tex_inline("q_9")} 的路径就接受！）；输入 <code>010</code> 时，所有分支最后最多到达 {tex_inline(r"\{q_1,q_2,q_3,q_4,q_6,q_7,q_8\}")}，无一到达 {tex_inline("q_9")}，故拒绝。</li>
  </ul>
  <p><strong>3. NFA 与 DFA 等价性（Slide 12）</strong>：每个 DFA 都是特例 NFA；反过来，任一 NFA 都可以通过<strong>子集构造算法（Subset Construction）</strong>转换成识别同一语言的 DFA（把 NFA 在任一时刻“可能同时处于的状态集合”打包成 DFA 的一个确定状态）。</p>
  <p><strong>4. 三个基础算子（Slide 13）</strong>：</p>
  <ul>
    <li>{tex_inline(r"\varepsilon\text{-closure}(q)")}：从状态 {tex_inline("q")} 出发仅通过 0 条或多条 {tex_inline(r"\varepsilon")} 边能到达的所有 NFA 状态集合（必含 {tex_inline("q")} 自身！）。</li>
    <li>{tex_inline(r"\varepsilon\text{-closure}(T) = \bigcup_{q \in T} \varepsilon\text{-closure}(q)")}：状态集合 {tex_inline("T")} 的 {tex_inline(r"\varepsilon")}-闭包。</li>
    <li>{tex_inline(r"\text{move}(T, a) = \bigcup_{q \in T} \delta(q, a)")}：从 {tex_inline("T")} 中任意状态出发，<strong>仅走一步标记为 {tex_inline("a")} 的边</strong>能到达的状态集合（注意：这一步先不做 {tex_inline(r"\varepsilon")}-闭包！）。</li>
  </ul>
</div>
{svg_nfa_01}

<h4>【构造阶段】子集构造算法 7 要素与完整手算例题（Slide 14–20）</h4>
<ul>
  <li><strong>输入/输出</strong>：输入 NFA {tex_inline(r"N = (Q, \Sigma, \delta, q_0, F)")}，输出等价 DFA {tex_inline(r"D = (Q', \Sigma, \delta', q'_0, F')")}。</li>
  <li><strong>初始化</strong>：计算 {tex_inline(r"U_0 = \varepsilon\text{-closure}(q_0)")} 作为 DFA 初态 {tex_inline("q'_0")}，加入未标记工作队列 {tex_inline("Q'")}。</li>
  <li><strong>迭代与终止</strong>：每次取出一个未标记状态 {tex_inline(r"T \in Q'")} 并标记；对每个 {tex_inline(r"a \in \Sigma")} 计算 {tex_inline(r"U = \varepsilon\text{-closure}(\text{move}(T, a))")}，若 {tex_inline(r"U \notin Q'")} 则将其作为新状态加入，并记 {tex_inline(r"\delta'(T, a) = U")}。当 {tex_inline("Q'")} 中再无未标记状态时终止（因为 {tex_inline(r"|\mathcal{P}(Q)| = 2^{|Q|}")} 有限，必终止）。</li>
  <li><strong>接受态与空集死状态判定</strong>：凡是<strong>包含至少一个原 NFA 接受态（{tex_inline(r"U \cap F \neq \emptyset")}）</strong>的 DFA 状态 {tex_inline("U")}，均为 DFA 接受态；若某一步 {tex_inline(r"\text{move}(T, a) = \emptyset")}，则 {tex_inline(r"U = \emptyset")}，若要构成全定义 DFA，需把 {tex_inline(r"\emptyset")} 作为“死状态（Trap State）”加入 {tex_inline("Q'")} 并对所有输入自环（Slide 14–20 例中每个状态都有出边，未出现 {tex_inline(r"\emptyset")}）。</li>
</ul>

<p><strong>Slide 14 算子热身与 Slide 16–20 完整逐步推演（图 3-2 NFA，{tex_inline("q_0")} 初态、{tex_inline("q_9")} 接受态）</strong>：</p>
<ul>
  <li>热身 1：{tex_inline(r"\varepsilon\text{-closure}(q_4) = \{q_4\} \cup \{q_6\} \cup \{q_1, q_7\} \cup \{q_2, q_3\} = \{q_1, q_2, q_3, q_4, q_6, q_7\}")}。</li>
  <li>热身 2：{tex_inline(r"\varepsilon\text{-closure}(\{q_0, q_8\}) = \varepsilon\text{-closure}(q_0) \cup \varepsilon\text{-closure}(q_8) = \{q_0, q_1, q_2, q_3, q_7, q_8\}")}。</li>
  <li>热身 3：{tex_inline(r"\text{move}(\varepsilon\text{-closure}(q_4), 0) = \delta(q_2, 0) \cup \delta(q_7, 0) = \{q_4, q_8\}")}。</li>
</ul>

<div class="table-wrap"><table>
  <thead><tr><th>迭代轮次</th><th>当前 DFA 状态 {tex_inline("T")} 及 NFA 成员来源</th><th>读 <code>0</code>：{tex_inline(r"\text{move}(T,0) \to \varepsilon\text{-closure}")}</th><th>读 <code>1</code>：{tex_inline(r"\text{move}(T,1) \to \varepsilon\text{-closure}")}</th><th>是否接受态</th></tr></thead>
  <tbody>
    <tr><td>初始化 &amp; 第 1 轮</td><td><strong>{tex_inline("U_0")}</strong> = {tex_inline(r"\{q_0, q_1, q_2, q_3, q_7\}")}<br><small>（{tex_inline(r"q_0 \xrightarrow{\varepsilon} q_1,q_7")}；{tex_inline(r"q_1 \xrightarrow{\varepsilon} q_2,q_3")}）</small></td><td>{tex_inline(r"\text{move} = \{q_4, q_8\}")}<br>闭包得 <strong>{tex_inline("U_1")}</strong> = {tex_inline(r"\{q_1,q_2,q_3,q_4,q_6,q_7,q_8\}")}（新！）</td><td>{tex_inline(r"\text{move} = \{q_5\}")}<br>闭包得 <strong>{tex_inline("U_2")}</strong> = {tex_inline(r"\{q_1,q_2,q_3,q_5,q_6,q_7\}")}（新！）</td><td>否（不含 {tex_inline("q_9")}；初态）</td></tr>
    <tr><td>第 2 轮</td><td><strong>{tex_inline("U_1")}</strong> = {tex_inline(r"\{q_1,q_2,q_3,q_4,q_6,q_7,q_8\}")}</td><td>{tex_inline(r"\text{move} = \{q_4, q_8\}")}<br>闭包仍为 <strong>{tex_inline("U_1")}</strong>（已有）</td><td>{tex_inline(r"\text{move} = \{q_5, q_9\}")}<br>闭包得 <strong>{tex_inline("U_3")}</strong> = {tex_inline(r"\{q_1,q_2,q_3,q_5,q_6,q_7,q_9\}")}（新！）</td><td>否</td></tr>
    <tr><td>第 3 轮</td><td><strong>{tex_inline("U_2")}</strong> = {tex_inline(r"\{q_1,q_2,q_3,q_5,q_6,q_7\}")}</td><td>{tex_inline(r"\text{move} = \{q_4, q_8\}")}<br>闭包得 <strong>{tex_inline("U_1")}</strong>（已有）</td><td>{tex_inline(r"\text{move} = \{q_5\}")}<br>闭包得 <strong>{tex_inline("U_2")}</strong>（已有）</td><td>否</td></tr>
    <tr><td>第 4 轮</td><td><strong>{tex_inline("U_3")}</strong> = {tex_inline(r"\{q_1,q_2,q_3,q_5,q_6,q_7,q_9\}")}</td><td>{tex_inline(r"\text{move} = \{q_4, q_8\}")}<br>闭包得 <strong>{tex_inline("U_1")}</strong>（已有）</td><td>{tex_inline(r"\text{move} = \{q_5\}")}<br>闭包得 <strong>{tex_inline("U_2")}</strong>（已有）</td><td><strong>是（含 {tex_inline("q_9")}！）</strong></td></tr>
  </tbody>
</table></div>
<p>第 4 轮结束后无未标记状态，算法终止！<strong>【使用阶段检验】</strong>：喂入 <code>1001</code>：{tex_inline(r"U_0 \xrightarrow{1} U_2 \xrightarrow{0} U_1 \xrightarrow{0} U_1 \xrightarrow{1} U_3 \in F'")}（接受）；喂入 <code>010</code>：{tex_inline(r"U_0 \xrightarrow{0} U_1 \xrightarrow{1} U_3 \xrightarrow{0} U_1 \notin F'")}（拒绝）。</p>

<h3 id="lec03-thompson">3.3 Thompson 构造法：从正则表达式到 NFA（Slide 21–27） {ppt_btn("Lec03", 21)}</h3>
<p>Thompson 构造法对 RE 递归按 5 条积木规则拼接 NFA（每块永远只有<strong>1 个新初态 {tex_inline("i")} 和 1 个新接受态 {tex_inline("f")}</strong>，确保复合时不会串线）：</p>
<ul>
  <li><strong>基础 {tex_inline(r"\varepsilon")} 与单字符 {tex_inline("a")}（Slide 22）</strong>：一条从 {tex_inline("i")} 到 {tex_inline("f")} 的 {tex_inline(r"\varepsilon")} 边（或 {tex_inline("a")} 边）。</li>
  <li><strong>选择 {tex_inline("r = s|t")}（Slide 23）</strong>：新建 {tex_inline("i")} 用两条 {tex_inline(r"\varepsilon")} 边分别连到 {tex_inline("i_s, i_t")}；{tex_inline("f_s, f_t")} 各自连 {tex_inline(r"\varepsilon")} 边汇入新建 {tex_inline("f")}。</li>
  <li><strong>连接 {tex_inline("r = st")}（Slide 24）</strong>：新建外层 {tex_inline(r"i \xrightarrow{\varepsilon} i_s")}、中间桥接 {tex_inline(r"f_s \xrightarrow{\varepsilon} i_t")}、出口 {tex_inline(r"f_t \xrightarrow{\varepsilon} f")}（部分简化版直接合并 {tex_inline("f_s")} 与 {tex_inline("i_t")}，本课件 Slide 24 采用显式 {tex_inline(r"\varepsilon")} 桥接）。</li>
  <li><strong>闭包 {tex_inline("r = s^*")}（Slide 25）</strong>：新建 {tex_inline(r"i \xrightarrow{\varepsilon} i_s")} 与 {tex_inline(r"f_s \xrightarrow{\varepsilon} f")}，再加两条关键 {tex_inline(r"\varepsilon")} 边：① <strong>向前跳过边 {tex_inline(r"i \xrightarrow{\varepsilon} f")}</strong>（实现 0 次）；② <strong>回环边 {tex_inline(r"f_s \xrightarrow{\varepsilon} i_s")}</strong>（实现多次重复）。</li>
</ul>
<p><strong>Slide 26 示例 <code>(01|0)*</code> 分步搭积木构造</strong>：</p>
<div class="table-wrap"><table>
  <thead><tr><th>构造层</th><th>子表达式</th><th>组合方式与状态变化</th></tr></thead>
  <tbody>
    <tr><td>第 1 层（原子）</td><td><code>0</code>、<code>1</code></td><td>各构造 2 状态基本块 {tex_inline(r"i \xrightarrow{a} f")}。</td></tr>
    <tr><td>第 2 层（连接）</td><td><code>01</code></td><td>将 <code>0</code> 的终态通过 {tex_inline(r"\varepsilon")} 桥接到 <code>1</code> 的初态（Slide 26 简省外层头尾，共 4 状态）。</td></tr>
    <tr><td>第 3 层（选择）</td><td><code>01|0</code></td><td>新建头节点以两条 {tex_inline(r"\varepsilon")} 边分叉到 <code>01</code> 与另一份 <code>0</code>，尾端以两条 {tex_inline(r"\varepsilon")} 边汇合到新终态。</td></tr>
    <tr><td>第 4 层（闭包）</td><td><code>(01|0)*</code></td><td>在 <code>01|0</code> 外再包新初态 {tex_inline("i")} 与新终态 {tex_inline("f")}，加跳过边 {tex_inline(r"i \xrightarrow{\varepsilon} f")} 与回环边 {tex_inline(r"f_{01|0} \xrightarrow{\varepsilon} i_{01|0}")}。</td></tr>
  </tbody>
</table></div>
<p><strong>Slide 27 课堂三道 RE→NFA→DFA 练习完整参考答案</strong>：</p>
{answer_details(f'''
<ul>
  <li><strong>① {tex_inline("(0|1)^*010")}（最小 4 状态 DFA）</strong>：令状态表示已匹配的后缀进度：{tex_inline("S_0")}（空/无进度，初态）、{tex_inline("S_1")}（刚读 <code>0</code>）、{tex_inline("S_2")}（刚读 <code>01</code>）、{tex_inline("S_3")}（刚读 <code>010</code>，接受态）。转移表：
    <code>S0: 0→S1, 1→S0</code>；<code>S1: 0→S1, 1→S2</code>；<code>S2: 0→S3, 1→S0</code>；<code>S3: 0→S1, 1→S2</code>（因 <code>010</code> 后读 <code>1</code> 可复用末尾 <code>01</code> 到 {tex_inline("S_2")}！）。</li>
  <li><strong>② {tex_inline("1(01|10)^*1")}（最小 5 状态 DFA，含死状态 {tex_inline("D")}）</strong>：初态 {tex_inline("S_0")}（需首字符 <code>1</code>：读 <code>1→S1</code>，读 <code>0→D</code>）；{tex_inline("S_1")}（等待块或结尾 <code>1</code>：读 <code>0→S2</code>，读 <code>1→S3</code>）；{tex_inline("S_2")}（刚读块首 <code>0</code>：读 <code>1→S1</code>，读 <code>0→D</code>）；{tex_inline("S_3")}（<strong>接受态</strong>，可作为结尾 <code>1</code> 或块首 <code>1</code>：读 <code>0→S1</code>，读 <code>1→D</code>）；{tex_inline("D")}（死状态：<code>0,1→D</code>）。</li>
  <li><strong>③ {tex_inline("(0^*|10)^*1")}（等价于 {tex_inline("(0|1)^*1")}，最小 2 状态 DFA）</strong>：内层 {tex_inline("0^*|10")} 经 {tex_inline("*")} 闭包可以生成任意由 <code>0</code> 与 <code>10</code> 组成的序列（等价于 {tex_inline("(0|10)^*")}），再接末尾 <code>1</code> 即匹配所有以 <code>1</code> 结尾的串！DFA 为：{tex_inline("S_0")}（初态，读 <code>0→S0, 1→S1</code>）、{tex_inline("S_1")}（接受态，读 <code>0→S0, 1→S1</code>）。</li>
</ul>
''', "点击展开 Slide 27 三道 RE→DFA 练习完整状态转移表")}

<h3 id="lec03-min">3.4 DFA 最小化算法（Slide 28–31） {ppt_btn("Lec03", 28)}</h3>
<div class="concept-card">
  <p><strong>1. 要解决的问题</strong>：子集构造得到的 DFA 往往有功能完全相同的冗余状态（如前述 {tex_inline("U_0")} 与 {tex_inline("U_2")}）。DFA 最小化能得到识别同一语言的<strong>状态数最少</strong>的唯一等价 DFA（同构意义下唯一）。</p>
  <p><strong>2. 算法规则（Slide 29）</strong>：① 初始划分 {tex_inline(r"P = \{F, Q \setminus F\}")}（若其中之一为空集则省去，<strong>绝对不可合并接受态与非接受态</strong>，因为空后缀 {tex_inline(r"\varepsilon")} 就能区分它们！）；② 对当前每个等价类组 {tex_inline("Y \\in P")}，若存在符号 {tex_inline(r"c \in \Sigma")} 使 {tex_inline(r"q, q' \in Y")} 的转移目标 {tex_inline(r"\delta(q, c)")} 与 {tex_inline(r"\delta(q', c)")} 落入 {tex_inline("P")} 的<strong>不同组</strong>，则 {tex_inline("q")} 与 {tex_inline("q'")} 必须拆分；③ 重复直至 {tex_inline("P")} 不再变化；④ 含原初态的组为新初态，含原接受态的组为新接受态。</p>
</div>
{svg_min_01}

{alert_box("warning", "原课件笔误勘误（Lec03 Slide 30）", f'''
<p>Slide 30 呈现 {tex_inline("U_0, U_1, U_2, U_3")} 最小化时存在两处小笔误：① 初始划分写为 <code>Initially, Q = {{{{U3}}, {{U0, U1, U2}}}}</code>，符号应为划分 <strong>{tex_inline("P")}</strong> 而非状态集 {tex_inline("Q")}；② 第 7 句写 <code>Different from U3</code>，上下文是在拆分 <code>{{U0, U1, U2}}</code> 并刚算出 <code>δ(U1,1)=U3</code> 而 <code>δ(U0,1)=δ(U2,1)=U2</code>，因此实指 <strong><code>U0</code> 和 <code>U2</code> 与 <code>U1</code> 行为不同</strong>（<code>U1</code> 读 1 进了 <code>{{U3}}</code> 组，故 <code>U1</code> 必须被拆出）。</p>
''')}

<p><strong>Slide 31 六状态 DFA（{tex_inline("q_0..q_5")}）完整最小化逐步验算（先建转移表，再逐轮拆分）</strong>：</p>
<div class="table-wrap"><table>
  <thead><tr><th>状态</th><th>是否接受态</th><th>读 <code>0</code></th><th>读 <code>1</code></th><th>第 0 轮所属组</th><th>第 1 轮签名 (组号@0, 组号@1) → 最终组</th></tr></thead>
  <tbody>
    <tr><td>{tex_inline("q_0")}（初态）</td><td><strong>是</strong></td><td>{tex_inline("q_1")}</td><td>{tex_inline("q_3")}</td><td>组 A = {tex_inline(r"\{q_0, q_3\}")}</td><td>(B, A) → <strong>保留在组 A {tex_inline(r"\{q_0, q_3\}")}</strong></td></tr>
    <tr><td>{tex_inline("q_3")}</td><td><strong>是</strong></td><td>{tex_inline("q_1")}</td><td>{tex_inline("q_3")}</td><td>组 A = {tex_inline(r"\{q_0, q_3\}")}</td><td>(B, A) → <strong>保留在组 A {tex_inline(r"\{q_0, q_3\}")}</strong></td></tr>
    <tr><td>{tex_inline("q_1")}</td><td>否</td><td>{tex_inline("q_4")}</td><td>{tex_inline("q_2")}</td><td>组 B = {tex_inline(r"\{q_1, q_2, q_4, q_5\}")}</td><td>(B, B) → <strong>组 B1 {tex_inline(r"\{q_1, q_2, q_5\}")}</strong></td></tr>
    <tr><td>{tex_inline("q_2")}</td><td>否</td><td>{tex_inline("q_4")}</td><td>{tex_inline("q_5")}</td><td>组 B = {tex_inline(r"\{q_1, q_2, q_4, q_5\}")}</td><td>(B, B) → <strong>组 B1 {tex_inline(r"\{q_1, q_2, q_5\}")}</strong></td></tr>
    <tr><td>{tex_inline("q_5")}</td><td>否</td><td>{tex_inline("q_4")}</td><td>{tex_inline("q_5")}</td><td>组 B = {tex_inline(r"\{q_1, q_2, q_4, q_5\}")}</td><td>(B, B) → <strong>组 B1 {tex_inline(r"\{q_1, q_2, q_5\}")}</strong></td></tr>
    <tr><td>{tex_inline("q_4")}</td><td>否</td><td>{tex_inline("q_3")}</td><td>{tex_inline("q_4")}</td><td>组 B = {tex_inline(r"\{q_1, q_2, q_4, q_5\}")}</td><td><strong>(A, B)</strong>（读 0 进接受组 A！）→ <strong>拆出为组 B2 {tex_inline(r"\{q_4\}")}</strong></td></tr>
  </tbody>
</table></div>
<p><strong>第 2 轮复检</strong>：对新划分 {tex_inline(r"P_1 = \{ \{q_0,q_3\}, \{q_1,q_2,q_5\}, \{q_4\} \}")}，再查 {tex_inline("q_1, q_2, q_5")} 在 {tex_inline("P_1")} 下的转移签名：三者读 <code>0</code> 全去组 <code>B2 ({{q4}})</code>、读 <code>1</code> 全留在组 <code>B1 ({{q1,q2,q5}})</code>，签名完全一致均为 <code>(B2, B1)</code>！因此划分不再变化，算法停止，最终得 <strong>3 个等价状态</strong>。</p>

<h3 id="lec03-impl">3.5 词法分析器代码实现与字符回退（Slide 32–39） {ppt_btn("Lec03", 33)}</h3>
{code_block("C 语言 DFA 词法扫描器核心循环（Lec03 Slide 33–39 附详细中文注释）", """
int state = 0;          // 初始化为 DFA 起始状态 q0
char c;
while (1) {
    c = nextchar();     // 从输入缓冲区读取下一个字符
    switch (state) {
        case 0:         // 当前处于非接受态 q0
            if (c == '0')       state = 1;  // 读 '0' 转移至接受态 q1
            else if (c == '1')  state = 0;  // 读 '1' 留在 q0
            else                error_recovery(); // 遇到非法分隔符/字符且尚未成词 -> 报错恢复
            break;
        case 1:         // 当前处于接受态 q1（已识别以 '0' 结尾的串）
            if (c == '0')       state = 1;  // 继续读 '0' 留在 q1（体现最长匹配！）
            else if (c == '1')  state = 0;  // 读 '1' 退回 q0（注意：现实最长匹配器需记录“上次经过的接受态”）
            else {
                resume_last_input(c); // 关键！该字符不属于当前 token（可能是 '+'、空格或 EOF），必须放回输入流供下一个 token 读取
                return some_token;    // 返回识别到的 token
            }
            break;
    }
}
""")}
<p><strong>Slide 39 要点</strong>：必须调用 <code>resume_last_input(c)</code>，否则界定当前词素结束的那个分界字符（如空格、运算符或文件结束符 EOF）会被“吞掉”，导致下一个 token 丢失首字符。</p>

<!-- ==================== MODULE 4: 易错点与诊断 ==================== -->
<h2 id="lec03-pitfalls">4. 易错点与错误诊断</h2>
<ol>
  <li><strong>求 {tex_inline(r"\varepsilon\text{-closure}(q)")} 漏掉 {tex_inline("q")} 自身，或走过了非 {tex_inline(r"\varepsilon")} 边</strong>：闭包永远包含出发状态本身，且只能沿着标记为 {tex_inline(r"\varepsilon")} 的有向边走 0 步或多步。</li>
  <li><strong>子集构造中忽略死状态 {tex_inline(r"\emptyset")}</strong>：若原 NFA 对某个输入符号没有任何出边（{tex_inline(r"\text{move}(T, a) = \emptyset")}），在需要构造完整转移表（Total DFA）时，必须把 {tex_inline(r"\emptyset")} 当成一个正常状态并在所有字母上自环，不可直接把表留空而误以为无需处理。</li>
  <li><strong>DFA 最小化时只看最终一步、不按轮迭代拆分</strong>：在较复杂的 DFA 中，第 1 轮看似相同的两个状态，可能在“拆出一个新组”后的第 2 轮才因指向不同的新组而分裂！务必验证到连续两轮划分完全相同才能停止。</li>
  <li><strong>误把最小化接受态设反</strong>：凡包含原接受态的等价类都是接受态；合并过程中永远不会出现“既有接受态又有非接受态”的组（第 0 轮已隔离）。</li>
</ol>

<!-- ==================== MODULE 5: 解题方法 ==================== -->
<h2 id="lec03-methods">5. 解题方法与标准作答步骤</h2>
<div class="concept-card">
  <h4>题型一：NFA → DFA（子集构造法）</h4>
  <ol>
    <li><strong>起手式</strong>：算出 {tex_inline(r"U_0 = \varepsilon\text{-closure}(q_0)")}，逐个列出其状态来源。</li>
    <li><strong>建表滚动扩展</strong>：画一张以 {tex_inline("U_i")} 为行、{tex_inline(r"\Sigma")} 各字符为列的空表；按队列顺序计算 {tex_inline(r"\text{move}(U_i, a)")}，再对结果取 {tex_inline(r"\varepsilon\text{-closure}")}，若是新集合就赋编号 {tex_inline("U_k")} 加入表尾。</li>
    <li><strong>终检</strong>：检查是否每一行每一列都已填满；标出初态 {tex_inline("U_0")} 和所有含原接受态的 {tex_inline("U_j")}。</li>
  </ol>
  <h4>题型二：DFA 最小化</h4>
  <ol>
    <li><strong>初分</strong>：{tex_inline(r"P_0 = \{F, Q \setminus F\}")}。</li>
    <li><strong>签名字典法</strong>：对组内每个状态，写出它在 {tex_inline("P_k")} 下读每个字符跳到哪个组号，形成元组签名；签名相同的保留在同一组，不同的拆成新组。</li>
    <li><strong>停止与作图</strong>：直到 {tex_inline("P_{k+1} = P_k")} 停止；把每组缩成 1 个顶点并照抄任意代表元的转移边。</li>
  </ol>
</div>

<!-- ==================== MODULE 6: 自测与练习 ==================== -->
<h2 id="lec03-quiz">6. 自测与练习（题答分离）</h2>

<p><strong>练习 1（概念辨析）</strong>：如果一个 DFA 共有 4 个状态，那么在它对应的 NFA 中至少需要多少个状态？如果一个 4 状态的 NFA 通过子集构造转成 DFA，新 DFA 最多可能有几个状态？</p>
{answer_details(f'''
<ul>
  <li>DFA 本身就是特例 NFA，因此对应的 NFA 至少只需 <strong>4 个状态</strong>（直接复用原 DFA 即可）。</li>
  <li>子集构造中每个 DFA 状态是 {tex_inline("Q")} 的一个子集，4 个元素的幂集共有 {tex_inline("2^4 = 16")} 个子集，故新 DFA 最多有 <strong>16 个状态</strong>（实际上从 {tex_inline("U_0")} 出发通常只有少量可达子集）。</li>
</ul>
''')}

<p><strong>练习 2（手算 Thompson 构造）</strong>：按 Slide 22–25 的标准 Thompson 构造法（含显式 {tex_inline(r"\varepsilon")} 桥接），描述为正则表达式 {tex_inline("(0|1)^*1")} 构造 ε-NFA 一共会生成多少个状态？</p>
{answer_details(f'''
<ul>
  <li>内层 <code>0</code>（2 状态）+ <code>1</code>（2 状态），合并为 <code>0|1</code> 新增 2 状态 = 6 状态；</li>
  <li>加 Kleene 星号 <code>(0|1)*</code> 新增 2 状态 = 8 状态；</li>
  <li>右侧 <code>1</code>（2 状态）与前面串联（Slide 24 为显式 {tex_inline(r"\varepsilon")} 桥接，另包新头尾 {tex_inline("i, f")} 共新增 2 状态，若直接桥接不包外层则 10 状态）：按 Slide 24 严格套模板再包 {tex_inline("i, f")} 得 <strong>12 个状态</strong>（工程/手算常见简省合并桥接节点写法可得 6–8 个状态，做题时按本讲 Slide 24 规则说明即可）。</li>
</ul>
''')}

<p><strong>练习 3（DFA 最小化，含两轮拆分检验）</strong>：对如下 4 状态 DFA（{tex_inline(r"\Sigma = \{0, 1\}")}，初态 {tex_inline("A")}，接受态 {tex_inline(r"F = \{D\}")}）执行最小化：<br/>
<code>δ(A,0)=B, δ(A,1)=A</code>；<code>δ(B,0)=C, δ(B,1)=A</code>；<code>δ(C,0)=C, δ(C,1)=D</code>；<code>δ(D,0)=B, δ(D,1)=A</code>。</p>
{answer_details(f'''
<ol>
  <li><strong>初始划分</strong>：{tex_inline(r"P_0 = \{ \{D\}, \{A, B, C\} \}")}（组 1={{D}}，组 2={{A,B,C}}）。</li>
  <li><strong>第 1 轮拆分 {{A, B, C}}</strong>：
    <ul>
      <li><code>A</code>: (B∈2, A∈2) = (2, 2)</li>
      <li><code>B</code>: (C∈2, A∈2) = (2, 2)</li>
      <li><code>C</code>: (C∈2, <strong>D∈1</strong>) = <strong>(2, 1)</strong> → <code>C</code> 拆出！</li>
    </ul>
    得 {tex_inline(r"P_1 = \{ \{D\}, \{A, B\}, \{C\} \}")}（组 1={{D}}，组 2={{A,B}}，组 3={{C}}）。
  </li>
  <li><strong>第 2 轮拆分 {{A, B}}</strong>（不可在此提前结束！）：
    <ul>
      <li><code>A</code>: (B∈2, A∈2) = (2, 2)</li>
      <li><code>B</code>: (<strong>C∈3</strong>, A∈2) = <strong>(3, 2)</strong> → <code>A</code> 与 <code>B</code> 也拆开了！</li>
    </ul>
    得 {tex_inline(r"P_2 = \{ \{D\}, \{A\}, \{B\}, \{C\} \}")}。
  </li>
  <li><strong>结论</strong>：4 个状态全部不可合并，该 DFA 已经是最简 DFA（实质识别以 <code>001</code> 结尾的串，需要记忆最近匹配进度）。</li>
</ol>
''')}

<p><strong>练习 4（代码诊断）</strong>：如果在 Slide 38 的词法分析器 <code>case 1</code> 的 <code>else</code> 分支中忘记写 <code>resume_last_input(c);</code>，输入串 <code>00+1</code> 会出现什么错误结果？</p>
{answer_details('''
<p>当读到 <code>'0', '0'</code> 时状态停在 <code>1</code>；接着读入 <code>'+'</code> 进入 <code>else</code> 分支返回第一个 token（<code>00</code>）。如果忘记 <code>resume_last_input('+')</code>，<code>'+'</code> 就被白白消耗掉了，主循环下次再识别 token 时直接读到 <code>'1'</code>，导致整个加号运算符神秘消失！</p>
''')}

<!-- ==================== MODULE 7: 快速复习 ==================== -->
<h2 id="lec03-quick">7. 快速复习速查表</h2>
<div class="table-wrap"><table>
  <thead><tr><th>算法 / 概念</th><th>核心操作公式与口诀</th></tr></thead>
  <tbody>
    <tr><td>DFA 接受判定</td><td>每步唯一确定转移，<strong>耗尽输入且停在 {tex_inline("F")} 内</strong>才接受；卡死或停在非 {tex_inline("F")} 即拒绝。</td></tr>
    <tr><td>NFA → DFA</td><td>初态 {tex_inline(r"U_0 = \varepsilon\text{-closure}(q_0)")}；后继 {tex_inline(r"U = \varepsilon\text{-closure}(\text{move}(T, a))")}；含任一原终态即终态。</td></tr>
    <tr><td>Thompson 构造</td><td><code>|</code> 用 4 条 {tex_inline(r"\varepsilon")} 并联；连接用 {tex_inline(r"\varepsilon")} 串联；<code>*</code> 加跳过 {tex_inline("i \\to f")} 与回环 {tex_inline("f_s \\to i_s")}。</td></tr>
    <tr><td>DFA 最小化</td><td>先分 {tex_inline(r"\{F, Q \setminus F\}")}；按各输入字符落入的组号元组拆分，直到不再变化。</td></tr>
  </tbody>
</table></div>

<!-- ==================== MODULE 8: 跨讲联系与全页覆盖核对 ==================== -->
<h2 id="lec03-links">8. 与其他 Lecture 的联系及全页覆盖核对</h2>
<ul>
  <li><strong>上承 <a href="Lec02_Regular_Expression.html">Lec02</a></strong>：把正则表达式转化为可执行的有限状态机。</li>
  <li><strong>下启 <a href="Lec04_Context_Free_Grammar.html">Lec04</a> &amp; <a href="Lec08_SLR_Parser_Construction.html">Lec08</a></strong>：NFA 子集构造的思想将在 Lec08 复现为“用 LR(0) 项目集构造 SLR DFA”，而 DFA 加栈将升级为 Lec04 的下推自动机（PDA）。</li>
</ul>
<div class="table-wrap"><table>
  <thead><tr><th>幻灯片范围</th><th>原片标题</th><th>本讲对应小节与处理说明</th></tr></thead>
  <tbody>
    <tr><td>Slide 1–2, 40</td><td>Cover / Outline / End</td><td>前置说明中留痕。</td></tr>
    <tr><td>Slide 3–10</td><td>Purpose / DFA / Exercise</td><td>对应 3.1 节：DFA 定义、<code>01011</code>/<code>0110</code> 追踪、Slide 10 四图解答。</td></tr>
    <tr><td>Slide 11–20</td><td>NFA / Equivalence / Conversion</td><td>对应 3.2 节：NFA 定义、算子定义、Slide 14 热身与 Slide 16–20 四轮完整子集构造。</td></tr>
    <tr><td>Slide 21–27</td><td>From Regular Expression to NFA / Exercises</td><td>对应 3.3 节：Thompson 5 条规则、<code>(01|0)*</code> 与 Slide 27 三题基准。</td></tr>
    <tr><td>Slide 28–31</td><td>DFA Minimization / Example / Exercise</td><td>对应 3.4 节：最小化规则、Slide 30 勘误与 Slide 31 六状态完整拆分表。</td></tr>
    <tr><td>Slide 32–39</td><td>Implementation</td><td>对应 3.5 节：C 扫描器完整带注释代码与字符回退分析。</td></tr>
  </tbody>
</table></div>
"""

    render_page(
        page_id="lec03",
        badge="Lec03",
        short_title="词法分析：有限自动机与扫描器实现",
        full_title="Lecture 03 有限自动机与扫描器实现",
        source_desc="Lec03 Lexical Analysis - Finite Automata.pptx（共 40 页）",
        body_html=body,
        ppt_decks=[{"tag": "Lec03", "label": "Lec03 · Finite Automata", "count": 40}],
        prev_page=("Lec02_Regular_Expression.html", "Lec02 正则表达式与正则定义"),
        next_page=("Lec04_Context_Free_Grammar.html", "Lec04 上下文无关文法与 PDA"),
        out_path=OUT_ROOT / "Lec03_Finite_Automata.html",
    )


if __name__ == "__main__":
    build_lec01()
    build_lec02()
    build_lec03()
    print("Batch 1 (Lec01-Lec03) built successfully.")
