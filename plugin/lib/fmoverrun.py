"""Old import path, kept for two releases (T-2742): the module is sampo.overrun."""
import sys
import sampo.overrun
sys.modules[__name__] = sys.modules["sampo.overrun"]
