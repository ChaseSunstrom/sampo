"""Old import path, kept for two releases (T-2742): the module is sampo.implied."""
import sys
import sampo.implied
sys.modules[__name__] = sys.modules["sampo.implied"]
