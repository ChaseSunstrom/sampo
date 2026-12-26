"""Old import path, kept for two releases (T-2742): the module is sampo.ceilings."""
import sys
import sampo.ceilings
sys.modules[__name__] = sys.modules["sampo.ceilings"]
