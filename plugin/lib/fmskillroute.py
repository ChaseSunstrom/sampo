"""Old import path, kept for two releases (T-2742): the module is sampo.skillroute."""
import sys
import sampo.skillroute
sys.modules[__name__] = sys.modules["sampo.skillroute"]
