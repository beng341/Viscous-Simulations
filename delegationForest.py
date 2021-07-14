# Import system services
import os
import sys

# The main package behind the graph data structures.
import networkx as nx
import itertools as it


class forest:
    """
    This class is created by an Election to track delegations that have happened. It stores delegations in a forest
    structure.
    """

    # The constructors for this class
    def __init__(self, n):
        # create empty graph with n nodes, add edges between them as we add delegations
        self.G = nx.DiGraph()
        self.G.add_nodes_from(list(range(n)))

    def add_delegation(self, i, j):
        """
        Add a delegation from voter i to voter j.
        #TODO: This method could check for cycles and not add an edge that is not allowed
        :param i:
        :param j:
        :return:
        """
        self.G.add_edge(i, j)

    def get_gurus(self):
        """
        Return a list of the node indices that are gurus (have no outgoing edges).
        :return:
        """
        pass


