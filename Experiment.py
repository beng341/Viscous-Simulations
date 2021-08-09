import numpy as np
import configparser as cp
from Election import Election
import utils.file_utils as fu
import networkx as nx


class Experiment(object):

    def __init__(self):

        self.network_type = None
        self.network_args = None

        self.competencies_dist = None
        self.competencies_args = None

        self.delegation_mech = None
        self.delegation_args = None

        self.trials = 0
        self.num_voters = 0

        # the results the experiment will return
        self.calculate_liquid_prob = False
        self.calculate_direct_prob = False
        self.calculate_sortition_prob = False

        self.num_samples = 1000

    def init_from_config_file(self, file):
        # config_path = "/Users/ben/PycharmProjects/Liquid-Simulations/election_config.ini"
        config_data = fu.read_config_file(file)

        self.network_type = config_data["network_type"]
        self.network_args = config_data["network_args"]

        self.competencies_dist = config_data["competencies_dist"]
        self.competencies_args = config_data["competencies_args"]

        self.delegation_mech = config_data["delegation_mech"]
        self.delegation_args = config_data["delegation_args"]

        self.trials = config_data["trials"]
        self.num_voters = config_data["num_voters"] # will be overwritten if custom network is provided

        self.calculate_liquid_prob = config_data["calculate_liquid_prob"]
        self.calculate_direct_prob = config_data["calculate_direct_prob"]
        self.calculate_sortition_prob = config_data["calculate_sortition_prob"]

        self.num_samples = config_data["num_samples"]

        if self.network_type == "custom":
            path = config_data["network_path"]
            edges = fu.read_network_file(path)
            dg = nx.DiGraph()
            dg.add_edges_from(edges)
            self.network_type = dg

            self.num_voters = len(dg.nodes)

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
            el.set_delegations(self.delegation_mech, self.delegation_args)

            if verbose:
                print(f"num voters: {el.n}")
                print(f"# gurus: {len(el.delegations.get_gurus())}")
                print(f"sorted guru weights: {sorted(el.delegations.get_guru_weights().values(), reverse=True)}")
                print(f"guru accuracies: {el.delegations.get_guru_accuracies(el.competencies).values()}")
                print(f"all accuracies: {el.competencies}")

            if self.calculate_direct_prob:
                trial_results.append(el.prob_direct())
            if self.calculate_liquid_prob:
                trial_results.append(el.prob_liquid())
            if self.calculate_sortition_prob:
                trial_results.append(el.prob_sortition())

            el.reset_election()

            yield trial_results


if __name__ == "__main__":
    config_path = "/Users/ben/PycharmProjects/Liquid-Simulations/election_config.ini"

    ex = Experiment()
    ex.init_from_config_file(file=config_path)

    for results in ex.run():
        print(f"Trial results: {results}")
        print()
