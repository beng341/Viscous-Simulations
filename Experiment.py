#!/usr/bin/env python3

import config
import utils.network_utils
from Election import Election
from forest_annealing import ForestAnnealing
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

        self.network_type = None
        self.network_args = None

        self.competencies_dist = None
        self.competencies_args = None
        self.competence_placement = None

        self.delegation_mech = None
        self.delegation_args = None
        self.guru_chance = None

        self.sortition_args = None
        self.sortition_amount = None
        self.sortition_method = None

        self.trials = 0
        self.num_voters = 0

        self.use_annealing = False
        self.calculate_avg_chain_length = False

        # the results the experiment will return
        self.calculate_liquid_prob = False
        self.calculate_direct_prob = False
        self.calculate_sortition_prob = False

        self.num_samples = 1000

        self.elections = []
        self.results = []

        self.cpu_time = None
        self.avg_chain = None

    def run(self, verbose=True):
        """
        Run the experiment defined by the current variable values.
        Yield the list of results as it is created to allow for saving results incrementally.
        :return:
        """

        for i in range(self.trials):
            el = Election(self.num_voters, viscosity=self.config_data["liquid"]["viscosity"], num_samples=self.num_samples)
            trial_results = []

            el.set_network(self.network_type, self.network_args)
            el.delegations.voter_network = el.network
            el.set_competencies(self.competencies_dist, self.competencies_args)
            el.place_competencies(self.competence_placement)
            if self.calculate_liquid_prob:
                el.set_delegations(self.guru_chance, self.delegation_mech, self.delegation_args)

            if verbose:
                print(f"num voters: {el.n}")
                print(f"# gurus: {len(el.delegations.get_gurus())}")
                print(f"sorted guru weights: {sorted(el.delegations.get_guru_weights().values(), reverse=True)}")
                print(f"guru accuracies: {el.delegations.get_guru_accuracies(el.competencies).values()}")
                print(f"all accuracies: {el.competencies}")

            # add a result_accuracy value for each method of calculating accuracy
            if self.calculate_direct_prob:
                # print("Beginning direct democracy")
                trial_results.append(el.prob_direct())
            else:
                trial_results.append(-1)
            if self.calculate_liquid_prob:
                # print("Beginning liquid democracy")
                trial_results.append(el.prob_liquid())
            else:
                trial_results.append(-1)

            # if self.use_annealing:
            #     print("Beginning annealing")
            #     fa = ForestAnnealing(f=EL.delegations,
            #                          election=EL,
            #                          iters=self.config_data["annealing"]["iterations"],
            #                          metric=self.config_data["annealing"]["score_metric"],
            #                          guru_changes=self.config_data["annealing"]["allow_guru_changes"])
            #     fa.run_annealing()
            #     trial_results.append(fa.result_accuracy)
            # else:
            #     trial_results.append(-1)

            if self.use_annealing:
                from annealing import DelegationAnnealer
                anneal = DelegationAnnealer(state=el.delegations,
                                            election=el,
                                            delegation_forest=el.delegations,
                                            new_gurus=True)
                # anneal.copy_strategy = "slice"  # theoretically gives a speed boost; not sure if it matters
                anneal.updates = 5  # TODO: Change this to zero for no printed updates
                anneal.steps = self.config_data["annealing"]["iterations"]
                anneal_strategy = self.config_data["annealing"]["strategy"]

                if anneal_strategy == "cooling":
                    # Temperatures chosen to start with roughly 98% acceptance and end with roughly 0% acceptance
                    anneal.Tmax = 2
                    anneal.Tmin = 0.001
                    anneal.anneal()
                elif anneal_strategy == "greedy":
                    anneal.run_greedy(steps=anneal.steps)

                trial_results.append(1-anneal.best_energy)
            else:
                trial_results.append(-1)


            if self.calculate_sortition_prob:
                print("Beginning sortition")
                trial_results.append(el.prob_sortition(sortition_args=self.sortition_args,
                                                       sortition_amount=self.sortition_amount,
                                                       sortition_method=self.sortition_method))
            else:
                trial_results.append(-1)

            if self.calculate_avg_chain_length:
                # Getting the average degree of the chains
                avg_chain = 0
                for i in range(self.num_voters):
                    avg_chain += len(el.delegations.get_path_from_voter_to_guru(i, el.delegations.get_guru_of_voter(i)))
                avg_chain = avg_chain / self.num_voters
                self.avg_chain = avg_chain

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


    # can we assume that config_data output section is the same in each experiment?
    # then we can just use the config data from any single experiment
    # nvm, if it's the same in all we can also pass it in from the calling function

    results = dict()

    if "direct_acc" in config_data["output"] and config_data["output"]["direct_acc"]:
        ex_results = [ex.mean_results() for ex in experiment]
        accs = [r[0] for r in ex_results]
        results["direct_acc"] = np.mean(accs)

        ex_results = [ex.std_results() for ex in experiment]
        stds = [r[0] for r in ex_results]
        results["direct_acc_std"] = np.mean(stds)

    if "liquid_acc" in config_data["output"] and config_data["output"]["liquid_acc"]:
        ex_results = [ex.mean_results() for ex in experiment]
        accs = [r[1] for r in ex_results]
        results["liquid_acc"] = np.mean(accs)

        ex_results = [ex.std_results() for ex in experiment]
        stds = [r[1] for r in ex_results]
        results["liquid_acc_std"] = np.mean(stds)

    if "annealing_acc" in config_data["output"] and config_data["output"]["annealing_acc"]:
        ex_results = [ex.mean_results() for ex in experiment]
        accs = [r[2] for r in ex_results]
        results["annealing_acc"] = np.mean(accs)

        ex_results = [ex.std_results() for ex in experiment]
        stds = [r[2] for r in ex_results]
        results["annealing_acc_std"] = np.mean(stds)

    if "sortition_acc" in config_data["output"] and config_data["output"]["sortition_acc"]:
        ex_results = [ex.mean_results() for ex in experiment]
        accs = [r[3] for r in ex_results]
        results["sortition_acc"] = np.mean(accs)

        ex_results = [ex.std_results() for ex in experiment]
        stds = [r[3] for r in ex_results]
        results["sortition_acc_std"] = np.mean(stds)

    if "num_gurus" in config_data["output"] and config_data["output"]["num_gurus"]:
        all_guru_counts = [[len(el.delegations.get_gurus()) for el in ex.elections] for ex in experiment]
        results["num_gurus"] = np.mean(all_guru_counts)

    if "competency_variance" in config_data["output"] and config_data["output"]["competency_variance"]:
        all_competency_variances = [[np.var(el.competencies) for el in ex.elections] for ex in experiment]
        # all_guru_counts = [[len(EL.delegations.get_gurus()) for EL in ex.elections] for ex in experiment]
        results["competency_variance"] = np.mean(all_competency_variances)

    if "cpu_time_ms" in config_data["output"] and config_data["output"]["cpu_time_ms"]:
        times = [ex.cpu_time for ex in experiment]
        results["cpu_time_ms"] = int(np.mean(times))
    if "chain_length" in config_data["output"] and config_data["output"]["chain_length"]:
        results["avg_chain"] = np.mean([ex.avg_chain for ex in experiment])
    if "max_guru_weight" in config_data["output"] and config_data["output"]["max_guru_weight"]:
        weights = [[list(el.delegations.get_guru_weights().values()) for el in ex.elections] for ex in experiment][0]
        max_weights = [max(ws) for ws in weights]
        results["max_guru_weight"] = round(np.mean(max_weights), 4)
        results["max_guru_weight_std"] = round(np.std(max_weights), 4)
    if "delegation_cost" in config_data["output"] and config_data["output"]["delegation_cost"]:
        all_delegation_costs = []
        for ex in experiment:
            all_delegation_costs += [el.total_delegation_cost for el in ex.elections]
        results["delegation_cost"] = np.mean(all_delegation_costs)
        results["delegation_cost_std"] = round(np.std(all_delegation_costs), 4)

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

    ex.network_type = param_dict["election"]["network_type"]
    ex.network_args = param_dict["election"]["network_args"]

    ex.competencies_dist = param_dict["election"]["competencies_dist"]
    ex.competencies_args = param_dict["election"]["competencies_args"]
    ex.competence_placement = param_dict["election"]["competence_placement"]

    ex.delegation_mech = param_dict["liquid"]["delegation_mech"]
    ex.delegation_args = param_dict["liquid"]["delegation_args"]
    # ex.guru_chance = param_dict["liquid"]["guru_chance"] #TODO: Override with [election] option for here and sortition
    if param_dict["election"]["direct_participation_chance"] is not None:
        ex.guru_chance = param_dict["election"]["direct_participation_chance"]
    else:
        ex.guru_chance = param_dict["liquid"]["guru_chance"]

    ex.sortition_args = param_dict["sortition"]["sortition_args"]
    ex.sortition_method = param_dict["sortition"]["sortition_method"]
    # ex.sortition_amount = param_dict["sortition"]["sortition_amount"]
    if param_dict["election"]["direct_participation_chance"] is not None:
        ex.sortition_amount = param_dict["election"]["direct_participation_chance"]
    else:
        ex.sortition_amount = param_dict["sortition"]["sortition_amount"]

    ex.trials = param_dict["experiment"]["trials"]
    ex.num_voters = param_dict["experiment"]["num_voters"]  # will be overwritten if custom network is provided

    ex.calculate_liquid_prob = param_dict["experiment"]["calculate_liquid_prob"]
    ex.calculate_direct_prob = param_dict["experiment"]["calculate_direct_prob"]
    ex.calculate_sortition_prob = param_dict["experiment"]["calculate_sortition_prob"]

    ex.num_samples = param_dict["direct"]["num_samples"]

    ex.use_annealing = param_dict["annealing"]["use_annealing"]
    ex.calculate_avg_chain_length = param_dict["output"]["chain_length"]

    if ex.network_type == "folder":
        # get file paths from file_utils
        # for each file path:
            # deepcopy param_dict
            # change network type to custom and add network path attribute
            # call this recursively

        folder_path = param_dict["election"]["network_path"]
        if not os.path.isabs(folder_path):
            folder_path = os.path.abspath(folder_path)
        paths = fu.file_paths_in_folder(folder_path=folder_path, extension=".edges")

        batch_experiments = []
        for path in paths:
            new_param_dict = copy.deepcopy(param_dict)
            new_param_dict["election"]["network_type"] = "custom"
            new_param_dict["election"]["network_path"] = os.path.join(folder_path, path)

            batch_experiments.append(single_experiment_from_config(new_param_dict))
        return batch_experiments
    elif ex.network_type == "custom":
        path = param_dict["election"]["network_path"]
        edges = utils.network_utils.read_network_file(path)
        dg = nx.DiGraph()
        dg.add_edges_from(edges)
        ex.network_type = dg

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
    experiment.cpu_time = int(1000*(time.time() - start_time))


if __name__ == "__main__":

    monitor_memory = False
    if monitor_memory:
        import utils.MemoryMonitorThread as mm
        sleep_interval = 10     # seconds to wait between printing out memory usage
        monitor = mm.MemoryMonitorThread(sleep_interval=sleep_interval)
        monitor.start()

    # config_path = os.getcwd() + "/config_examples/er_config.txt"
    config_path = os.getcwd() + "/config_examples/competence_placement.txt"
    # config_path = os.getcwd() + "/experiments/viscosity/viscous_experiment-er-uniform.txt"
    # config_path = os.getcwd() + "/experiments/chain_length/chain_length_gaussian.ini"

    s = sys.argv
    if len(sys.argv) > 1:
        config_path = f"{os.getcwd()}/{sys.argv[1]}"

    print(f"Starting run using config in: {config_path}")

    param_dict, configparser = config.parse_config_file(config_path)



    # somewhere around here a check could be added to see if the network type is folder_all
    # then break it down into many experiments with "custom" network_type and save them as a normal experiment
    # (maybe add something to ensure different filenames)
    # terrible design (imo) but simple and okay for our specific purposes
    all_folder_params = []
    all_configparsers = []
    if param_dict["election"]["network_type"] == "folder_all":

        folder_path = param_dict["election"]["network_path"]
        if not os.path.isabs(folder_path):
            folder_path = os.path.abspath(folder_path)
        paths = fu.file_paths_in_folder(folder_path=folder_path, extension=".edges")

        batch_experiments = []
        for path in paths:
            # make new param dict
            new_folder_experiment_param_dict = copy.deepcopy(param_dict)
            new_folder_experiment_param_dict["election"]["network_type"] = "custom"
            new_folder_experiment_param_dict["election"]["network_path"] = os.path.join(folder_path, path)

            # make new configparser
            new_configparser = fu.deep_copy(configparser)
            new_configparser.set("election", "network_type", "custom")
            new_configparser.set("election", "network_path", f"'{os.path.join(folder_path, path)}'")

            all_folder_params.append(new_folder_experiment_param_dict)
            all_configparsers.append(new_configparser)
    else:
        all_folder_params.append(param_dict)
        all_configparsers.append(configparser)

    # run and save separate results file for each network pointed at
    for idx, param_dict in enumerate(all_folder_params):

        all_experiment_params = config.all_experiment_params_from_config_data(param_dict)
        all_experiments = experiments_from_config_params(all_experiment_params)
        # all_experiments = [init_from_config_file(param_dict) for param_dict in all_experiment_params]

        exp_name = None
        complete_experiments = []
        for inner_idx, ex in enumerate(all_experiments):
            print(f"Starting experiment {inner_idx+1} of {len(all_experiments)}")

            if isinstance(ex, list):
                run_batch_experiments(ex)
            elif isinstance(ex, Experiment):
                run_single_experiment(ex)
            complete_experiments.append(ex)

            df = fu.dataframe_from_experiments(complete_experiments, param_dict, exp_name)
            fu.save_experiments(all_configparsers[idx], df, save_df_csv=True, save_config_parser=True)
            exp_name = df.name

            if param_dict["output"]["individual_details"]:
                fu.save_detailed_results(ex, param_dict, exp_name)

    fu.save_configparser(configparser, df)

    if monitor_memory:
        monitor.stopped = True
        monitor.join()
