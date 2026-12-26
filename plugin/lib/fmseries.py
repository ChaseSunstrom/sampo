"""Old import path, kept for two releases (T-2742): the module is sampo.series."""
import sys
import sampo.series
sys.modules[__name__] = sys.modules["sampo.series"]
