"""Old import path, kept for two releases (T-2742): the module is sampo.forge."""
import sys
import sampo.forge
sys.modules[__name__] = sys.modules["sampo.forge"]
