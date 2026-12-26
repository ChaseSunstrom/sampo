"""Old import path, kept for two releases (T-2742): the module is sampo.outfetch."""
import sys
import sampo.outfetch
sys.modules[__name__] = sys.modules["sampo.outfetch"]
