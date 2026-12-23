"""Unit tests for `suite.py check`'s runner: fake check modules, no real check is run."""
import sys
import types
import unittest
from unittest import mock

import suite


class RunChecks(unittest.TestCase):
    def test_every_check_runs_and_any_one_failing_fails_the_run(self):
        names = [module for _, module in suite.CHECKS]
        for failing in [None, *names]:
            called = []
            fakes = {n: types.SimpleNamespace(main=lambda n=n: called.append(n) or int(n == failing)) for n in names}
            with mock.patch.dict(sys.modules, fakes), mock.patch("builtins.print"):
                self.assertEqual(suite.run_checks(), 0 if failing is None else 1, failing)
            self.assertEqual(called, names)


if __name__ == "__main__":
    unittest.main()
