"""Old import path, kept for two releases (T-2742): the module is sampo.runway."""
import sys
import sampo.runway
sys.modules[__name__] = sys.modules["sampo.runway"]
