"""Old import path, kept for two releases (T-2742): the module is sampo.kalevala_screen."""
import sys
import sampo.kalevala_screen
sys.modules[__name__] = sys.modules["sampo.kalevala_screen"]
