"""Old import path, kept for two releases (T-2742): the module is sampo.checkrun."""
import sys
import sampo.checkrun
sys.modules[__name__] = sys.modules["sampo.checkrun"]
