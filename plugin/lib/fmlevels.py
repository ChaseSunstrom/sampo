"""Old import path, kept for two releases (T-2742): the module is sampo.levels."""
import sys
import sampo.levels
sys.modules[__name__] = sys.modules["sampo.levels"]
