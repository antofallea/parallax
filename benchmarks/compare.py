"""Compare adaptive and fixed measurements on the included case."""

import itertools
import json
from pathlib import Path

from rift import Snapshot, loads
from parallax import plan, read_probes


def compare():
    data = loads(Path("examples/echo.json").read_text("utf-8"))
    state = Snapshot.create(data["atoms"], data["rules"])
    goal = data["questions"]["archive"]
    tests = read_probes(data["probes"])
    adaptive = plan(state, goal, tests)

    def complete(branch, fixed):
        if branch.ask(goal)["status"] != "split":
            return True
        if not fixed:
            return False
        probe, *rest = fixed
        return all(complete(branch.assume(probe.name, probe.expr, bit), rest)
                   for bit in (True, False))

    cost, names = min(
        (sum(p.cost for p in group), [p.name for p in group])
        for length in range(len(tests) + 1)
        for group in itertools.combinations(tests, length)
        if complete(state, group)
    )
    return {"case": "echo", "units": "synthetic credits",
            "best_fixed": {"cost": cost, "probes": names},
            "adaptive": adaptive.report(tree=True)}


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, ensure_ascii=False))
