import config
from Election import Election
from forest_annealing import ForestAnnealing
import utils.file_utils as fu
import networkx as nx
import numpy as np
import os


class Experiment(object):

    def __init__(self):

        self.config_data = None

        self.network_type = None
        self.network_args = None

        self.competencies_dist = None
        self.competencies_args = None

        self.delegation_mech = None
        self.delegation_args = None
        self.delegation_chance = None

        self.trials = 0
        self.num_voters = 0

        self.use_annealing = False

        # the results the experiment will return
        self.calculate_liquid_prob = False
        self.calculate_direct_prob = False
        self.calculate_sortition_prob = False

        self.num_samples = 1000

        self.results = []

    def run(self, verbose=True):
        """
        Run the experiment defined by the current variable values.
        Yield the list of results as it is created to allow for saving results incrementally.
        :return:
        """

        el = Election(self.num_voters, num_samples=self.num_samples)

        for i in range(self.trials):
            print(f"Starting trial #{i}")
            trial_results = []

            el.set_network(self.network_type, self.network_args)
            el.set_competencies(self.competencies_dist, self.competencies_args)
            el.set_delegations(self.delegation_chance, self.delegation_mech, self.delegation_args)

            if verbose:
                print(f"num voters: {el.n}")
                print(f"# gurus: {len(el.delegations.get_gurus())}")
                print(f"sorted guru weights: {sorted(el.delegations.get_guru_weights().values(), reverse=True)}")
                print(f"guru accuracies: {el.delegations.get_guru_accuracies(el.competencies).values()}")
                print(f"all accuracies: {el.competencies}")

            # add a result value for each method of calculating accuracy
            if self.calculate_direct_prob:
                trial_results.append(el.prob_direct())
            else:
                trial_results.append(-1)
            if self.calculate_liquid_prob:
                trial_results.append(el.prob_liquid())
            else:
                trial_results.append(-1)

            if self.use_annealing:
                fa = ForestAnnealing(f=el.delegations,
                                     election=el,
                                     metric=self.config_data["annealing"]["score_metric"],
                                     guru_changes=self.config_data["annealing"]["allow_guru_changes"])
                fa.run_annealing()
                trial_results.append(el.prob_liquid())
            else:
                trial_results.append(-1)

            if self.calculate_sortition_prob:
                trial_results.append(el.prob_sortition())
            else:
                trial_results.append(-1)

            self.results.append(trial_results)

            el.reset_election()

            yield trial_results

    def mean_results(self):
        """
        Assuming experiment is complete, return the average accuracy of each different method.
        :return:
        """
        assert len(self.results) == self.trials

        arr = np.array(self.results)
        return arr.mean(axis=0).tolist()


def init_from_config_file(config_data):

    ex = Experiment()
    ex.config_data = config_data

    ex.network_type = config_data["election"]["network_type"]
    ex.network_args = config_data["election"]["network_args"]

    ex.competencies_dist = config_data["election"]["competencies_dist"]
    ex.competencies_args = config_data["election"]["competencies_args"]

    ex.delegation_mech = config_data["liquid"]["delegation_mech"]
    ex.delegation_args = config_data["liquid"]["delegation_args"]
    ex.delegation_chance = config_data["liquid"]["delegation_chance"]

    ex.trials = config_data["experiment"]["trials"]
    ex.num_voters = config_data["experiment"]["num_voters"] # will be overwritten if custom network is provided

    ex.calculate_liquid_prob = config_data["experiment"]["calculate_liquid_prob"]
    ex.calculate_direct_prob = config_data["experiment"]["calculate_direct_prob"]
    ex.calculate_sortition_prob = config_data["experiment"]["calculate_sortition_prob"]

    ex.num_samples = config_data["direct"]["num_samples"]

    ex.use_annealing = config_data["annealing"]["use_annealing"]

    if ex.network_type == "custom":
        path = config_data["election"]["network_path"]
        edges = fu.read_network_file(path)
        dg = nx.DiGraph()
        dg.add_edges_from(edges)
        ex.network_type = dg

        ex.num_voters = len(dg.nodes)

    return ex


if __name__ == "__main__":
    config_path = os.getcwd() + "/election_config.ini"

    config_data, configparser = config.parse_config_file(config_path)

    all_experiment_params = config.all_experiment_params_from_config_data(config_data)
    all_experiments = [init_from_config_file(param_dict) for param_dict in all_experiment_params]

    for ex in all_experiments:

        iteration = 0
        for results in ex.run(verbose=False):
            print(f"Trial {iteration} results: {results}")
            print()
            iteration += 1

    df = fu.dataframe_from_experiments(all_experiments, config_data)
    fu.save_experiments(configparser, df)
