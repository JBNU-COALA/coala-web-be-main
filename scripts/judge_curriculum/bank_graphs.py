"""Originate the traversal, weighted-routing, and tree sections of the expanded bank."""

from .bank_graphs_paths import build as paths
from .bank_graphs_traversal import build as traversal
from .bank_graphs_trees import build as trees


def build():
    return traversal() + paths() + trees()
