"""Old import path, kept for two releases (T-2742): the module is sampo.artexam."""
import sys
import sampo.artexam
sys.modules[__name__] = sys.modules["sampo.artexam"]
