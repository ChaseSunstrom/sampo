"""Old import path, kept for two releases (T-2742): the module is sampo.problems."""
import sys
import sampo.problems
sys.modules[__name__] = sys.modules["sampo.problems"]
