"""Old import path, kept for two releases (T-2742): the module is sampo.sentinel."""
import sys
import sampo.sentinel
sys.modules[__name__] = sys.modules["sampo.sentinel"]
