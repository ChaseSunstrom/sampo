"""Old import path, kept for two releases (T-2742): the module is sampo.toolshells."""
import sys
import sampo.toolshells
sys.modules[__name__] = sys.modules["sampo.toolshells"]
