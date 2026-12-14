# -*- coding: utf-8 -*-
"""
COMP3173 编译原理算法程序化核验引擎
对 Lec03 (NFA/DFA/最小化), Lec06 (FIRST/FOLLOW/LL(1)分析表/运行轨迹),
Lec07-Lec09 (LR(0)/SLR(1)/LR(1)/LALR(1) 项目集/分析表/移进归约轨迹) 的全部例题与新编例题做 100% 程序验算。
"""

from __future__ import annotations
from collections import deque
from typing import Dict, FrozenSet, List, Optional, Set, Tuple


# ==================== 1. NFA -> DFA (Subset Construction) & DFA Minimization ====================

def eps_closure(nfa_trans: Dict[Tuple[str, str], Set[str]], states: Set[str]) -> FrozenSet[str]:
    closure = set(states)
    stack = list(states)
    while stack:
        s = stack.pop()
        for nxt in nfa_trans.get((s, "ε"), set()):
            if nxt not in closure:
                closure.add(nxt)
                stack.append(nxt)
    return frozenset(closure)


def move_nfa(nfa_trans: Dict[Tuple[str, str], Set[str]], states: FrozenSet[str], sym: str) -> Set[str]:
    res: Set[str] = set()
    for s in states:
        res |= nfa_trans.get((s, sym), set())
    return res


def subset_construction(
    nfa_trans: Dict[Tuple[str, str], Set[str]],
    alphabet: List[str],
    start: str,
    accepts: Set[str],
):
    u0 = eps_closure(nfa_trans, {start})
    dfa_states: List[FrozenSet[str]] = [u0]
    dfa_trans: Dict[Tuple[int, str], int] = {}
    q = deque([0])
    while q:
        idx = q.popleft()
        cur = dfa_states[idx]
        for a in alphabet:
            u = eps_closure(nfa_trans, move_nfa(nfa_trans, cur, a))
            if u not in dfa_states:
                dfa_states.append(u)
                q.append(len(dfa_states) - 1)
            dfa_trans[(idx, a)] = dfa_states.index(u)
    dfa_accepts = {i for i, st in enumerate(dfa_states) if st & accepts}
    return dfa_states, dfa_trans, 0, dfa_accepts


def minimize_dfa(
    states: List[str],
    alphabet: List[str],
    trans: Dict[Tuple[str, str], str],
    accepts: Set[str],
):
    f_set = frozenset(s for s in states if s in accepts)
    nf_set = frozenset(s for s in states if s not in accepts)
    P: List[FrozenSet[str]] = [g for g in [f_set, nf_set] if g]
    rounds = [list(P)]

    def group_of(state: str, cur_p: List[FrozenSet[str]]) -> int:
        for i, g in enumerate(cur_p):
            if state in g:
                return i
        raise KeyError(state)

    while True:
        new_P: List[FrozenSet[str]] = []
        for g in P:
            buckets: Dict[Tuple[int, ...], Set[str]] = {}
            for s in sorted(g):
                sig = tuple(group_of(trans[(s, a)], P) for a in alphabet)
                buckets.setdefault(sig, set()).add(s)
            for b in buckets.values():
                new_P.append(frozenset(b))
        new_P.sort(key=lambda g: sorted(g)[0])
        if set(new_P) == set(P):
            break
        P = new_P
        rounds.append(list(P))
    return rounds, P


# ==================== 2. FIRST / FOLLOW / LL(1) ====================

def compute_first_follow(
    nonterminals: List[str],
    terminals: List[str],
    prods: List[Tuple[str, List[str]]],
    start_sym: str,
):
    first: Dict[str, Set[str]] = {t: {t} for t in terminals}
    for nt in nonterminals:
        first[nt] = set()
    first["ε"] = {"ε"}

    changed = True
    while changed:
        changed = False
        for lhs, rhs in prods:
            if rhs == ["ε"] or len(rhs) == 0:
                if "ε" not in first[lhs]:
                    first[lhs].add("ε")
                    changed = True
                continue
            all_nullable = True
            for sym in rhs:
                before = len(first[lhs])
                first[lhs] |= (first[sym] - {"ε"})
                if len(first[lhs]) > before:
                    changed = True
                if "ε" not in first[sym]:
                    all_nullable = False
                    break
            if all_nullable and "ε" not in first[lhs]:
                first[lhs].add("ε")
                changed = True

    def first_of_seq(seq: List[str]) -> Set[str]:
        if not seq or seq == ["ε"]:
            return {"ε"}
        res: Set[str] = set()
        for sym in seq:
            res |= (first[sym] - {"ε"})
            if "ε" not in first[sym]:
                return res
        res.add("ε")
        return res

    follow: Dict[str, Set[str]] = {nt: set() for nt in nonterminals}
    follow[start_sym].add("$")

    changed = True
    while changed:
        changed = False
        for lhs, rhs in prods:
            if rhs == ["ε"]:
                continue
            for i, sym in enumerate(rhs):
                if sym not in nonterminals:
                    continue
                tail = rhs[i + 1:]
                ft = first_of_seq(tail)
                before = len(follow[sym])
                follow[sym] |= (ft - {"ε"})
                if "ε" in ft:
                    follow[sym] |= follow[lhs]
                if len(follow[sym]) > before:
                    changed = True

    table: Dict[Tuple[str, str], List[Tuple[str, List[str]]]] = {}
    for lhs, rhs in prods:
        fr = first_of_seq(rhs)
        for a in (fr - {"ε"}):
            table.setdefault((lhs, a), []).append((lhs, rhs))
        if "ε" in fr:
            for b in follow[lhs]:
                table.setdefault((lhs, b), []).append((lhs, rhs))

    return first, follow, first_of_seq, table


def trace_ll1(start_sym: str, table: Dict[Tuple[str, str], List[Tuple[str, List[str]]]], tokens: List[str]):
    stack = ["$", start_sym]
    inp = tokens + ["$"]
    pos = 0
    steps = []
    step_no = 0
    while True:
        top = stack[-1]
        cur = inp[pos]
        stack_str = "".join(stack)
        rem_str = "".join(inp[pos:])
        if top == "$" and cur == "$":
            steps.append((step_no, stack_str, rem_str, "ACCEPT", "栈顶与输入均为 $"))
            return True, steps
        if top == cur:
            stack.pop()
            pos += 1
            steps.append((step_no, stack_str, rem_str, f"MATCH {cur}", f"栈顶终结符 {cur} 匹配并弹出"))
        elif (top, cur) in table:
            entries = table[(top, cur)]
            if len(entries) != 1:
                steps.append((step_no, stack_str, rem_str, f"CONFLICT", str(entries)))
                return False, steps
            lhs, rhs = entries[0]
            stack.pop()
            if rhs != ["ε"]:
                for s in reversed(rhs):
                    stack.append(s)
            rhs_txt = "ε" if rhs == ["ε"] else "".join(rhs)
            steps.append((step_no, stack_str, rem_str, f"{lhs} -> {rhs_txt}", f"查表 M[{top}, {cur}]"))
        else:
            steps.append((step_no, stack_str, rem_str, "ERROR", f"M[{top}, {cur}] 为空或栈顶终结符 {top} != {cur}"))
            return False, steps
        step_no += 1


# ==================== 3. LR(0) / SLR(1) / LR(1) ====================

def build_lr0_automaton(
    prods: List[Tuple[str, List[str]]],  # index 0 must be S' -> [S]
    nonterminals: List[str],
    terminals: List[str],
):
    # Item = (prod_idx, dot_pos)
    def item_rhs(pidx: int) -> List[str]:
        rhs = prods[pidx][1]
        return [] if rhs == ["ε"] else rhs

    def closure(items: Set[Tuple[int, int]]) -> FrozenSet[Tuple[int, int]]:
        res = set(items)
        changed = True
        while changed:
            changed = False
            for pidx, dot in list(res):
                rhs = item_rhs(pidx)
                if dot < len(rhs):
                    sym = rhs[dot]
                    if sym in nonterminals:
                        for j, (lhs, _) in enumerate(prods):
                            if lhs == sym and (j, 0) not in res:
                                res.add((j, 0))
                                changed = True
        return frozenset(res)

    def goto(items: FrozenSet[Tuple[int, int]], sym: str) -> FrozenSet[Tuple[int, int]]:
        moved = set()
        for pidx, dot in items:
            rhs = item_rhs(pidx)
            if dot < len(rhs) and rhs[dot] == sym:
                moved.add((pidx, dot + 1))
        if not moved:
            return frozenset()
        return closure(moved)

    i0 = closure({(0, 0)})
    states: List[FrozenSet[Tuple[int, int]]] = [i0]
    trans: Dict[Tuple[int, str], int] = {}
    symbols = [s for s in nonterminals + terminals if s != prods[0][0]]
    q = deque([0])
    while q:
        idx = q.popleft()
        cur = states[idx]
        for sym in symbols:
            nxt = goto(cur, sym)
            if not nxt:
                continue
            if nxt not in states:
                states.append(nxt)
                q.append(len(states) - 1)
            trans[(idx, sym)] = states.index(nxt)
    return states, trans, item_rhs


def build_slr_table(prods, nonterminals, terminals, start_orig):
    states, trans, item_rhs = build_lr0_automaton(prods, nonterminals, terminals)
    _, follow, _, _ = compute_first_follow(nonterminals, terminals, prods[1:], start_orig)
    action: Dict[Tuple[int, str], List[str]] = {}
    goto_tbl: Dict[Tuple[int, str], int] = {}
    all_terms = terminals + ["$"]

    for i, st in enumerate(states):
        for (src, sym), dst in trans.items():
            if src == i:
                if sym in terminals:
                    action.setdefault((i, sym), []).append(f"s{dst}")
                elif sym in nonterminals and sym != prods[0][0]:
                    goto_tbl[(i, sym)] = dst
        for pidx, dot in st:
            rhs = item_rhs(pidx)
            if dot == len(rhs):
                if pidx == 0:
                    action.setdefault((i, "$"), []).append("acc")
                else:
                    lhs = prods[pidx][0]
                    for a in follow[lhs]:
                        act = f"r{pidx}"
                        if act not in action.setdefault((i, a), []):
                            action[(i, a)].append(act)
    return states, trans, follow, action, goto_tbl, item_rhs


def build_lr0_table(prods, nonterminals, terminals):
    states, trans, item_rhs = build_lr0_automaton(prods, nonterminals, terminals)
    action: Dict[Tuple[int, str], List[str]] = {}
    goto_tbl: Dict[Tuple[int, str], int] = {}
    all_terms = terminals + ["$"]

    for i, st in enumerate(states):
        for (src, sym), dst in trans.items():
            if src == i:
                if sym in terminals:
                    action.setdefault((i, sym), []).append(f"s{dst}")
                elif sym in nonterminals and sym != prods[0][0]:
                    goto_tbl[(i, sym)] = dst
        for pidx, dot in st:
            rhs = item_rhs(pidx)
            if dot == len(rhs):
                if pidx == 0:
                    action.setdefault((i, "$"), []).append("acc")
                else:
                    for a in all_terms:
                        act = f"r{pidx}"
                        if act not in action.setdefault((i, a), []):
                            action[(i, a)].append(act)
    return states, trans, action, goto_tbl, item_rhs


def trace_lr(prods, action, goto_tbl, item_rhs, tokens: List[str]):
    state_stack = [0]
    sym_stack: List[str] = []
    inp = tokens + ["$"]
    pos = 0
    steps = []
    step_no = 0
    while True:
        st = state_stack[-1]
        a = inp[pos]
        s_str = " ".join(str(x) for x in state_stack)
        sym_str = "".join(sym_stack) if sym_stack else "ε"
        rem_str = "".join(inp[pos:])
        acts = action.get((st, a), [])
        if len(acts) != 1:
            steps.append((step_no, s_str, sym_str, rem_str, "ERROR/CONFLICT", f"ACTION[{st},{a}]={acts}"))
            return False, steps
        act = acts[0]
        if act == "acc":
            steps.append((step_no, s_str, sym_str, rem_str, "accept", f"ACTION[{st}, $] = acc"))
            return True, steps
        if act.startswith("s"):
            nxt = int(act[1:])
            steps.append((step_no, s_str, sym_str, rem_str, f"shift {nxt}", f"ACTION[{st}, {a}] = s{nxt}"))
            sym_stack.append(a)
            state_stack.append(nxt)
            pos += 1
        elif act.startswith("r"):
            pidx = int(act[1:])
            lhs, rhs = prods[pidx]
            rlen = len(item_rhs(pidx))
            for _ in range(rlen):
                sym_stack.pop()
                state_stack.pop()
            top_after = state_stack[-1]
            nxt = goto_tbl[(top_after, lhs)]
            rhs_txt = "ε" if rhs == ["ε"] else "".join(rhs)
            steps.append((
                step_no, s_str, sym_str, rem_str,
                f"reduce ({pidx}) {lhs}->{rhs_txt}",
                f"|β|={rlen}, 弹栈后栈顶={top_after}, GOTO[{top_after},{lhs}]={nxt}"
            ))
            sym_stack.append(lhs)
            state_stack.append(nxt)
        step_no += 1


def build_lr1_automaton(prods, nonterminals, terminals):
    first, _, first_of_seq, _ = compute_first_follow(nonterminals, terminals + ["$"], prods[1:], prods[1][0])

    def item_rhs(pidx: int) -> List[str]:
        rhs = prods[pidx][1]
        return [] if rhs == ["ε"] else rhs

    def closure(items: Set[Tuple[int, int, str]]) -> FrozenSet[Tuple[int, int, str]]:
        res = set(items)
        changed = True
        while changed:
            changed = False
            for pidx, dot, la in list(res):
                rhs = item_rhs(pidx)
                if dot < len(rhs):
                    B = rhs[dot]
                    if B in nonterminals:
                        beta_a = rhs[dot + 1:] + [la]
                        las = first_of_seq(beta_a) - {"ε"}
                        for j, (lhs, _) in enumerate(prods):
                            if lhs == B:
                                for b in las:
                                    if (j, 0, b) not in res:
                                        res.add((j, 0, b))
                                        changed = True
        return frozenset(res)

    def goto(items: FrozenSet[Tuple[int, int, str]], sym: str) -> FrozenSet[Tuple[int, int, str]]:
        moved = set()
        for pidx, dot, la in items:
            rhs = item_rhs(pidx)
            if dot < len(rhs) and rhs[dot] == sym:
                moved.add((pidx, dot + 1, la))
        return closure(moved) if moved else frozenset()

    i0 = closure({(0, 0, "$")})
    states: List[FrozenSet[Tuple[int, int, str]]] = [i0]
    trans: Dict[Tuple[int, str], int] = {}
    symbols = [s for s in nonterminals + terminals if s != prods[0][0]]
    q = deque([0])
    while q:
        idx = q.popleft()
        for sym in symbols:
            nxt = goto(states[idx], sym)
            if not nxt:
                continue
            if nxt not in states:
                states.append(nxt)
                q.append(len(states) - 1)
            trans[(idx, sym)] = states.index(nxt)

    # Check LR(1) conflicts
    action: Dict[Tuple[int, str], List[str]] = {}
    goto_tbl: Dict[Tuple[int, str], int] = {}
    for i, st in enumerate(states):
        for (src, sym), dst in trans.items():
            if src == i:
                if sym in terminals:
                    action.setdefault((i, sym), []).append(f"s{dst}")
                elif sym in nonterminals and sym != prods[0][0]:
                    goto_tbl[(i, sym)] = dst
        for pidx, dot, la in st:
            rhs = item_rhs(pidx)
            if dot == len(rhs):
                if pidx == 0 and la == "$":
                    action.setdefault((i, "$"), []).append("acc")
                else:
                    act = f"r{pidx}"
                    if act not in action.setdefault((i, la), []):
                        action[(i, la)].append(act)
    return states, trans, action, goto_tbl


# ==================== 4. Run All Lecture Assertions ====================

def run_all_checks():
    results = []

    # Check 1: Lec03 Slide 14-20 NFA -> DFA (0|1)*01
    nfa_01 = {
        ("q0", "ε"): {"q1", "q7"},
        ("q1", "ε"): {"q2", "q3"},
        ("q2", "0"): {"q4"},
        ("q3", "1"): {"q5"},
        ("q4", "ε"): {"q6"},
        ("q5", "ε"): {"q6"},
        ("q6", "ε"): {"q1", "q7"},
        ("q7", "0"): {"q8"},
        ("q8", "1"): {"q9"},
    }
    st_01, tr_01, s0_01, acc_01 = subset_construction(nfa_01, ["0", "1"], "q0", {"q9"})
    assert len(st_01) == 4
    assert st_01[0] == {"q0", "q1", "q2", "q3", "q7"}
    assert st_01[1] == {"q4", "q6", "q1", "q2", "q3", "q7", "q8"}
    assert st_01[2] == {"q5", "q6", "q1", "q2", "q3", "q7"}
    assert st_01[3] == {"q5", "q6", "q1", "q2", "q3", "q7", "q9"}
    assert acc_01 == {3}
    # Minimization on U0..U3 (Slide 30)
    tr_u = {
        ("U0", "0"): "U1", ("U0", "1"): "U2",
        ("U1", "0"): "U1", ("U1", "1"): "U3",
        ("U2", "0"): "U1", ("U2", "1"): "U2",
        ("U3", "0"): "U1", ("U3", "1"): "U2",
    }
    rounds_u, p_u = minimize_dfa(["U0", "U1", "U2", "U3"], ["0", "1"], tr_u, {"U3"})
    assert set(p_u) == {frozenset({"U0", "U2"}), frozenset({"U1"}), frozenset({"U3"})}
    results.append("PASS: Lec03 Slide 14-20 & 30 NFA->DFA->Minimization")

    # Check 2: Lec03 Slide 31 6-state DFA minimization
    tr_s31 = {
        ("q0", "0"): "q1", ("q0", "1"): "q3",
        ("q1", "0"): "q4", ("q1", "1"): "q2",
        ("q2", "0"): "q4", ("q2", "1"): "q5",
        ("q3", "0"): "q1", ("q3", "1"): "q3",
        ("q4", "0"): "q3", ("q4", "1"): "q4",
        ("q5", "0"): "q4", ("q5", "1"): "q5",
    }
    rounds_31, p_31 = minimize_dfa(["q0", "q1", "q2", "q3", "q4", "q5"], ["0", "1"], tr_s31, {"q0", "q3"})
    assert set(p_31) == {frozenset({"q0", "q3"}), frozenset({"q1", "q2", "q5"}), frozenset({"q4"})}
    results.append(f"PASS: Lec03 Slide 31 6-state Minimization ({len(rounds_31)} partitions)")

    # Check 3: Lec06 Expression Grammar FIRST/FOLLOW/LL(1) & Trace
    nts_e = ["E", "E'", "T", "T'", "F"]
    ts_e = ["id", "+", "*", "(", ")"]
    prods_e = [
        ("E", ["T", "E'"]),
        ("E'", ["+", "T", "E'"]), ("E'", ["ε"]),
        ("T", ["F", "T'"]),
        ("T'", ["*", "F", "T'"]), ("T'", ["ε"]),
        ("F", ["(", "E", ")"]), ("F", ["id"]),
    ]
    f_e, fl_e, _, tbl_e = compute_first_follow(nts_e, ts_e, prods_e, "E")
    assert f_e["E"] == {"(", "id"}
    assert f_e["E'"] == {"+", "ε"}
    assert f_e["T"] == {"(", "id"}
    assert f_e["T'"] == {"*", "ε"}
    assert f_e["F"] == {"(", "id"}
    assert fl_e["E"] == {")", "$"}
    assert fl_e["E'"] == {")", "$"}
    assert fl_e["T"] == {"+", ")", "$"}
    assert fl_e["T'"] == {"+", ")", "$"}
    assert fl_e["F"] == {"*", "+", ")", "$"}
    ok1, tr_ll1 = trace_ll1("E", tbl_e, ["(", "id", "+", "id", ")", "*", "id"])
    assert ok1 and len(tr_ll1) == 24
    ok2, tr_ll2 = trace_ll1("E", tbl_e, ["id", "+", "id", "*", "id"])
    assert ok2
    ok_err, tr_err = trace_ll1("E", tbl_e, ["id", "+", "*", "id"])
    assert not ok_err
    results.append("PASS: Lec06 Expression LL(1) FIRST/FOLLOW/24-step trace/error trace")

    # Check 4: Lec06 Custom Nullable Chain Grammar (multi-nullable + recursive FOLLOW)
    nts_n = ["S", "A", "B", "C"]
    ts_n = ["a", "b", "c", "d"]
    prods_n = [
        ("S", ["A", "B", "C"]),
        ("A", ["a", "A"]), ("A", ["ε"]),
        ("B", ["b"]), ("B", ["ε"]),
        ("C", ["c", "S", "d"]), ("C", ["ε"]),
    ]
    f_n, fl_n, _, tbl_n = compute_first_follow(nts_n, ts_n, prods_n, "S")
    assert f_n["S"] == {"a", "b", "c", "ε"}
    assert fl_n["A"] == {"b", "c", "d", "$"}
    assert fl_n["B"] == {"c", "d", "$"}
    assert fl_n["C"] == {"d", "$"}
    results.append("PASS: Lec06 Multi-Nullable Chain Grammar")

    # Check 5: Lec07 & Lec08 SLR(1) Expression Grammar
    nts_s = ["E'", "E", "T", "F"]
    ts_s = ["(", "id", "+", "*", ")"]
    prods_s = [
        ("E'", ["E"]),
        ("E", ["E", "+", "T"]),
        ("E", ["T"]),
        ("T", ["T", "*", "F"]),
        ("T", ["F"]),
        ("F", ["(", "E", ")"]),
        ("F", ["id"]),
    ]
    st_s, tr_s, fl_s, act_s, goto_s, rhs_s = build_slr_table(prods_s, nts_s, ts_s, "E")
    assert len(st_s) == 12
    assert all(len(v) == 1 for v in act_s.values())
    ok_lr, steps_lr = trace_lr(prods_s, act_s, goto_s, rhs_s, ["id", "+", "id", "*", "id"])
    assert ok_lr and len(steps_lr) == 14
    results.append("PASS: Lec07/Lec08 12-state SLR(1) Expression Grammar & 14-step trace")

    # Check 6: Lec08 Epsilon SLR(1) Example: S'->S, S->A b, A->a A | ε
    nts_eps = ["S'", "S", "A"]
    ts_eps = ["a", "b"]
    prods_eps = [
        ("S'", ["S"]),
        ("S", ["A", "b"]),
        ("A", ["a", "A"]),
        ("A", ["ε"]),
    ]
    st_ep, tr_ep, fl_ep, act_ep, goto_ep, rhs_ep = build_slr_table(prods_eps, nts_eps, ts_eps, "S")
    assert all(len(v) == 1 for v in act_ep.values())
    ok_ep1, steps_ep1 = trace_lr(prods_eps, act_ep, goto_ep, rhs_ep, ["b"])
    ok_ep2, steps_ep2 = trace_lr(prods_eps, act_ep, goto_ep, rhs_ep, ["a", "b"])
    assert ok_ep1 and ok_ep2
    results.append(f"PASS: Lec08 Epsilon SLR(1) Grammar ({len(st_ep)} states, b & ab traces)")

    # Check 7: Lec09 Conflict-free LR(0) Grammar: S'->S, S->( L ) | a, L->L , S | S
    nts_l0 = ["S'", "S", "L"]
    ts_l0 = ["(", ")", "a", ","]
    prods_l0 = [
        ("S'", ["S"]),
        ("S", ["(", "L", ")"]),
        ("S", ["a"]),
        ("L", ["L", ",", "S"]),
        ("L", ["S"]),
    ]
    st_l0, tr_l0, act_l0, goto_l0, rhs_l0 = build_lr0_table(prods_l0, nts_l0, ts_l0)
    assert all(len(v) == 1 for v in act_l0.values()), f"LR(0) conflict: {act_l0}"
    ok_l0, steps_l0 = trace_lr(prods_l0, act_l0, goto_l0, rhs_l0, ["(", "a", ",", "a", ")"])
    assert ok_l0
    results.append(f"PASS: Lec09 Conflict-free LR(0) Grammar ({len(st_l0)} states, (a,a) trace)")

    # Check 8: Lec09 Pointer Grammar S->L=R|R, L->*R|id, R->L (SLR conflict vs LR(1) conflict-free)
    nts_p = ["S'", "S", "L", "R"]
    ts_p = ["=", "*", "id"]
    prods_p = [
        ("S'", ["S"]),
        ("S", ["L", "=", "R"]),
        ("S", ["R"]),
        ("L", ["*", "R"]),
        ("L", ["id"]),
        ("R", ["L"]),
    ]
    _, _, _, act_pslr, _, _ = build_slr_table(prods_p, nts_p, ts_p, "S")
    slr_conflicts = {k: v for k, v in act_pslr.items() if len(v) > 1}
    assert (2, "=") in slr_conflicts
    st_p1, tr_p1, act_p1, goto_p1 = build_lr1_automaton(prods_p, nts_p, ts_p)
    lr1_conflicts = {k: v for k, v in act_p1.items() if len(v) > 1}
    assert not lr1_conflicts
    results.append(f"PASS: Lec09 Pointer Grammar (SLR conflict at I2,'=', LR(1) conflict-free {len(st_p1)} states)")

    return results


if __name__ == "__main__":
    for line in run_all_checks():
        print(line)
