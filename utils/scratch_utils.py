import Election as EL
import delegationForest as DF
import numpy as np
import math
from scipy.special import comb


def calculate_homogeneous_group_accuracy(n=10, p=0.9):
    """
    Calculate group accuracy given n voters that all have the same competence and vote independently. Based on Theorem 1
    in Grofman's 13 Theorem's paper.
    :param n:
    :param p:
    :return:
    """
    m = math.ceil(n/2)
    s = 0

    for h in range(m, n+1):
        s += comb(n, h, exact=True)*(p**h)*(1-p)**(n-h)
    return s


def calculate_equivalent_group_size(n=10, p=0.9, x=0.1):
    """
    From Theorem 2 in Grofman's paper, a group of size n+y with competence p-x has equal group accuracy to a group
    of size n with competence p if y is chosen according to the formula implemented here.
    Returns the value of y that should be added to n if all other parameters are as given.
    :param n:
    :param p:
    :param x:
    :return:
    """

    t = 0.25*x*(2*p - 1 - x)
    t = t/(p*(1-p)*(p - x - 0.5)**2)
    t *= n
    return t


def calculate_chain_and_component_accuracy(l=10, delegators_per_l=10, l_comp=0.8, s=3, delegators_per_s=3, s_comp=0.6, viscosity=1.0):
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
        guru_weights[current_guru] = 1+delegators_per_s
        for d in range(1+delegators_per_s):
            delegations.append(current_guru)
            competencies.append(s_comp)
            current_num_voters += 1

    # create each large component
    for p in range(l):
        chain_size = delegators_per_l
        guru_weights[current_num_voters] = 1+chain_size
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
    e = EL.Election(n=len(delegations), viscosity=viscosity, num_samples=10000)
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


# n = 1
# p = 0.9
# x = 0.2
#
# y = calculate_equivalent_group_size(n=n, p=p, x=x)
# print(f"n = {n}, p = {p}, x = {x}, y={y}")
#
#
n = 3
p = 0.55
acc = calculate_homogeneous_group_accuracy(n, p)
print(f"n = {n}, p = {p}, acc = {acc}")
#
# acc = calculate_homogeneous_group_accuracy(math.ceil(n+y), p-x)
# print(f"n = {math.ceil(n+y)}, p = {p-x}, acc = {acc}")
# acc = calculate_homogeneous_group_accuracy(math.ceil(n+y)-1, p-x)
# print(f"n = {math.ceil(n+y)-1}, p = {p-x}, acc = {acc}")




print(f"Accuracy, s_comp, l_comp, Viscosity, [s_weight, l_weight]")
# for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
for v in range(0, 101):
    calculate_chain_and_component_accuracy(l=3,
                                           delegators_per_l=30,
                                           l_comp=0.51,
                                           s=6,
                                           delegators_per_s=4,
                                           s_comp=0.65,
                                           viscosity=v*0.01)

print("\n\n\n")

print(f"Accuracy, s_comp, l_comp, Viscosity, [s_weight, l_weight]")
# for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
for v in range(0, 101):
    calculate_chain_and_component_accuracy(l=3,
                                           delegators_per_l=30,
                                           l_comp=0.51,
                                           s=6,
                                           delegators_per_s=4,
                                           s_comp=0.75,
                                           viscosity=v*0.01)

print("\n\n\n")

print(f"Accuracy, s_comp, l_comp, Viscosity, [s_weight, l_weight]")
# for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
for v in range(0, 101):
    calculate_chain_and_component_accuracy(l=3,
                                           delegators_per_l=30,
                                           l_comp=0.51,
                                           s=6,
                                           delegators_per_s=4,
                                           s_comp=0.85,
                                           viscosity=v*0.01)

print("\n\n\n")

print(f"Accuracy, s_comp, l_comp, Viscosity, [s_weight, l_weight]")
# for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
for v in range(0, 101):
    calculate_chain_and_component_accuracy(l=3,
                                           delegators_per_l=30,
                                           l_comp=0.51,
                                           s=6,
                                           delegators_per_s=4,
                                           s_comp=0.95,
                                           viscosity=v*0.01)