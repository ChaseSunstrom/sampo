"""Old import path, kept for two releases (T-2742): the module is sampo.smith_context."""
import sys
import sampo.smith_context
sys.modules[__name__] = sys.modules["sampo.smith_context"]
