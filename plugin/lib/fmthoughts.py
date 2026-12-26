"""Old import path, kept for two releases (T-2742): the module is sampo.thoughts."""
import sys
import sampo.thoughts
sys.modules[__name__] = sys.modules["sampo.thoughts"]
