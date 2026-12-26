"""Old import path, kept for two releases (T-2742): the module is sampo.proccpu."""
import sys
import sampo.proccpu
sys.modules[__name__] = sys.modules["sampo.proccpu"]
