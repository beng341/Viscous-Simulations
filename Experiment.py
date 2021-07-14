import numpy as np
from Election import Election


class Experiment(object):

    def __init__(self):

        self.network_type = None
        self.network_args = None

        self.competencies_dist = None
        self.competencies_args = None

        self.delegation_mech = None
        self.delegation_args = None

        self.trials = 0
        self.n = 0

        # the results the experiment will return
        self.calculate_liquid_prob = False
        self.calculate_direct_prob = False
        self.calculate_sortition_prob = False

    def init_from_config_file(self, file):
        pass

    def run(self):
        """
        Run the experiment defined by the current variable values.
        Yield the list of results as it is created to allow for saving results incrementally.
        :return:
        """

        el = Election(self.n)

        for _ in range(self.trials):
            trial_results = []

            el.set_network(self.network_type, self.network_args)
            el.set_competencies(self.competencies_dist, self.competencies_args)
            el.set_delegations(self.delegation_mech, self.delegation_args)

            if self.calculate_direct_prob:
                trial_results.append(el.prob_direct())
            if self.calculate_liquid_prob:
                trial_results.append(el.prob_liquid())
            if self.calculate_sortition_prob:
                trial_results.append(el.prob_sortition())

            yield trial_results

