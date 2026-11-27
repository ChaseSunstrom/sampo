"""Old import path, kept for two releases (T-2742): the module is sampo.placebench."""
import sys
import sampo.placebench
sys.modules[__name__] = sys.modules["sampo.placebench"]
