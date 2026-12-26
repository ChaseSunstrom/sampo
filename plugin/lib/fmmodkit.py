"""Old import path, kept for two releases (T-2742): the module is sampo.modkit."""
import sys
import sampo.modkit
sys.modules[__name__] = sys.modules["sampo.modkit"]
