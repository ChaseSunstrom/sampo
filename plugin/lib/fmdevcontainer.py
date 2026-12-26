"""Old import path, kept for two releases (T-2742): the module is sampo.devcontainer."""
import sys
import sampo.devcontainer
sys.modules[__name__] = sys.modules["sampo.devcontainer"]
