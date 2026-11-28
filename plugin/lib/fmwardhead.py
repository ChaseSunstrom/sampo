"""Old import path, kept for two releases (T-2742): the module is sampo.wardhead."""
import sys
import sampo.wardhead
sys.modules[__name__] = sys.modules["sampo.wardhead"]
