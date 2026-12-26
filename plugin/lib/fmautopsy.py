"""Old import path, kept for two releases (T-2742): the module is sampo.autopsy."""
import sys
import sampo.autopsy
sys.modules[__name__] = sys.modules["sampo.autopsy"]
