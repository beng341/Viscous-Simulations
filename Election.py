import numpy as np
import networkx as nx
import itertools as it
import random
from delegationForest import forest
import delegationForest as DF
import scipy.stats as sts
import matplotlib.pyplot as plt

import delegation_utils as du
from utils import network_utils as nu
import math


class Election:

    def __init__(self, config):

        self.config = config
        self.n = config["election"]["num_voters"]
        self.network = nx.Graph()
        self.network_is_set = False
        self.competencies = []
        self.competencies_is_set = False
        self.competencies_are_placed = False
        self.viscosity = config["viscosity"]["alpha"]
        self.optimal_alphas = []
        self.delegations = forest(self.n, network=self.network, viscosity=self.viscosity)
        self.total_delegation_cost = 0
        self.delegations_is_set = False
        self.guru_chance = 1
        self.num_samples = config["election"]["num_samples"]
        self.skip_delegation = config["viscosity"]["skip_delegation"]

    def set_voter_network(self, network_type, args=()):
        """
        Create and/or set the network that voters will exist upon.
        :param network_type: A string detailing the type of graph to be used, or an already instantiated nx.Graph object
        :param args: a tuple containing any args required for the Graph generator
        :return:
        """
        if isinstance(network_type, nx.Graph):
            self.network = network_type
            self.n = len(self.network.nodes)
        elif network_type == "empty":
            self.network = nx.empty_graph(n=self.n)
        elif isinstance(network_type, str):
            self.network = nu.generate_single_network(network_type=network_type,
                                                      num_nodes=self.n,
                                                      args=args)

        self.network = nu.validate_network(self.network)

        self.network_is_set = True

    def set_competencies(self, dist, args=[]):
        """
        Create and/or set the competencies that voters have.
        :param dist: A string naming the distribution of competencies, or a list of n competency values.
        :param args: args required for the competency distribution
        :return:
        """

        if isinstance(dist, list):
            self.competencies = dist
        elif isinstance(dist, str):
            if dist == "uniform":
                self.competencies = np.random.uniform(low=args[0], high=args[1], size=self.n).tolist()
            if dist == "gaussian":
                lower = args[0]
                upper = args[1]
                mu = args[2]
                sigma = args[3]
                N = self.n

                self.competencies = sts.truncnorm.rvs(
                    (lower - mu) / sigma, (upper - mu) / sigma, loc=mu, scale=sigma, size=N).tolist()
            if dist == "exponential":

                scale = args[0]
                competencies = np.random.exponential(scale=scale, size=self.n).tolist()
                for i in range(len(competencies)):
                    while competencies[i] > 1:
                        competencies[i] = 1
                        # could resample if over 1 but instead just truncate it to 1 to align with the distribution
                        # competencies[i] = np.random.exponential(scale)
                self.competencies = competencies

        self.competencies_is_set = True

    def place_competencies(self, placement_method):
        """
        Re-arrange existing voter competencies on existing network to align with the given placement method. Default
        method is to place uniformly at random (in which case this method will shuffle them), otherwise may place
        based on things like network topology.
        :param placement_method:
        :return:
        """
        assert self.competencies_is_set

        if placement_method == "random":
            # shuffle competences from existing network
            # we only assume they are connected network so can simply shuffle existing competence list
            random.shuffle(self.competencies)
        elif placement_method == "inverse_degree":
            degrees = [(node, val) for (node, val) in self.network.degree()]
            sorted_competences = sorted(self.competencies, reverse=True)
            sorted_degrees = sorted(degrees, key=lambda x: x[1])
            new_competence_order = list(zip(sorted_degrees, sorted_competences))

            new_competencies = sorted(new_competence_order, key=lambda x: x[0][0])
            new_competencies = [nc[1] for nc in new_competencies]
            self.competencies = new_competencies
        elif placement_method == "degree":
            degrees = [(node, val) for (node, val) in self.network.degree()]
            sorted_competences = sorted(self.competencies)
            sorted_degrees = sorted(degrees, key=lambda x: x[1])
            new_competence_order = list(zip(sorted_degrees, sorted_competences))

            new_competencies = sorted(new_competence_order, key=lambda x: x[0][0])
            new_competencies = [nc[1] for nc in new_competencies]
            self.competencies = new_competencies
        self.competencies_are_placed = True

    def reset_election(self):
        """
        Reset all parameters in order to start a new trial of an election.
        For now, we reset network, delegations, and competencies. But we could keep some of that constant over several
        trials if desired.
        :return:
        """

        self.competencies = []
        self.competencies_is_set = False

        self.network = nx.Graph()
        self.network_is_set = False

        self.delegations = forest(self.n, network=self.network, viscosity=self.viscosity)
        self.delegations_is_set = False
        self.total_delegation_cost = 0

    def set_delegations(self, delegation_graph_type="stars_and_chains", delegation_graph_args=[], guru_chance=1, mechanism="random", args=[]):
        """
        Set the delegations using the given mechanism.
        # TODO: Separate each mechanism into a different method.
        :param guru_chance:
        :param delegation_graph_args:
        :param delegation_graph_type:
        :param mechanism: Most likely a string saying what mechanism to use. Could also pass a delegation function itself
        :param args: Any args required for the delegation mechanism
        :return:
        """
        self.delegations_is_set = True
        if self.config["viscosity"]["skip_delegation"]:
            self._set_delegation_network_directly(delegation_graph_type, delegation_graph_args)
        else:
            self._run_delegation_mechanism(guru_chance, mechanism, args)

    def _set_delegation_network_directly(self, delegation_graph_type, delegation_graph_args):
        """
        Create a delegation network upon which voters exist without worrying about what sort of delegation mechanism
        will lead to this particular delegation network.
        :param delegation_graph_type:
        :param delegation_graph_args:
        :return:
        """
        if delegation_graph_type == "random":
            # if using this, why not just run random delegation mechanism? (maybe speed) don't bother implementing yet
            pass
        elif delegation_graph_type == "stars_and_chains":
            delegations = du.delegation_graph_stars_and_chains(self, delegation_graph_args)
            delegation_forest = DF.forest_from_delegations(delegations, viscosity=self.viscosity)
            self.delegations = delegation_forest
            # nx.draw(delegation_forest.G, node_size=30, with_labels=False)
            # plt.show()
        elif delegation_graph_type == "competence_based-star":
            delegations = du.delegation_graph_competence_based_attachment_simple(self, delegation_graph_args)
            delegation_forest = DF.forest_from_delegations(delegations, viscosity=self.viscosity)
            self.delegations = delegation_forest
            # plt.figure(figsize=(6.4, 3.1))
            # nx.draw(delegation_forest.G, node_size=30, with_labels=False)
            # plt.show()
        elif delegation_graph_type == "competence_based-graph":
            delegations = du.delegation_graph_competence_based_attachment(self, delegation_graph_args)
            delegation_forest = DF.forest_from_delegations(delegations, viscosity=self.viscosity)
            self.delegations = delegation_forest
            # plt.figure(figsize=(4, 3.5))
            plt.figure(figsize=(6.4, 3.1))
            nx.draw(delegation_forest.G, node_size=15, with_labels=False)
            plt.show()

    def _run_delegation_mechanism(self, guru_chance, mechanism, args):
        """
        Run the given delegation mechanism to have voters delegate.
        :param mechanism:
        :param args:
        :return:
        """
        self.guru_chance = guru_chance

        self.total_delegation_cost = 0

        if isinstance(mechanism, list):
            raise NotImplementedError("Still need to implement functionality for custom pre-decided delegations.")
        elif isinstance(mechanism, str):

            for i in range(self.n):
                if not du.should_delegate(voter=i,
                                          mechanism=mechanism,
                                          guru_chance=guru_chance,
                                          competencies=self.competencies,
                                          args=args):
                    continue
                cost = 0
                if mechanism == "random":
                    # find random neighbour to delegate to, or try all neighbours and find they all lead to a cycle
                    cost = du.delegate_random(voter=i,
                                              network=self.network,
                                              competencies=self.competencies,
                                              delegations=self.delegations,
                                              args=args)

                if mechanism == "max":
                    # delegate to most accurate neighbour that won't cause a cycle, including yourself as an option
                    cost = du.delegate_max(voter=i,
                                           network=self.network,
                                           competencies=self.competencies,
                                           delegations=self.delegations,
                                           args=args)

                if mechanism == "random_better":
                    # delegate to a randomly chosen neighbour that is more competent than yourself
                    cost = du.delegate_random_better(voter=i,
                                                     network=self.network,
                                                     competencies=self.competencies,
                                                     delegations=self.delegations,
                                                     args=args)

                if mechanism == "proportional_better":
                    # delegate to a more competent neighbour with probability proportional to how much better they are
                    cost = du.delegate_proportional_better(voter=i,
                                                           network=self.network,
                                                           competencies=self.competencies,
                                                           delegations=self.delegations,
                                                           args=[False])

                if mechanism == "proportional_weighted":
                    # delegate to a more competent neighbour with probability proportional to their weight and competence
                    cost = du.delegate_proportional_better(voter=i,
                                                           network=self.network,
                                                           competencies=self.competencies,
                                                           delegations=self.delegations,
                                                           args=[True])

                if mechanism == "confidence_based":
                    cost = du.delegate_confidence_based(voter=i,
                                                        network=self.network,
                                                        competencies=self.competencies,
                                                        delegations=self.delegations,
                                                        args=args)

                if mechanism == "continuous":
                    cost = du.delegate_continuous(voter=i,
                                                  network=self.network,
                                                  competencies=self.competencies,
                                                  delegations=self.delegations,
                                                  args=args)
                if mechanism == "degree_based":
                    cost = du.delegate_degree(voter=i,
                                              network=self.network,
                                              competencies=self.competencies,
                                              delegations=self.delegations,
                                              args=args)

                self.total_delegation_cost += cost

    def prob_liquid(self, viscosity=None):
        """
        Use dynamic programming to calculate the probability that the current delegations and competencies will select
        the correct outcome.
        :param viscosity: If given, overrides default viscosity.
        :return:
        """
        assert self.network_is_set and self.competencies_is_set and self.delegations_is_set

        v = self.viscosity
        if viscosity:
            v = viscosity

        if isinstance(v, float):
            weights = self.delegations.get_guru_weights(viscosity=v)
            comps = [self.competencies[w_idx] for w_idx in weights.keys()]
            weights = [weights[w_idx] for w_idx in weights.keys()]
            # TODO: transform into correct format
            # remove non-gurus to speed up computation?
            return self.prob_correct_approximate(comps, weights=weights)
        elif isinstance(v, int):
            return self.delegations.accuracy_of_forest(self.competencies)

    def prob_direct(self):
        """
        Calculate the probability that voters with the current set of competencies will select the correct outcome.
        If the number of voters is small, calculate this exactly. Otherwise, approximate it.
        :return:
        """
        assert self.network_is_set and self.competencies_is_set and self.delegations_is_set
        SMALL = 15
        if self.n < SMALL:  # could move this threshold to a parameter in the configuration file
            return self.prob_direct_exact()
        else:
            return self.prob_correct_approximate(self.competencies)

    def prob_direct_exact(self):
        """
        Calculate the exact probability that voters with the current set of competencies will select the correct outcome

        For each possible number of correct votes in a majority and each set of voters of that size, calculate the
        chance of exactly that set of voters being correct.
        :return:
        """

        success_chance = 0
        voter_indices = list(range(self.n))

        majority_threshold = self.n - self.n // 2
        for num_correct in range(majority_threshold, self.n + 1):
            for majority_members in it.combinations(voter_indices, num_correct):
                marginal_chance = np.prod(
                    [self.competencies[i] if i in majority_members else 1 - self.competencies[i] for i in
                     voter_indices])
                success_chance += marginal_chance

        return success_chance

    def prob_correct_approximate(self, voter_competencies, weights=None):
        """
        Approximate the probability that voters with the current set of competencies will select the correct outcome.

        Sample the predetermined number of outcomes and return the average chance that an election turns out correctly.
        :return:
        """
        if weights is None:
            weights = [1 for _ in voter_competencies]
        num_voters = len(voter_competencies)
        # majority_threshold = num_voters - num_voters // 2
        majority_threshold = sum(weights) - sum(weights) / 2

        num_correct = 0
        for i in range(self.num_samples):
            votes = [random.random() < voter_competencies[v] for v in range(num_voters)]
            correct_weight = [weights[i] if votes[i] else 0 for i in range(num_voters)]
            if sum(correct_weight) >= majority_threshold:
                num_correct += 1

        success_chance = num_correct / self.num_samples
        return success_chance

    def get_optimal_alpha(self, num_alphas_to_test, trials_to_run=10):
        """
        Do a very naive search of evenly distributed alpha values between (and including) 0 and 1.
        Set num_alphas_to_test to 101 to search at each increment of 0.01
        :return:
        """
        alphas_to_test = np.linspace(start=0, stop=1, num=num_alphas_to_test)

        acc_results = []
        max_idx = 0
        max_adjusted_acc = 0
        min_idx = 0
        min_adjusted_acc = 1

        for idx, a in enumerate(alphas_to_test):
            accs = [self.prob_liquid(viscosity=a) for _ in range(trials_to_run)]
            acc_results.append((np.mean(accs), np.std(accs)))

            if np.mean(accs)-np.std(accs) > max_adjusted_acc:
                max_idx = idx
                max_adjusted_acc = np.mean(accs)-np.std(accs)

            if np.mean(accs)+np.std(accs) < min_adjusted_acc:
                min_idx = idx
                min_adjusted_acc = np.mean(accs)+np.std(accs)

        # main question to answer is whether or not best alpha occurs away from one
        # so return opt_alpha=1 if it is not significantly different by this test
        # if there is a significant difference, return the highest accuracy alpha

        opt_alpha = alphas_to_test[max_idx]
        # compare optimal with the situation when alpha is 1 (final result added)
        if max_adjusted_acc <= acc_results[-1][0]+acc_results[-1][1]:
            max_idx = len(alphas_to_test)-1
            opt_alpha = 1

        return opt_alpha, acc_results[max_idx][0], acc_results[max_idx][1]
