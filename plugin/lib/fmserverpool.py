"""Old import path, kept for two releases (T-2742): the module is sampo.serverpool."""
import sys
import sampo.serverpool
sys.modules[__name__] = sys.modules["sampo.serverpool"]
