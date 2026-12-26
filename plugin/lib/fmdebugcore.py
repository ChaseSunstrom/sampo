"""Old import path, kept for two releases (T-2742): the module is sampo.debugcore."""
import sys
import sampo.debugcore
sys.modules[__name__] = sys.modules["sampo.debugcore"]
