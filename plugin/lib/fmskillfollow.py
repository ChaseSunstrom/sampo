"""Old import path, kept for two releases (T-2742): the module is sampo.skillfollow."""
import sys
import sampo.skillfollow
sys.modules[__name__] = sys.modules["sampo.skillfollow"]
