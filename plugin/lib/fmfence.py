"""Old import path, kept for two releases (T-2742): the module is sampo.fence."""
import sys
import sampo.fence
sys.modules[__name__] = sys.modules["sampo.fence"]
