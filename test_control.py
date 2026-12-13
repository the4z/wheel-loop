import unittest
from math import exp

import numpy as np
from control import MODES, Controller, Motor, metrics, simulate


class LoopTests(unittest.TestCase):
    def test_limits(self):
        for mode in MODES:
            pi = Controller(mode)
            for e in (100, -100, 20, -50, 0):
                self.assertLessEqual(abs(pi.update(e, 0.01)[0]), 1)

    def test_clamp_both_signs(self):
        pi = Controller("Clamp")
        for e in (100, -100):
            pi.update(e, 0.01)
            self.assertEqual(pi.integral, 0)

    def test_unwind(self):
        pi = Controller("Clamp", integral=2)
        pi.update(-2, 0.01)
        self.assertLess(pi.integral, 2)

    def test_linear_regime(self):
        outputs = [Controller(m).update(2, 0.01) for m in MODES]
        self.assertEqual(len(set(outputs)), 1)

    def test_exact_step(self):
        self.assertAlmostEqual(
            Motor(0.2, 30, 0).advance(0, 1, 0, 0.2), 30 * (1 - exp(-1))
        )

    def test_delay(self):
        a = np.array(list(simulate(1, 1, "Plain")))
        self.assertEqual(a[1, 2], 0)
        self.assertGreater(a[6, 2], 0)

    def test_censored(self):
        a = np.zeros((500, 8))
        a[-1, 2] = 1
        self.assertEqual(metrics(a, 1)["settle"], 4)

    def test_recovery(self):
        self.assertLess(
            metrics(list(simulate(12, 2, "Clamp")), 2)["iae"],
            metrics(list(simulate(12, 2, "Plain")), 2)["iae"],
        )
