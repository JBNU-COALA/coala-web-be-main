"""Original exercises for greedy algorithms, dynamic programming, and backtracking."""

from .bank_optimization_backtrack import build as backtracking
from .bank_optimization_dp import build as dynamic_programming
from .bank_optimization_greedy import build as greedy_heap


def build():
    return greedy_heap() + dynamic_programming() + backtracking()
