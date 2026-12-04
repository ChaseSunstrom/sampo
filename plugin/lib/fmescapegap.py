"""Old import path, kept for two releases (T-2742): the module is sampo.escapegap."""
import sys
import sampo.escapegap
sys.modules[__name__] = sys.modules["sampo.escapegap"]
