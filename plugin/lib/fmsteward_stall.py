"""Old import path, kept for two releases (T-2742): the module is sampo.steward_stall."""
import sys
import sampo.steward_stall
sys.modules[__name__] = sys.modules["sampo.steward_stall"]
