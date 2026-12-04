"""Old import path, kept for two releases (T-2742): the module is sampo.louhi_pipeline."""
import sys
import sampo.louhi_pipeline
sys.modules[__name__] = sys.modules["sampo.louhi_pipeline"]
