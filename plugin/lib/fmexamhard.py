"""Old import path, kept for two releases (T-2742): the module is sampo.examhard."""
import sys
import sampo.examhard
sys.modules[__name__] = sys.modules["sampo.examhard"]
