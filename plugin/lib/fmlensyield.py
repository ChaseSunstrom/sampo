"""Old import path, kept for two releases (T-2742): the module is sampo.lensyield."""
import sys
import sampo.lensyield
sys.modules[__name__] = sys.modules["sampo.lensyield"]
