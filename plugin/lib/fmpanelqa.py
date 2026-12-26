"""Old import path, kept for two releases (T-2742): the module is sampo.panelqa."""
import sys
import sampo.panelqa
sys.modules[__name__] = sys.modules["sampo.panelqa"]
