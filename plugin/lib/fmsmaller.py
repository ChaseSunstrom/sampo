"""Old import path, kept for two releases (T-2742): the module is sampo.smaller."""
import sys
import sampo.smaller
sys.modules[__name__] = sys.modules["sampo.smaller"]
