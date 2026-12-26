"""Old import path, kept for two releases (T-2742): the module is sampo.moonstore."""
import sys
import sampo.moonstore
sys.modules[__name__] = sys.modules["sampo.moonstore"]
