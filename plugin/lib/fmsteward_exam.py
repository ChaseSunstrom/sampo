"""Old import path, kept for two releases (T-2742): the module is sampo.steward_exam."""
import sys
import sampo.steward_exam
sys.modules[__name__] = sys.modules["sampo.steward_exam"]
