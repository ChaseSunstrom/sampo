"""Old import path, kept for two releases (T-2742): the module is sampo.moonvec."""
import sys
import sampo.moonvec
sys.modules[__name__] = sys.modules["sampo.moonvec"]
