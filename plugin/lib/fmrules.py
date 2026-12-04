"""Old import path, kept for two releases (T-2742): the module is sampo.rules."""
import sys
import sampo.rules
sys.modules[__name__] = sys.modules["sampo.rules"]
