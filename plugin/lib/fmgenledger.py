"""Old import path, kept for two releases (T-2742): the module is sampo.genledger."""
import sys
import sampo.genledger
sys.modules[__name__] = sys.modules["sampo.genledger"]
