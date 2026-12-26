"""Old import path, kept for two releases (T-2742): the module is sampo.commitreview."""
import sys
import sampo.commitreview
sys.modules[__name__] = sys.modules["sampo.commitreview"]
