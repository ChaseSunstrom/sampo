"""Old import path, kept for two releases (T-2742): the module is sampo.kalevala_review."""
import sys
import sampo.kalevala_review
sys.modules[__name__] = sys.modules["sampo.kalevala_review"]
