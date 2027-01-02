"""Old import path, kept for two releases (T-2742): the module is sampo.reviewexam."""
import sys
import sampo.reviewexam
sys.modules[__name__] = sys.modules["sampo.reviewexam"]
