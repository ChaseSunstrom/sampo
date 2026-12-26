"""Old import path, kept for two releases (T-2742): the module is sampo.backlog."""
import sys
import sampo.backlog
sys.modules[__name__] = sys.modules["sampo.backlog"]
