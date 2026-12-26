"""Old import path, kept for two releases (T-2742): the module is sampo.idle."""
import sys
import sampo.idle
sys.modules[__name__] = sys.modules["sampo.idle"]
