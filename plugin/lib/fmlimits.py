"""Old import path, kept for two releases (T-2742): the module is sampo.limits."""
import sys
import sampo.limits
sys.modules[__name__] = sys.modules["sampo.limits"]
