"""Old import path, kept for two releases (T-2742): the module is sampo.treerun."""
import sys
import sampo.treerun
sys.modules[__name__] = sys.modules["sampo.treerun"]
