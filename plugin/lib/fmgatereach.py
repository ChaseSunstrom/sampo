"""Old import path, kept for two releases (T-2742): the module is sampo.gatereach."""
import sys
import sampo.gatereach
sys.modules[__name__] = sys.modules["sampo.gatereach"]
