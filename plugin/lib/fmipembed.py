"""Old import path, kept for two releases (T-2742): the module is sampo.ipembed."""
import sys
import sampo.ipembed
sys.modules[__name__] = sys.modules["sampo.ipembed"]
