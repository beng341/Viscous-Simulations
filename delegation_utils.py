import random
import numpy as np


def should_delegate(voter, mechanism, guru_chance, competencies, args):
    """
    Return true if the given voter should delegate under the current parameters. Return False otherwise.
    Likely chosen using some randomization.
    :param voter:
    :param mechanism:
    :param guru_chance:
    :param competencies:
    :param args:
    :return:
    """
    if mechanism == "confidence_based":
        # more likely to delegate if you have lower competency
        # On average, there is about a guru_chance chance of delegating.
        mean_competency = np.mean(competencies)
        adjusted_competencies = [comp * guru_chance/mean_competency for comp in competencies]

        # adjusted_competencies = [ac/sum(adjusted_competencies) for ac in adjusted_competencies]
        adjusted_mean = np.mean(adjusted_competencies)
        guru_chance = adjusted_competencies[voter]
        # guru_chance = competencies[voter]

    return random.random() < (1 - guru_chance)


def delegate_random(voter, network, competencies, delegations, args=None):
    """
    Find a random neighbour to delegate to, or try all and find they all lead to a cycle
    :param voter: The voter that has been chosen to do a delegation.
    :param network:
    :param competencies:
    :param delegations:
    :param args:
    :return: Cost. Since we have no comparisons, I guess cost is 0? Feels a bit wrong...
    """

    neighbours = list(network.neighbors(voter))
    random.shuffle(neighbours)
    for j in neighbours:
        if delegations.add_delegation(voter, j):
            break
    return 0


def delegate_max(voter, network, competencies, delegations, args=None):
    """
    Delegate to most accurate neighbour that won't cause a cycle, including yourself as an option.
    To run this, a voter must compare all neighbours once for a cost of |neighbours| comparisons total.
    :param voter: The voter that has been chosen to do a delegation.
    :param network:
    :param competencies:
    :param delegations:
    :param args:
    :return: Cost - number of pairwise comparisons that must happen to learn all competencies.
    """

    neighbour_acc_pairs = [(competencies[n], n) for n in list(network.neighbors(voter))]
    neighbour_acc_pairs.append((competencies[voter], voter))    # allow delegating to yourself if applicable
    neighbour_acc_pairs.sort(key=lambda x: x[0], reverse=True)  # sort from most to least accurate

    for (c, j) in neighbour_acc_pairs:
        if delegations.add_delegation(voter, j):
            break
    return len(neighbour_acc_pairs)


def delegate_proportional_better(voter, network, competencies, delegations, args=None):
    """
    Delegate to a more competent neighbour with probability proportional to how much better they are
    :param voter: The voter that has been chosen to do a delegation.
    :param network:
    :param competencies:
    :param delegations:
    :param args:
    :return: Cost - number of pairwise comparisons required to implement this mechanism
    """
    return 0


def delegate_random_better(voter, network, competencies, delegations, args=None):
    """
    Delegate to a randomly chosen neighbour that is more competent than yourself.
    To run this, iterate through random neighbours until finding one that is more competent and can accept your
    delegation. Cost is number of neighbours you must compare with before success.
    :param voter: The voter that has been chosen to do a delegation.
    :param network:
    :param competencies:
    :param delegations:
    :param args:
    :return:
    """

    my_competency = competencies[voter]
    cost = 0

    neighbour_acc_pairs = [(competencies[n], n) for n in list(network.neighbors(voter))]
    random.shuffle(neighbour_acc_pairs)
    for neighbour_comp, neighbour_idx in neighbour_acc_pairs:
        cost += 1
        if neighbour_comp > my_competency:
            if delegations.add_delegation(voter, neighbour_idx):
                break
    return cost


def delegate_confidence_based(voter, network, competencies, delegations, args=None):
    """
    This implements one instance of a Confidence-Based Delegation Mechanism taken from Manon Revel and Daniel Halpern's
    paper (something like "In Defense of Fluid Democracy").
    Choose whether to delegate based on competence. If delegating, delegate uniformly at random.
    They allow cycles but we do not allow them.
    :param voter:
    :param network:
    :param competencies:
    :param delegations:
    :param args:
    :return:
    """
    # code copied from random delegation method but kept a separate method in case I want to make changes to either
    # this or the random method
    neighbours = list(network.neighbors(voter))
    random.shuffle(neighbours)
    for j in neighbours:
        if delegations.add_delegation(voter, j):
            break
    return 0


def delegate_continuous(voter, network, competencies, delegations, args=None):
    """
    This implements one instance of a Continuous Delegation Mechanism taken from Manon Revel and Daniel Halpern's
    paper (something like "In Defense of Fluid Democracy").
    Choose whether to delegate based on a fixed parameter. If delegating, delegate to any other voter but with higher
    probability of delegating to more accurate voters.
    They allow cycles but we do not allow them.
    :param voter:
    :param network:
    :param competencies:
    :param delegations:
    :param args:
    :return: Cost of this mechanism. Since we essentially need to know all voters' competencies, this should be equal
    to the number of voters. Cost doesn't perfectly align with this mechanism though.
    """

    neighbour_acc_pairs = [(i, competencies[i]) for i in list(network.neighbors(voter))]
    # sorted(neighbour_acc_pairs, key=lambda x: x[1])    # should be unnecessary to sort, right?

    competence_sum = sum([pair[1] for pair in neighbour_acc_pairs])
    rand_value = random.uniform(0, competence_sum)

    attempts_max = 100
    # in case a delegation is blocked by a cycle, just try another one.
    for _ in range(attempts_max):
        ongoing_sum = 0
        # iterate through neighbours until finding the one whose competence covers the space
        # that our randomly chosen value occupies
        for idx, comp in neighbour_acc_pairs:
            ongoing_sum += comp

            if ongoing_sum > rand_value:
                if delegations.add_delegation(voter, idx):
                    return len(competencies)
    return len(competencies)


def delegate_degree(voter, network, competencies, delegations, args=None):
    """
    Have voters delegate to their most connected neighbour.
    May later add some argument to make this probabilistic but for now it's like "max" but for degrees.
    :param voter:
    :param network:
    :param competencies:
    :param delegations:
    :param args:
    :return: Cost of this mechanism. Since we essentially need to know all voters' competencies, this should be equal
    to the number of voters. Cost doesn't perfectly align with this mechanism though.
    """

    neighbours = list(network.neighbors(voter))
    h = hash(network)
    neighbour_degree_pairs = [(network.degree(n_idx), n_idx) for n_idx in list(network.neighbors(voter))]
    neighbour_degree_pairs.append((voter, network.degree(voter)))   # allow delegating to yourself
    neighbour_degree_pairs.sort(key=lambda x: x[0], reverse=True)   # sort by descending degree

    for (d, j) in neighbour_degree_pairs:
        # neighbours are sorted by degree in decreasing order
        # delegate to first option which is allowable
        if delegations.add_delegation(voter, j):
            break
    return 0
