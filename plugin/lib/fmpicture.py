"""Old import path, kept for two releases (T-2742): the module is sampo.picture."""
import sys
import sampo.picture
sys.modules[__name__] = sys.modules["sampo.picture"]
