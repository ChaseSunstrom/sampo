"""Old import path, kept for two releases (T-2742): the module is sampo.hitl."""
import sys
import sampo.hitl
sys.modules[__name__] = sys.modules["sampo.hitl"]
