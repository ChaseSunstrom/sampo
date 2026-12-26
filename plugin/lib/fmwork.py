"""Old import path, kept for two releases (T-2742): the module is sampo.work."""
import sys
import sampo.work
sys.modules[__name__] = sys.modules["sampo.work"]
