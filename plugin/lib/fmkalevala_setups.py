"""Old import path, kept for two releases (T-2742): the module is sampo.kalevala_setups."""
import sys
import sampo.kalevala_setups
sys.modules[__name__] = sys.modules["sampo.kalevala_setups"]
