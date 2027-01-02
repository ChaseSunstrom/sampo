"""Old import path, kept for two releases (T-2742): the module is sampo.sealed."""
import sys
import sampo.sealed
sys.modules[__name__] = sys.modules["sampo.sealed"]
