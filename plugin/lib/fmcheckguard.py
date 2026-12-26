"""Old import path, kept for two releases (T-2742): the module is sampo.checkguard."""
import sys
import sampo.checkguard
sys.modules[__name__] = sys.modules["sampo.checkguard"]
