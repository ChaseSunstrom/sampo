"""Old import path, kept for two releases (T-2742): the module is sampo.worklog."""
import sys
import sampo.worklog
sys.modules[__name__] = sys.modules["sampo.worklog"]
