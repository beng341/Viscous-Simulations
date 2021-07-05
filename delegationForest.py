# Import system services
import os
import sys

# The main package behind the graph data structures.
import networkx as nx
import itertools as it


class forest:

    # The constructors for this class
    def __init__(self):
        pass

    """
    @:return the probability of retrieving the ground truth, 
    calculated with dynamic programming.
    """
    def pL_dynamic(self):
        pass

    """
    @:param iterations - the number of runs to avarage the result on.
    @:return - the probability of retrieving the ground truth, 
    calculated with Monte Carlo simulation.
    """
    def pL_monteCarlo(self, iterations=100):
        pass

    """
    @:return - the probability of retrieving the ground truth, 
    calculated by brute force over all possible coalitions.
    """

    def pL_bruteForce(self):
        pass

    """
    @:return - the probability of retrieving the ground truth,
    under direct democracy (using plurality).
    """
    def pD(self):
        pass

