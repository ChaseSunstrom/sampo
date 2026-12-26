"""Old import path, kept for two releases (T-2742): the module is sampo.styles."""
import sys
import sampo.styles
sys.modules[__name__] = sys.modules["sampo.styles"]
