import unittest
from run import cfg, Bench, trial, test, rules, mapping, pads, plan


class Tests(unittest.TestCase):
    def test_language(self):
        for s, k in test:
            self.assertEqual(rules(s), k)

    def test_negation(self):
        self.assertEqual(rules("Do not put red north and blue south."), "C")

    def test_blocked(self):
        self.assertFalse(
            plan({"red": pads["south"], "blue": pads["north"]}, mapping("A"))
        )
        self.assertFalse(plan({}, mapping("A")))

    def test_contact(self):
        w = Bench()
        try:
            for case in ["jam", "shift"]:
                for p, n in zip(cfg["policies"], [2, 1, 3]):
                    r = trial(w, 100, case, p, True)
                    self.assertEqual(r["attempts"], n)
                    self.assertEqual(r["success"], p == "adaptive")
                    if p == "adaptive":
                        for col in [11, 18]:
                            self.assertGreater(max(q[col] for q in w.frames), 0.09)
            self.assertEqual(trial(w, 100, "ambiguous", "adaptive")["attempts"], 0)
        finally:
            w.cam.close()
