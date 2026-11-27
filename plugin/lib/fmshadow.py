"""Old import path, kept for two releases (T-2742): the module is sampo.shadow."""
import sys
import sampo.shadow
sys.modules[__name__] = sys.modules["sampo.shadow"]
