"""Old import path, kept for two releases (T-2742): the module is sampo.panelmotion."""
import sys
import sampo.panelmotion
sys.modules[__name__] = sys.modules["sampo.panelmotion"]
