"""Old import path, kept for two releases (T-2742): the module is sampo.mine."""
import sys
import sampo.mine
sys.modules[__name__] = sys.modules["sampo.mine"]
