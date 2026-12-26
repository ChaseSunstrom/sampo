"""Old import path, kept for two releases (T-2742): the module is sampo.solving."""
import sys
import sampo.solving
sys.modules[__name__] = sys.modules["sampo.solving"]
