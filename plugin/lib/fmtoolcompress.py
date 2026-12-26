"""Old import path, kept for two releases (T-2742): the module is sampo.toolcompress."""
import sys
import sampo.toolcompress
sys.modules[__name__] = sys.modules["sampo.toolcompress"]
