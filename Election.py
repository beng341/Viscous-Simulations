import numpy as np
import networkx as nx
import itertools as it
import random
from delegationForest import forest
import scipy.stats as sts

import delegation_utils as du
from utils import network_utils as nu
import math


class Election:

    def __init__(self, n, viscosity=1.0, num_samples=1000):

        self.n = n
        self.network = nx.Graph()
        self.network_is_set = False
        self.competencies = []
        self.competencies_is_set = False
        self.delegations = forest(n, network=self.network, viscosity=viscosity)
        self.total_delegation_cost = 0
        self.viscosity = viscosity
        self.delegations_is_set = False
        self.guru_chance = 1
        self.sortition_amount = 1
        self.num_samples = num_samples

    def set_network(self, network_type, args=()):
        """
        Create and/or set the network that voters will exist upon.
        :param network_type: A string detailing the type of graph to be used, or an already instantiated nx.Graph object
        :param args: a tuple containing any args required for the Graph generator
        :return:
        """
        if isinstance(network_type, nx.Graph):
            self.network = network_type
            self.n = len(self.network.nodes)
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
            print(list(zip(self.competencies, degrees)))
        # degrees = [(node, val) for (node, val) in self.network.degree()]
        # print(degrees)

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

    def set_delegations(self, guru_chance, mechanism, args=[]):
        """
        Set the delegations using the given mechanism.
        # TODO: Separate each mechanism into a different method.
        :param mechanism: Most likely a string saying what mechanism to use. Could also pass a delegation function itself
        :param args: Any args required for the delegation mechanism
        :return:
        """
        self.delegations_is_set = True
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
                                                           args=args)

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

    def prob_liquid(self):
        """
        Use dynamic programming to calculate the probability that the current delegations and competencies will select
        the correct outcome.
        :return:
        """
        assert self.network_is_set and self.competencies_is_set and self.delegations_is_set

        if isinstance(self.viscosity, float):
            delegations = self.delegations.get_delegation_list()
            gurus = self.delegations.get_gurus()
            weights = self.delegations.get_guru_weights()
            comps = [self.competencies[w_idx] for w_idx in weights.keys()]
            weights = [weights[w_idx] for w_idx in weights.keys()]
            # TODO: transform into correct format
            # remove non-gurus to speed up computation?
            return self.prob_correct_approximate(comps, weights=weights)
        elif isinstance(self.viscosity, int):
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

    def prob_sortition(self, sortition_args, sortition_amount, sortition_method):
        """
        Calculate the probability that voters chosen by some sortition mechanism will select the correct outcome
        :return:
        """
        assert self.network_is_set and self.competencies_is_set

        # if type(sortition_args) is tuple:
        #     sortition_amount = sortition_args[0]
        # elif type(sortition_args) is int or type(sortition_args) is float:
        #     sortition_amount = sortition_args
        # else:
        #     raise ValueError("Must pass valid sortition arguments")

        if 0 < sortition_amount < 1:
            num_voters = int(sortition_amount * self.n)
        elif sortition_amount >= 1:
            num_voters = int(sortition_amount)
        else:
            raise ValueError("Must pass in a positive value for sortition amount.")

        weights = None
        if sortition_method == "random":
            voter_competencies = random.sample(self.competencies, k=num_voters)

        elif sortition_method == "weighted random":
            voter_competencies = random.sample(self.competencies, k=num_voters)
            weights = [math.log2(p / (1 - p)) for p in voter_competencies]
            weights = [float(i) / sum(weights) for i in weights]

        elif sortition_method == "most accurate":
            all_competencies = sorted(self.competencies, reverse=True)
            voter_competencies = all_competencies[0:num_voters]

        elif sortition_method == "weighted most accurate":
            all_competencies = sorted(self.competencies, reverse=True)
            voter_competencies = all_competencies[0:num_voters]
            weights = [math.log2(p / (1 - p)) for p in voter_competencies]
            weights = [float(i) / sum(weights) for i in weights]
        elif sortition_method == "continuous":

            q = sortition_args[0]

            # 1. sort voters by competency
            all_competencies = sorted(self.competencies, reverse=True)

            # 2. From most to least competent, swap idx with a random index greater than idx with probability q
            # for i in range(len(all_competencies)):
            # since we are only swapping with voters less accurate (further in list) we can stop after giving first
            # num_voter voters a chance to swap with someone less competent
            for i in range(num_voters):

                # print(f"At voter {i}")

                # so there is a q% chance of swapping with a less accurate voter
                # so higher q means approaching a uniformly random set of voters
                if random.random() < q:
                    j = random.randint(i + 1, len(all_competencies) - 1)

                    swap_value = all_competencies[i]
                    all_competencies[i] = all_competencies[j]
                    all_competencies[j] = swap_value

                    # print(f"swapped {i} and {j} and this is a good spot for a breakpoint")

            # 3. take first num_voters from resulting list
            voter_competencies = all_competencies[0:num_voters]

        else:
            raise ValueError(f"Passed {sortition_method} as sortition_method which is not a supported value.")

        return self.prob_correct_approximate(voter_competencies, weights)

# if __name__ == "__main__":
#     e = Election(n=15, num_samples=1000)
#     e.set_network(network_type="complete")
#     e.set_competencies(dist="gaussian", args=[0, 1, 0.5, 0.3])
#     e.set_delegations(guru_chance=0.8, mechanism="random_better")
#
#     for num_samples in [100, 1000, 10000]:
#         p_direct_exact = e.prob_direct_exact()
#         p_direct_mc = e.prob_correct_approximate(e.competencies)
#
#         print(p_direct_exact)
#         print(p_direct_mc)
#         print("---__------------")
#
#
#
#     # p_liquid = e.prob_liquid()
