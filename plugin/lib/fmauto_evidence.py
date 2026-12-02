"""Old import path, kept for two releases (T-2742): the module is sampo.auto_evidence."""
import sys
import sampo.auto_evidence
sys.modules[__name__] = sys.modules["sampo.auto_evidence"]
