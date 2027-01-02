"""Old import path, kept for two releases (T-2742): the module is sampo.planexam."""
import sys
import sampo.planexam
sys.modules[__name__] = sys.modules["sampo.planexam"]
