"""Old import path, kept for two releases (T-2742): the module is sampo.hazards."""
import sys
import sampo.hazards
sys.modules[__name__] = sys.modules["sampo.hazards"]
