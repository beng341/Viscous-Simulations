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
        :return: True or False depending on whether the delegation was made successfully
        """
        if self.get_guru_of_voter(j) == i:
            # i cannot delegate to someone who has i as a guru, would cause a cycle
            return False

        # remove any other delegations i is making
        i_edges = list(self.G.out_edges(i))
        self.G.remove_edges_from(i_edges)

        if i == j:
            # voter is becoming a guru, stop after removing all existing delegations
            return True

        # add new edge from i to j
        self.G.add_edge(i, j)

        # check if cycle exists
        try:
            cycle = nx.find_cycle(self.G, source=i)
        except nx.NetworkXNoCycle:
            cycle = False

        # TODO: Test this!

        if cycle:
            # remove newly added edge
            # add back old delegations
            self.G.remove_edge(i, j)
            self.G.add_edges_from(i_edges)
            return False

        return True

    def get_gurus(self):
        """
        Return a list of the node indices that are gurus (have no outgoing edges).
        :return:
        """
        sink_nodes = [node for node in self.G.nodes() if self.G.out_degree(node) == 0]
        return sink_nodes

    def get_guru_of_voter(self, voter):
        """
        Return the index of the voter that is this voter's guru. Possibly the voter themself.
        :param voter:
        :return:
        """
        sinks = self.get_gurus()

        for sink in sinks:
            paths = []
            for vote_path in nx.all_simple_paths(self.G, voter, sink):
                paths.append(vote_path)
            if len(paths) > 0:
                break

        return paths

    def get_guru_weights(self):
        """
        Find the number of voters delegating to each guru, including itself.
        # TODO: There may be a much faster way to do this
        :return:
        """
        weights = []

        U = self.G.to_undirected()
        for node in self.get_gurus():
            w = nx.node_connected_component(U, node)
            weights.append(len(w))

        return weights
