"""Old import path, kept for two releases (T-2742): the module is sampo.leadexam."""
import sys
import sampo.leadexam
sys.modules[__name__] = sys.modules["sampo.leadexam"]
