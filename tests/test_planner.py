import unittest

from rift import LimitExceeded, Snapshot
from parallax import Probe, plan


class Adaptive(unittest.TestCase):
    def setUp(self):
        self.state = Snapshot.create(["left", "a", "b", "noise"], {})
        self.goal = {"any": [{"all": ["left", "a"]}, {"all": [{"not": "left"}, "b"]}]}
        self.probes = [Probe(name, name, 1 if name in ("left", "noise") else 2)
                       for name in self.state.diagram.names]

    def test_selects_an_adaptive_strategy(self):
        probes = self.probes + [Probe("direct", self.goal, 4)]
        policy = plan(self.state, self.goal, probes, budget=3)
        self.assertEqual((policy.probe.name, policy.worst), ("left", 3))
        self.assertEqual(policy.yes.probe.name, "a")
        self.assertEqual(policy.no.probe.name, "b")
        self.assertEqual(policy.report(tree=True)["no"]["no"]["status"], "false")
        self.assertEqual(plan(self.state, self.goal, reversed(probes)), policy)

    def test_no_spending_if_not_guaranteed(self):
        result = plan(self.state, self.goal, self.probes, budget=2)
        self.assertEqual((result.status, result.worst, result.probe), ("over_budget", 3, None))

    def test_indistinguishable_pair(self):
        result = plan(self.state, self.goal, self.probes[:2])
        self.assertEqual(result.status, "unobservable")
        a, b = result.blind_pair.values()
        self.assertEqual((a["left"], a["a"]), (b["left"], b["a"]))
        self.assertNotEqual(a["b"], b["b"])

    def test_no_guessing(self):
        self.assertEqual(plan(self.state, False, [], budget=0).status, "false")
        self.assertEqual(plan(self.state.assume("bad", False), True, []).status, "conflict")
        with self.assertRaises(ValueError):
            plan(self.state, True, self.probes * 2)
        with self.assertRaises(ValueError):
            plan(self.state, True, [], budget=True)
        with self.assertRaises(LimitExceeded):
            plan(self.state, self.goal, self.probes, max_states=2)
