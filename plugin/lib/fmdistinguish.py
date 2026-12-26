"""Old import path, kept for two releases (T-2742): the module is sampo.distinguish."""
import sys
import sampo.distinguish
sys.modules[__name__] = sys.modules["sampo.distinguish"]
