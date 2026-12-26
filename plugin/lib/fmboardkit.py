"""Old import path, kept for two releases (T-2742): the module is sampo.boardkit."""
import sys
import sampo.boardkit
sys.modules[__name__] = sys.modules["sampo.boardkit"]
