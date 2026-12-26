"""Sampo's bottom layer (T-11018, step 1 of the re-architecture): the helpers every other module reads, moved out of core.py.

Stdlib only: test_layers.py holds every module in this package to that, function-level imports included. core.py imports
each name back from here, so `sampo.core.<name>` keeps working for every caller and test. Nothing here imports sampo.core
or any other sampo module, so importing a base module never loads the rest of the library.
"""
