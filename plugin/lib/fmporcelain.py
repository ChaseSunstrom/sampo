"""Old import path, kept for two releases (T-2742): the module is sampo.porcelain."""
import sys
import sampo.porcelain
sys.modules[__name__] = sys.modules["sampo.porcelain"]
