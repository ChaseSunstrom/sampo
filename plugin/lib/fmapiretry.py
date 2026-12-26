"""Old import path, kept for two releases (T-2742): the module is sampo.apiretry."""
import sys
import sampo.apiretry
sys.modules[__name__] = sys.modules["sampo.apiretry"]
