import Election as EL
import delegationForest as DF
import numpy as np
import math
from scipy.special import comb
from matplotlib import pyplot as plt


def plot_chain_and_star_weight(chain_size=None, star_size=None, alpha_min=0, alpha_max=1):
    """
    Plot weight of a single component each of a chain and star when given the total number of voters (parameter
    includes guru and number of delegators).
    :param chain_size:
    :param star_size:
    :param alpha_min:
    :param alpha_max:
    :return:
    """
    points = 100
    alpha_vals = [(i * (alpha_max - alpha_min) + alpha_min) / points for i in range(points)]

    if chain_size is not None:
        chain_weights = [(a ** (chain_size + 1) - 1) / (a - 1) for (idx, a) in enumerate(alpha_vals)]
        plt.plot([i / points for i in range(len(chain_weights))], chain_weights, label=f"chain; size {chain_size}")

    if star_size is not None:
        star_weights = [1 + a * star_size for (idx, a) in enumerate(alpha_vals)]
        plt.plot([i / points for i in range(len(star_weights))], star_weights, label=f"star; size {star_size}")

    plt.legend()
    plt.xlabel("alpha")
    plt.ylabel("Weight")
    plt.title("Weight of chain and star trees as alpha varies")
    plt.show()


def calculate_homogeneous_group_accuracy(n=10, p=0.9):
    """
    Calculate group accuracy given n voters that all have the same competence and vote independently. Based on Theorem 1
    in Grofman's 13 Theorem's paper.
    :param n:
    :param p:
    :return:
    """
    m = math.ceil(n / 2)
    s = 0

    for h in range(m, n + 1):
        s += comb(n, h, exact=True) * (p ** h) * (1 - p) ** (n - h)
    return s


def calculate_equivalent_group_size(n=10, p=0.9, x=0.1):
    """
    From Theorem 2 in Grofman's paper, a group of size n+y with competence p-voter_weights has equal group accuracy to a group
    of size n with competence p if y is chosen according to the formula implemented here.
    Returns the value of y that should be added to n if all other parameters are as given.
    :param n:
    :param p:
    :param x:
    :return:
    """

    t = 0.25 * x * (2 * p - 1 - x)
    t = t / (p * (1 - p) * (p - x - 0.5) ** 2)
    t *= n
    return t


def calculate_chain_and_component_accuracy(l=10, delegators_per_l=10, l_comp=0.8, s=3, delegators_per_s=3, s_comp=0.6,
                                           viscosity=1.0):
    """
    Create s small components of same size with gurus receiving all their delegations directly and l large components
    that receive all their delegations in the form of a chain (e.g. each delegator receives exactly 1 direct delegation)
    Calculate the accuracy of the system as a whole.
    :param l: Number of large components
    :param delegators_per_l: Length of chain underneath each large component. Not including guru.
    :param l_comp: Competency of large component gurus.
    :param s: Number of large components
    :param delegators_per_s: Size of group underneath each small component. Not including guru.
    :param s_comp: Competency of small component gurus.
    :param viscosity: Viscosity
    :return:
    """
    current_num_voters = 0
    delegations = []
    competencies = []
    guru_weights = dict()

    # create each small component
    for p in range(s):
        current_guru = current_num_voters
        guru_weights[current_guru] = 1 + delegators_per_s
        for d in range(1 + delegators_per_s):
            delegations.append(current_guru)
            competencies.append(s_comp)
            current_num_voters += 1

    # create each large component
    for p in range(l):
        chain_size = delegators_per_l
        guru_weights[current_num_voters] = 1 + chain_size
        delegations.append(current_num_voters)
        competencies.append(l_comp)
        for _ in range(chain_size):
            delegations.append(current_num_voters)
            competencies.append(l_comp)
            current_num_voters += 1
        current_num_voters += 1

    delegation_forest = DF.forest_from_delegations(delegations, viscosity=viscosity)

    competencies = [competencies[idx] for idx in range(len(delegations)) if idx in guru_weights.keys()]
    guru_weights = delegation_forest.get_guru_weights()
    guru_weights = [guru_weights[w_idx] for w_idx in guru_weights.keys()]

    # a bit hacky but simplest way to access the accuracy function without code replication or refactoring
    config = {
        "election": {
            "num_voters": 100,
            "num_samples": 100000
            # "num_samples": 100
        },
        "viscosity": {
            "alpha": viscosity,
            "skip_delegation": True
        }
    }

    e = EL.Election(config)
    acc = e.prob_correct_approximate(competencies, weights=guru_weights)

    # guru_weight_set = sorted(list(set([round(g, 3) for g in guru_weights])))
    if viscosity == 1:
        guru_weights = [round(1 + viscosity * delegators_per_s, 3),
                        delegators_per_l + 1]
    else:
        guru_weights = [round(1 + viscosity * delegators_per_s, 3),
                        round((viscosity ** (delegators_per_l + 1) - 1) / (viscosity - 1), 3)]
    # print(f"# small parts: {num_small_parts} of size {delegators_per_part}")
    # print(f"# large chains: 1 of size {chain_size}")
    # print(f"Accuracy, Competence, Viscosity")
    print(f"{round(acc, 5)}, {s_comp}, {l_comp}, {round(viscosity, 3)}, {guru_weights}")
    # print("-------------------------")
    return round(acc, 5), s_comp, l_comp, round(viscosity, 3), guru_weights


def plot_stars_and_chains_accuracy():
    """

    :return:
    """
    # plt.rcParams.update({'font.size': 12})
    plt.rc('figure', titlesize=12)
    plt.rc('axes', labelsize=12)
    plt.figure(figsize=(6.4, 3.1))
    sc_result_dict = {
        (0.6, 0.5): [],
        (0.7, 0.5): [],
        (0.8, 0.5): [],
        (0.9, 0.5): [],
        (1, 0.5): []
    }
    for (s_comp, l_comp), accs in sc_result_dict.items():
        for v in range(0, 101):
            acc, s_comp, l_comp, viscosity, guru_weights = calculate_chain_and_component_accuracy(l=3,
                                                                                                  delegators_per_l=29,
                                                                                                  l_comp=l_comp,
                                                                                                  s=6,
                                                                                                  delegators_per_s=4,
                                                                                                  s_comp=s_comp,
                                                                                                  viscosity=v * 0.01)
            accs.append(acc)
        plt.plot(accs, label=f"$s_{{comp}} = {s_comp}$")
        # print(sc_result_dict)

    plt.title("Accuracy across Stars and Chains models")
    plt.ylim((0.5, 1.05))
    plt.ylabel("Accuracy")
    plt.xlabel("$\\alpha$")
    plt.xticks(ticks=range(0, 101, 10), labels=[f"{round(i/100, 2)}" for i in range(0, 101, 10)])
    plt.legend(loc="lower left", ncols=3)
    plt.tight_layout(rect=(0, -0.05, 1, 1.03))
    plt.show()



print(f"Accuracy, s_comp, l_comp, Viscosity, [s_weight, l_weight]")
plot_stars_and_chains_accuracy()

# print(f"Accuracy, s_comp, l_comp, Viscosity, [s_weight, l_weight]")
# # for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
# sc_result_dict = dict()
# for v in range(0, 101):
#     acc, s_comp, l_comp, viscosity, guru_weights = calculate_chain_and_component_accuracy(l=3,
#                                                                                           delegators_per_l=29,
#                                                                                           l_comp=0.50,
#                                                                                           s=6,
#                                                                                           delegators_per_s=4,
#                                                                                           s_comp=0.6,
#                                                                                           viscosity=v * 0.01)
