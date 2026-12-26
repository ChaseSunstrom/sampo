"""Old import path, kept for two releases (T-2742): the module is sampo.ledgerreplay."""
import sys
import sampo.ledgerreplay
sys.modules[__name__] = sys.modules["sampo.ledgerreplay"]
