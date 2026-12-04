"""Old import path, kept for two releases (T-2742): the module is sampo.kinds."""
import sys
import sampo.kinds
sys.modules[__name__] = sys.modules["sampo.kinds"]
