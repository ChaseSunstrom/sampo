"""Old import path, kept for two releases (T-2742): the module is sampo.steward_retrain."""
import sys
import sampo.steward_retrain
sys.modules[__name__] = sys.modules["sampo.steward_retrain"]
