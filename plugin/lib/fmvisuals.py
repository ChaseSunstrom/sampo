"""Old import path, kept for two releases (T-2742): the module is sampo.visuals."""
import sys
import sampo.visuals
sys.modules[__name__] = sys.modules["sampo.visuals"]
