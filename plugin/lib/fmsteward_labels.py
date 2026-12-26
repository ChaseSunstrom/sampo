"""Old import path, kept for two releases (T-2742): the module is sampo.steward_labels."""
import sys
import sampo.steward_labels
sys.modules[__name__] = sys.modules["sampo.steward_labels"]
