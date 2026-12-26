"""Old import path, kept for two releases (T-2742): the module is sampo.firsttry."""
import sys
import sampo.firsttry
sys.modules[__name__] = sys.modules["sampo.firsttry"]
