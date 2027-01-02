"""Old import path, kept for two releases (T-2742): the module is sampo.papersexam."""
import sys
import sampo.papersexam
sys.modules[__name__] = sys.modules["sampo.papersexam"]
