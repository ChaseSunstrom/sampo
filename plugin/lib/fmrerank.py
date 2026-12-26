"""Old import path, kept for two releases (T-2742): the module is sampo.rerank."""
import sys
import sampo.rerank
sys.modules[__name__] = sys.modules["sampo.rerank"]
