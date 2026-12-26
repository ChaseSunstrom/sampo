"""Old import path, kept for two releases (T-2742): the module is sampo.bigjoin."""
import sys
import sampo.bigjoin
sys.modules[__name__] = sys.modules["sampo.bigjoin"]
