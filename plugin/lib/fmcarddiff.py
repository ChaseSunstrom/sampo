"""Old import path, kept for two releases (T-2742): the module is sampo.carddiff."""
import sys
import sampo.carddiff
sys.modules[__name__] = sys.modules["sampo.carddiff"]
