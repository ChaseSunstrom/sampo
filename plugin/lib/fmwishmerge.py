"""Old import path, kept for two releases (T-2742): the module is sampo.wishmerge."""
import sys
import sampo.wishmerge
sys.modules[__name__] = sys.modules["sampo.wishmerge"]
