"""Old import path, kept for two releases (T-2742): the module is sampo.workers."""
import sys
import sampo.workers
sys.modules[__name__] = sys.modules["sampo.workers"]
