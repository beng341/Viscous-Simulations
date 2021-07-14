import numpy as np
import networkx as nx
from delegationForest import forest


class Election:

    def __init__(self, n):

        self.n = n
        self.network = nx.Graph()
        self.network_is_set = False
        self.competencies = []
        self.competencies_is_set = False
        self.delegations = forest()
        self.delegations_is_set = False

    def set_network(self, network_type, args=[]):
        """
        Create and/or set the network that voters will exist upon.
        :param network_type: A string detailing the type of graph to be used, or an already instantiated nx.Graph object
        :param args: any args required for the Graph generator
        :return:
        """
        if isinstance(network_type, nx.Graph):
            self.network = network_type
        elif isinstance(network_type, str):
            if network_type == "complete":
                self.network = nx.complete_graph(*args)
            if network_type == "ER":
                self.network = nx.erdos_renyi_graph(*args)

        self.network_is_set = True

    def set_competencies(self, dist, args=[]):
        """
        Create and/or set the competencies that voters have.
        :param dist: A string naming the distribution of competencies, or a list of n competency values.
        :param args: args required for the competency distribution
        :return:
        """
        pass

    def set_delegations(self, mechanism, args=[]):
        """
        Set the delegations using the given mechanism.
        :param mechanism: Most likely a string saying what mechanism to use. Could also pass a delegation function itself
        :param args: Any args required for the delegation mechanism
        :return:
        """
        pass

    def prob_liquid(self):
        """
        Use dynamic programming to calculate the probability that the current delegations and competencies will select
        the correct outcome.
        :return:
        """
        assert self.network_is_set and self.competencies_is_set and self.delegations_is_set
        pass

    def prob_direct(self):
        """
        Calculate the probability that voters with the current set of competencies will select the correct outcome.
        :return:
        """
        assert self.network_is_set and self.competencies_is_set and self.delegations_is_set
        pass

    def prob_sortition(self):
        """
        Calculate the probability that voters chosen by some sortition mechanism will select the correct outcome
        :return:
        """
        assert self.network_is_set and self.competencies_is_set and self.delegations_is_set
        pass
