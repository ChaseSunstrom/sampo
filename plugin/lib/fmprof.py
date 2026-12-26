"""Old import path, kept for two releases (T-2742): the module is sampo.prof."""
import sys
import sampo.prof
sys.modules[__name__] = sys.modules["sampo.prof"]
