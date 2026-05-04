"""Independent explicit-world policy search on the three-variable cube."""

import itertools
import unittest

from parallax import Probe, plan
from rift import Snapshot

NAMES = "abc"
COSTS = dict(a=2, b=1, c=3)
WORLDS = [dict(zip(NAMES, bits)) for bits in itertools.product([False, True], repeat=3)]


def oracle(rows, remaining, truth):
    if len({truth[i] for i in rows}) == 1:
        return 0
    return min(COSTS[test] + max(
        oracle([i for i in rows if WORLDS[i][test] == branch], remaining - {test}, truth)
        for branch in [False, True]) for test in remaining)


def expr(truth):
    return {"any": [
        {"all": [name if bit else {"not": name} for name, bit in world.items()]}
        for world, positive in zip(WORLDS, truth) if positive
    ]} if any(truth) else False


class Exhaustive(unittest.TestCase):
    def test_all_three_input_functions(self):
        state = Snapshot.create(list(NAMES), {})
        probes = [Probe(k, k, v) for k, v in COSTS.items()]
        for truth in itertools.product([False, True], repeat=8):
            result = plan(state, expr(truth), probes)
            self.assertEqual(result.worst, oracle(range(8), set(NAMES), truth))
            costs = []
            for world, target in zip(WORLDS, truth):
                step = result
                spent = 0
                while step.probe:
                    spent += step.probe.cost
                    step = step.yes if world[step.probe.name] else step.no
                self.assertEqual(step.status, str(target).lower())
                costs.append(spent)
            self.assertEqual(max(costs), result.worst)
