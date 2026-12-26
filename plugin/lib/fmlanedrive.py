"""Old import path, kept for two releases (T-2742): the module is sampo.lanedrive."""
import sys
import sampo.lanedrive
sys.modules[__name__] = sys.modules["sampo.lanedrive"]
