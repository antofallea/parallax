"""Exact adaptive binary tests with an adversarial outcome order."""

from dataclasses import dataclass
from functools import cache

from rift import LimitExceeded, Snapshot, compile_expr

from .probes import Probe


@dataclass(frozen=True)
class Decision:
    status: str
    worlds: int
    worst: int | None
    probe: Probe | None = None
    yes: "Decision | None" = None
    no: "Decision | None" = None
    blind_pair: dict | None = None

    def report(self, *, tree=False):
        result = dict(status=self.status, worlds=self.worlds, worst=self.worst)
        if self.probe:
            result.update(probe=self.probe.name, cost=self.probe.cost, prompt=self.probe.prompt)
            if tree:
                result.update(yes=self.yes.report(tree=True), no=self.no.report(tree=True))
        if self.blind_pair:
            result["blind_pair"] = self.blind_pair
        return result


def plan(state: Snapshot, goal, probes, *, budget: int | None = None,
         max_states: int = 12_000) -> Decision:
    """Minimize the largest sum of prices on a feasible path to an answer."""
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("budget must be a nonnegative integer")
    probes = tuple(probes)
    if len({p.name for p in probes}) != len(probes):
        raise ValueError("duplicate probe name")
    if len(probes) > 12:
        raise LimitExceeded("at most 12 probes per plan")
    d = state.diagram
    target = compile_expr(d, goal)
    tests = [(p, compile_expr(d, p.expr)) for p in probes]
    visited = 0

    @cache
    def solve(root):
        nonlocal visited
        visited += 1
        if visited > max_states:
            raise LimitExceeded("planner state limit exceeded")
        if not root:
            return Decision("conflict", 0, None)
        size = d.count(root)
        yes = d.both(root, target)
        if yes == root or not yes:
            return Decision("true" if yes else "false", size, 0)
        best = None
        best_key = None
        for probe, term in tests:
            positive = d.both(root, term)
            if positive in (0, root):
                continue
            negative = d.ite(term, 0, root)
            left, right = solve(positive), solve(negative)
            for child in (left, right):
                if child.status == "unobservable":
                    # An indistinguishable pair survives every other policy too.
                    return Decision("unobservable", size, None, blind_pair=child.blind_pair)
            worst = probe.cost + max(left.worst, right.worst)
            key = worst, probe.cost, probe.name
            if best_key is None or key < best_key:
                best = Decision("ask", size, worst, probe, left, right)
                best_key = key
        if best:
            return best
        return Decision("unobservable", size, None, blind_pair={
            "yes": d.witness(yes), "no": d.witness(d.ite(target, 0, root)),
        })

    result = solve(state.root)
    if budget is not None and result.worst is not None and result.worst > budget:
        return Decision("over_budget", result.worlds, result.worst)
    return result
