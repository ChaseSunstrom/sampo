"""Old import path, kept for two releases (T-2742): the module is sampo.steward."""
import sys
import sampo.steward
sys.modules[__name__] = sys.modules["sampo.steward"]
