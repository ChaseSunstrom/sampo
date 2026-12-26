"""Old import path, kept for two releases (T-2742): the module is sampo.foldpropose."""
import sys
import sampo.foldpropose
sys.modules[__name__] = sys.modules["sampo.foldpropose"]
