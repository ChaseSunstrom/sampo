"""Old import path, kept for two releases (T-2742): the module is sampo.eta."""
import sys
import sampo.eta
sys.modules[__name__] = sys.modules["sampo.eta"]
