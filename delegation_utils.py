import random
import numpy as np
import delegationForest as DF
import networkx as nx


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
        adjusted_competencies = [comp * guru_chance / mean_competency for comp in competencies]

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
    neighbour_acc_pairs.append((competencies[voter], voter))  # allow delegating to yourself if applicable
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
    :param args: list containing True or False depending on whether or not the delegation probabilities should be weighted
    :return: Cost - number of pairwise comparisons required to implement this mechanism
    """
    weighted = args[0]
    neighbour_acc_pairs = [(competencies[n], n) for n in list(network.neighbors(voter))]
    # scores = [accuracy_score(y_true=y_true, y_pred=y_pred, normalize=True) for y_pred in y_preds]

    # gurus, guru_identities = get_gurus(delegations, return_boolean_only=False)
    neighbour_gurus = {
        j[1]: delegations.get_guru_of_voter(j[1]) for j in neighbour_acc_pairs
    }
    neighbour_guru_accs = {
        j: competencies[g] for (j, g) in neighbour_gurus.items()
    }
    # record accuracy gain for each more accurate voter (my acc - your guru's acc)
    # There should always be a non-zero number of voters with positive gain since we're selecting the least accurate
    # we're recording "potential delegates" so we should record the accuracy of each voter's guru, not their own acc
    gain = [(neighbour_guru_accs[neighbour_acc_pairs[j][1]] - competencies[voter], neighbour_acc_pairs[j][1]) for j in range(len(neighbour_acc_pairs)) if
            neighbour_guru_accs[neighbour_acc_pairs[j][1]] > competencies[voter]]
    if weighted:
        guru_weights = delegations.get_guru_weights()
        gain = [(g[0] / (guru_weights[neighbour_gurus[g[1]]]), g[1]) for g in gain]
    gain_sum = sum([g[0] for g in gain])

    del_probs = []
    for g in gain:
        if len(del_probs) == 0:
            del_probs.append((g[0] / gain_sum, g[1]))
        else:
            # keep first index of del_probs as running sum so we can use random float for probabilistic selection
            del_probs.append((del_probs[-1][0] + g[0] / gain_sum, g[1]))

    prob = random.random()
    for i in range(len(del_probs)):
        if prob <= del_probs[i][0]:
            if delegations.add_delegation(voter, del_probs[i][1]):
                break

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
    # sorted(neighbour_acc_pairs, key=lambda voter_weights: voter_weights[1])    # should be unnecessary to sort, right?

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
    neighbour_degree_pairs.append((voter, network.degree(voter)))  # allow delegating to yourself
    neighbour_degree_pairs.sort(key=lambda x: x[0], reverse=True)  # sort by descending degree

    for (d, j) in neighbour_degree_pairs:
        # neighbours are sorted by degree in decreasing order
        # delegate to first option which is allowable
        if delegations.add_delegation(voter, j):
            break
    return 0


def delegation_graph_stars_and_chains(election, args):
    """
    Make a stars and chains graph corresponding to the relevant arguments.
    Two possible argument formats:
    1. (c, c_size, s, s_size)
    2. (c, c_size, c_comp, s, s_size, s_comp)
    Where,
    c <- number of chain components
    c_size <- size of each chain
    c_comp <- competency of each chain guru
    (similarly for s args)
    If len(args) == 4 then rely on competency selection/placement methods from the config file.
    :param election: the election running this method
    :param args:
    :return:
    """
    c, c_size, c_comp, s, s_size, s_comp = 0, 0, 0, 0, 0, 0
    if len(args) == 4:
        (c, c_size, s, s_size) = args
    elif len(args) == 6:
        (c, c_size, c_comp, s, s_size, s_comp) = args
    else:
        exit(f"Incompatible arguments given for stars and chains: {args}")
    current_num_voters = 0
    delegations = []
    competencies = []
    guru_weights = dict()

    # create each star
    for p in range(s):
        current_guru = current_num_voters
        guru_weights[current_guru] = 1 + s_size
        for d in range(1 + s_size):
            delegations.append(current_guru)
            competencies.append(s_comp)
            current_num_voters += 1

    # create each large component
    for p in range(c):
        guru_weights[current_num_voters] = 1 + c_size
        delegations.append(current_num_voters)
        competencies.append(c_comp)
        for _ in range(c_size):
            delegations.append(current_num_voters)
            competencies.append(c_comp)
            current_num_voters += 1
        current_num_voters += 1

    if len(args) == 6:
        election.competencies = competencies
        election.competencies_are_placed = True
        election.competencies_is_set = True

    return delegations


def delegation_graph_competence_based_attachment_simple(election, args):
    """
    Description from Shiri:
    For $n$ iterations, in each iteration you add one voter; now, in iteration $i$ you make the voter be a guru with
    probability $p$, in which case its competence is sampled from $C$; and with probability $1 - p$ you make it
    delegate, in which case you select her guru with probability proportional to the competence of the guru.
    :param election:
    :param args:
    :return:
    """
    assert election.competencies_is_set and election.competencies_are_placed

    p = args[0]
    num_voters = election.n

    delegations = []
    guru_competencies = dict()
    for i in range(num_voters):
        if len(delegations) == 0 or random.random() < p:
            delegations.append(i)
            guru_competencies[i] = election.competencies[i]
        else:
            # i is not a guru; should delegate to a guru proportional to their competencies
            comps = [(g, comp) for g, comp in guru_competencies.items()]
            w = [c[1] for c in comps]
            r_choice = random.choices(comps, weights=w)
            j, j_comp = r_choice[0]
            delegations.append(j)
    return delegations


def delegation_graph_competence_based_attachment(election, args):
    """
    Description from Shiri:
    Roll with probability $p$ and probability $1-p$ which voters will be \textit{active} and which ones will
    delegate their vote. After fixing the set of active voters. Iterate over the set of delegators one by one and
    attach it to one of the other voter with probability proportional to the node degree. It is important to note
    that after we attach a delegator to the active component the next voter can delegate to one of the voters
    delegating and not just the active voters.
    :param election:
    :param args:
    :return:
    """
    assert election.competencies_is_set and election.competencies_are_placed

    delegation_chance = args[0] # chance of each voter delegating
    if len(args) > 1:
        attachment_factor = args[1]
    else:
        attachment_factor = 1.0
    num_voters = election.n

    delegations = []
    del_graph = nx.DiGraph()
    guru_competencies = dict()
    for i in range(num_voters):
        if len(delegations) == 0 or random.random() < delegation_chance:
            delegations.append(i)
            guru_competencies[i] = election.competencies[i]

            # add voter as new node with no connections
            del_graph.add_node(i)
        else:
            # i is not a guru; should delegate to any other voter proportional to their in_degree
            in_degrees = np.asarray([1+del_graph.in_degree(j) for j in del_graph.nodes])
            nodes = list(del_graph.nodes)
            weights = np.power(in_degrees, attachment_factor).tolist()
            # print("Delegating to someone with probabilities:")
            # print(weights)
            # print(in_degrees.tolist())
            j = random.choices(population=nodes, weights=weights)[0]
            # print(f"Delegating to {j}")
            delegations.append(j)
            del_graph.add_node(i)
            del_graph.add_edge(i, j)
    return delegations


def delegation_distance_from_optimal_weights(election, viscosity=None):
    """
    Calculate the distance between Grofman's optimal weights and the current weights for voters of the given competence,
    delegations, and alpha.
    Difference we calculate is the l2 norm.
    :param election:
    :return:
    """

    num_voters = election.n

    # should incorporate viscosity of the election if no viscosity given
    real_weights = sorted(election.delegations.get_guru_weights(viscosity=viscosity).values(), reverse=True)

    opt_weights = election.delegations.get_guru_accuracies(election.competencies).values()  # get current guru accuracies
    opt_weights = [np.log(w / (1.0001 - w)) for w in opt_weights]  # optimal weight for each accuracy
    # opt_weights = sorted([num_voters * w / np.sum(opt_weights) for w in opt_weights], reverse=True)
    opt_weights = sorted([sum(real_weights) * w / np.sum(opt_weights) for w in opt_weights], reverse=True)

    # get difference of two lists
    real_weights = np.array(real_weights)
    opt_weights = np.array(opt_weights)

    diff = np.sqrt(np.sum((real_weights - opt_weights) ** 2))

    return diff


def optimize_alpha(total_weight, log_sum, logs, polynomial_coefficients, alpha):
    """
    Determine the optimal alpha based on the weights of voters to the Grofman weights.
    Note that polynomial powers can be computed from the coefficients since the list is ordered and contains an element
    for every value between 0 and max_distance.

    :param total_weight: Total weight in the system at the current alpha
    :param log_sum: sum of log(q/1-q) expressions
    :param logs: log(q/1-q) for each voter competence; proportional to optimal weight
    :param polynomial_coefficients: n voter_weights m list where item (v, d) contains number of voters at distance d from
    the voter v. First zero value should occur only after the distance where that voter receives no more delegations.
    :param alpha: Current value of alpha
    :return:
    """

