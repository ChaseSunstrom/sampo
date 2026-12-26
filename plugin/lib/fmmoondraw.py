"""Old import path, kept for two releases (T-2742): the module is sampo.moondraw."""
import sys
import sampo.moondraw
sys.modules[__name__] = sys.modules["sampo.moondraw"]
