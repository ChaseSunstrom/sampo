"""Old import path, kept for two releases (T-2742): the module is sampo.retrieval."""
import sys
import sampo.retrieval
sys.modules[__name__] = sys.modules["sampo.retrieval"]
