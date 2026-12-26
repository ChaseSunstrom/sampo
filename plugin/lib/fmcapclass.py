"""Old import path, kept for two releases (T-2742): the module is sampo.capclass."""
import sys
import sampo.capclass
sys.modules[__name__] = sys.modules["sampo.capclass"]
