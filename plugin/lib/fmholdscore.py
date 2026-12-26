"""Old import path, kept for two releases (T-2742): the module is sampo.holdscore."""
import sys
import sampo.holdscore
sys.modules[__name__] = sys.modules["sampo.holdscore"]
