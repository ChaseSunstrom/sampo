"""Old import path, kept for two releases (T-2742): the module is sampo.panelcells."""
import sys
import sampo.panelcells
sys.modules[__name__] = sys.modules["sampo.panelcells"]
