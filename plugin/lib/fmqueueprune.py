"""Old import path, kept for two releases (T-2742): the module is sampo.queueprune."""
import sys
import sampo.queueprune
sys.modules[__name__] = sys.modules["sampo.queueprune"]
