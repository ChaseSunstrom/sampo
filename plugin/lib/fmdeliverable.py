"""Old import path, kept for two releases (T-2742): the module is sampo.deliverable."""
import sys
import sampo.deliverable
sys.modules[__name__] = sys.modules["sampo.deliverable"]
