"""Old import path, kept for two releases (T-2742): the module is sampo.turnreview."""
import sys
import sampo.turnreview
sys.modules[__name__] = sys.modules["sampo.turnreview"]
