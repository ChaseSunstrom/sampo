"""Old import path, kept for two releases (T-2742): the module is sampo.cardrender."""
import sys
import sampo.cardrender
sys.modules[__name__] = sys.modules["sampo.cardrender"]
