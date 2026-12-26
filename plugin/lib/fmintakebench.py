"""Old import path, kept for two releases (T-2742): the module is sampo.intakebench."""
import sys
import sampo.intakebench
sys.modules[__name__] = sys.modules["sampo.intakebench"]
