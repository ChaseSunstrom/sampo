"""Old import path, kept for two releases (T-2742): the module is sampo.control."""
import sys
import sampo.control
sys.modules[__name__] = sys.modules["sampo.control"]
