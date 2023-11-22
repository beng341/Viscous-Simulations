#!/usr/bin/env python3

import config
import delegation_utils
import utils.network_utils as nu
from Election import Election
from utils import file_utils as fu
import networkx as nx
import numpy as np
import os
import copy
import sys
import time
import math


class Experiment:

    def __init__(self):

        self.config_data = None

        self.voter_network_type = None
        self.voter_network_args = None

        self.competencies_dist = None
        self.competencies_args = None
        self.competence_placement = None

        self.delegation_mech = None
        self.delegation_args = None
        self.guru_chance = None

        self.trials = 0
        self.num_voters = 0

        # the results the experiment will return
        self.calculate_liquid_prob = False
        self.calculate_direct_prob = False

        self.calculate_grofman_distance = False
        self.grofman_distances = []

        self.calculate_gini_weight_index = False
        self.gini_indices_guru_weight = []

        self.calculate_banzhaf_weight_index = False
        self.banzhaf_indices_guru_weight = []

        self.calculate_gini_chain_length_index = False
        self.gini_indices_chain_lengths = []


        self.avg_chain_sizes = []

        self.num_samples = 1000

        self.elections = []
        self.results = []

        self.cpu_time = None

    def run(self, verbose=True):
        """
        Run the experiment defined by the current variable values.
        Yield the list of results as it is created to allow for saving results incrementally.
        :return:
        """

        for i in range(self.trials):
            el = Election(config=self.config_data)
            trial_results = []

            if not el.skip_delegation:
                el.set_voter_network(self.voter_network_type, self.voter_network_args)
                el.delegations.voter_network = el.network
                # create competence values, independent of location
                el.set_competencies(self.competencies_dist, self.competencies_args)
                # place competence values on the voter network
                el.place_competencies(self.competence_placement)
                if self.calculate_liquid_prob:
                    el.set_delegations(guru_chance=self.guru_chance, mechanism=self.delegation_mech, args=self.delegation_args)

            if el.skip_delegation:
                # create empty voter network just so it exists
                el.set_voter_network("empty")

                # place competencies; some delegation graph methods will do this again but
                # others will rely on it already being done
                if not el.competencies_is_set:
                    el.set_competencies(self.competencies_dist, self.competencies_args)
                if not el.competencies_are_placed:
                    el.place_competencies(self.competence_placement)

                # create delegation network
                if self.calculate_liquid_prob:
                    dgt = self.config_data["viscosity"]["delegation_graph_type"]
                    dga = self.config_data["viscosity"]["delegation_graph_args"]
                    el.set_delegations(delegation_graph_type=dgt, delegation_graph_args=dga)

            if verbose:
                print(f"num voters: {el.n}")
                print(f"# gurus: {len(el.delegations.get_gurus())}")
                print(f"sorted guru weights: {sorted(el.delegations.get_guru_weights().values(), reverse=True)}")
                print(f"guru accuracies: {el.delegations.get_guru_accuracies(el.competencies).values()}")
                print(f"all accuracies: {el.competencies}")

            # add a result_accuracy value for each method of calculating accuracy
            if self.calculate_direct_prob:
                trial_results.append(el.prob_direct())
            else:
                trial_results.append(-1)
            if self.calculate_liquid_prob:
                trial_results.append(el.prob_liquid())
            else:
                trial_results.append(-1)

            if self.config_data["viscosity"]["find_optimal_alpha"]:
                # find optimal alpha given the current competencies and delegation graph
                alpha_opt, opt_acc, opt_acc_std = el.get_optimal_alpha(self.config_data["viscosity"]["num_alphas_to_test"], trials_to_run=self.config_data["viscosity"]["optimal_alpha_search_trials"])
                dist_from_optimal = delegation_utils.delegation_distance_from_optimal_weights(el, viscosity=alpha_opt)
                el.optimal_alphas.append(alpha_opt)
                trial_results.append(alpha_opt)
                trial_results.append(opt_acc)
                trial_results.append(opt_acc_std)
                trial_results.append(dist_from_optimal)

            if self.calculate_gini_chain_length_index:
                # Get chain lengths associated with each guru; take their mean
                chain_lengths = dict()
                for i in range(self.num_voters):
                    guru = el.delegations.get_guru_of_voter(i)
                    if guru not in chain_lengths:
                        chain_lengths[guru] = []
                    chain_lengths[guru].append(len(el.delegations.get_path_from_voter_to_guru(i, guru)))
                chain_length_means = dict()
                means = []
                for guru, chains in chain_lengths.items():
                    chain_length_means[guru] = np.mean(chains)
                    means.append(np.mean(chains))

                # Get gini index of all the mean chain lengths
                chain_length_gini = nu.calculate_gini_index(means)
                self.gini_indices_chain_lengths.append(chain_length_gini)

            if self.calculate_grofman_distance:
                dist = delegation_utils.delegation_distance_from_optimal_weights(el)
                self.grofman_distances.append(dist)

            if self.calculate_gini_weight_index:
                guru_weights = list(el.delegations.get_guru_weights().values())
                guru_gini = nu.calculate_gini_index(guru_weights)
                self.gini_indices_guru_weight.append(guru_gini)

            if self.calculate_banzhaf_weight_index:
                guru_weights = list(el.delegations.get_guru_weights().values())
                guru_banzhaf = nu.calculate_banzhaf_index(guru_weights)
                self.banzhaf_indices_guru_weight.append(guru_banzhaf)



            self.elections.append(el)
            self.results.append(trial_results)

            yield trial_results

    def mean_results(self):
        """
        Assuming experiment is complete, return the average accuracy of each different method.
        :return:
        """
        assert len(self.results) == self.trials

        arr = np.array(self.results)
        return arr.mean(axis=0).tolist()

    def std_results(self):
        """
        Assuming experiment is complete, return the average accuracy of each different method.
        :return:
        """
        assert len(self.results) == self.trials

        arr = np.array(self.results)
        return arr.std(axis=0).tolist()


def experiment_results_dict(config_data, experiment):
    """
    Return a dict containing all the results requested in the output section of the config file.
    Return dict should have two entries, one giving a list of the names of each output and another giving the value of
    each output variable.
    TODO: This description of return values is wrong. Should update.
    :param config_data:
    :param experiment: A single experiment or a batch of experiments.
    :return:
    """

    # so that we can assume experiment is a list of Experiments
    # can't check if it is an Experiment directly due to weird python reasons related to executing this file as main
    if not isinstance(experiment, list):
        experiment = [experiment]

    results = dict()

    if "calculate_direct_prob" in config_data["experiment"] and config_data["experiment"]["calculate_direct_prob"]:
        ex_results = [ex.mean_results() for ex in experiment]
        accs = [r[0] for r in ex_results]
        results["direct_acc"] = np.mean(accs)

        ex_results = [ex.std_results() for ex in experiment]
        stds = [r[0] for r in ex_results]
        results["direct_acc_std"] = np.mean(stds)

    if "calculate_liquid_prob" in config_data["experiment"] and config_data["experiment"]["calculate_liquid_prob"]:
        ex_results = [ex.mean_results() for ex in experiment]
        accs = [r[1] for r in ex_results]
        results["liquid_acc"] = np.mean(accs)

        ex_results = [ex.std_results() for ex in experiment]
        stds = [r[1] for r in ex_results]
        results["liquid_acc_std"] = np.mean(stds)

    if "find_optimal_alpha" in config_data["viscosity"] and config_data["viscosity"]["find_optimal_alpha"]:
        # collect alpha_opt from each election in experiments being output here
        # take the mode? as the optimal alpha
        # and also calculate the fraction of values that are not 1, output separately

        # can get results of each election by looking at index 2 of each value within ex.results
        opt_alphas = []
        opt_distances = []
        opt_accs = []
        opt_acc_stds = []
        for ex in experiment:
            for r in ex.results:
                opt_alphas.append(r[2])
                opt_accs.append(r[3])
                opt_acc_stds.append(r[4])
                opt_distances.append(r[5])
        from scipy.stats import mode
        opt_alpha = mode(opt_alphas)[0].tolist()
        opt_alpha_acc = np.mean(opt_accs)
        opt_acc_std = np.mean(opt_acc_stds)
        number_of_ones = opt_alphas.count(1)

        # most common optimal alpha value
        results["optimal_alpha"] = opt_alpha
        results["opt_alpha<1"] = (len(opt_alphas) - number_of_ones)/len(opt_alphas)
        results["optimal_alpha_liquid_acc"] = opt_alpha_acc
        results["optimal_alpha_liquid_acc_std"] = opt_acc_std

        # fraction of trials in which the optimal value of alpha was less than 1
        results["opt_alpha_dist_from_grofman"] = np.mean(opt_distances)

    if "cpu_time_ms" in config_data["output"] and config_data["output"]["cpu_time_ms"]:
        times = [ex.cpu_time for ex in experiment]
        results["cpu_time_ms"] = int(np.mean(times))

    if "chain_length" in config_data["output"] and config_data["output"]["chain_length"]:
        results["avg_chain_sizes"] = np.mean([ex.avg_chain_sizes for ex in experiment])

    if "grofman_distance" in config_data["output"] and config_data["output"]["grofman_distance"]:
        dists = [ex.grofman_distances for ex in experiment]
        results["actual_alpha_dist_from_grofman"] = np.mean(dists)

    return results


def experiments_from_config_params(all_experiment_params):

    all_experiments = []

    for param_dict in all_experiment_params:
        ex = single_experiment_from_config(param_dict)
        all_experiments.append(ex)

    return all_experiments


def single_experiment_from_config(param_dict):
    """

    :param param_dict:
    :return:
    """
    ex = Experiment()
    ex.config_data = param_dict

    ex.voter_network_type = param_dict["election"]["voter_network_type"]
    ex.voter_network_args = param_dict["election"]["voter_network_args"]

    ex.competencies_dist = param_dict["election"]["competencies_dist"]
    ex.competencies_args = param_dict["election"]["competencies_args"]
    ex.competence_placement = param_dict["viscosity"]["competence_placement_method"]

    ex.delegation_mech = param_dict["delegation"]["delegation_mech"]
    ex.delegation_args = param_dict["delegation"]["delegation_args"]
    ex.guru_chance = param_dict["delegation"]["guru_chance"]

    ex.trials = param_dict["experiment"]["trials"]
    # number of voters will be overwritten if using custom voter_network or delegation_graph_args
    ex.num_voters = param_dict["election"]["num_voters"]

    ex.calculate_liquid_prob = param_dict["experiment"]["calculate_liquid_prob"]
    ex.calculate_direct_prob = param_dict["experiment"]["calculate_direct_prob"]
    ex.calculate_avg_chain_length = param_dict["output"]["chain_length"]
    ex.calculate_grofman_distance = param_dict["output"]["grofman_distance"]
    ex.calculate_gini_weight_index = param_dict["output"]["guru_weight_gini_index"]
    ex.calculate_banzhaf_weight_index = param_dict["output"]["guru_weight_banzhaf_index"]
    ex.calculate_gini_chain_length_index = param_dict["output"]["chain_length_gini_index"]

    ex.num_samples = param_dict["election"]["num_samples"]

    if ex.voter_network_type == "folder":
        # get file paths from file_utils
        # for each file path:
            # deepcopy param_dict
            # change network type to custom and add network path attribute
            # call this recursively

        folder_path = param_dict["election"]["voter_network_path"]
        if not os.path.isabs(folder_path):
            folder_path = os.path.abspath(folder_path)
        paths = fu.file_paths_in_folder(folder_path=folder_path, extension=".edges")

        batch_experiments = []
        for path in paths:
            new_param_dict = copy.deepcopy(param_dict)
            new_param_dict["election"]["voter_network_type"] = "custom"
            new_param_dict["election"]["voter_network_path"] = os.path.join(folder_path, path)

            batch_experiments.append(single_experiment_from_config(new_param_dict))
        return batch_experiments
    elif ex.voter_network_type == "custom":
        path = param_dict["election"]["voter_network_path"]
        edges = nu.read_network_file(path)
        dg = nx.DiGraph()
        dg.add_edges_from(edges)
        ex.voter_network_type = dg

        ex.num_voters = len(dg.nodes)

    return ex


def run_batch_experiments(experiments):
    """
    Run a list of experiments. Compute result_accuracy metrics on the entire list of experiments as a whole.
    :return:
    """
    for idx, ex in enumerate(experiments):
        print(f"Starting experiment {idx+1} of {len(experiments)}")
        run_single_experiment(ex)
        print(f"Finished experiment {idx} of {len(experiments)}")


def run_single_experiment(experiment):
    """
    Run one experiment. Compute results (e.g. mean liquid acc over all trials) only for the single experiment.
    :param experiment:
    :return: No return value needed since the experiment will save the results.
    """
    iteration = 0
    start_time = time.time()
    print(f"Starting experiment with {experiment.trials} trials")
    for results in experiment.run(verbose=False):
        iteration += 1
        if iteration % 5 == 0:
            print(f"Finished trial {iteration} of {experiment.trials}")
    experiment.cpu_time = int(1000*(time.time() - start_time))



