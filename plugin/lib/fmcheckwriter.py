"""Old import path, kept for two releases (T-2742): the module is sampo.checkwriter."""
import sys
import sampo.checkwriter
sys.modules[__name__] = sys.modules["sampo.checkwriter"]
