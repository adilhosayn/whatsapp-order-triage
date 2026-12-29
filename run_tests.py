"""Run every test. Usage: python3 run_tests.py"""
import sys
import unittest
from pathlib import Path

if __name__ == "__main__":
    here = str(Path(__file__).parent)
    suite = unittest.defaultTestLoader.discover(str(Path(here) / "tests"), top_level_dir=here)
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
