"""Old import path, kept for two releases (T-2742): the module is sampo.yardrun."""
import sys
import sampo.yardrun
sys.modules[__name__] = sys.modules["sampo.yardrun"]
