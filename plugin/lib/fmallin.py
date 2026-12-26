"""Old import path, kept for two releases (T-2742): the module is sampo.allin."""
import sys
import sampo.allin
sys.modules[__name__] = sys.modules["sampo.allin"]
