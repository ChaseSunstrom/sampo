"""Old import path, kept for two releases (T-2742): the module is sampo.armpick."""
import sys
import sampo.armpick
sys.modules[__name__] = sys.modules["sampo.armpick"]
