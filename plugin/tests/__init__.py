"""Lets the suite's modules run by dotted name (python3 -m unittest plugin.tests.<module>): the helpers they import
(`from helpers import ...`) live in this folder, so it goes on sys.path when the package loads."""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
if _here not in sys.path:
    sys.path.insert(0, _here)
