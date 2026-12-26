"""Old import path, kept for two releases (T-2742): the module is sampo.annals."""
import sys
import sampo.annals
sys.modules[__name__] = sys.modules["sampo.annals"]
