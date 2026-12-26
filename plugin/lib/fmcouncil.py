"""Old import path, kept for two releases (T-2742): the module is sampo.council."""
import sys
import sampo.council
sys.modules[__name__] = sys.modules["sampo.council"]
