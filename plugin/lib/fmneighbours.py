"""Old import path, kept for two releases (T-2742): the module is sampo.neighbours."""
import sys
import sampo.neighbours
sys.modules[__name__] = sys.modules["sampo.neighbours"]
