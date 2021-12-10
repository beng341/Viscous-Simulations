from delegationForest import forest
import delegationForest
import numpy as np
from scipy.optimize import basinhopping
import random
from scipy.spatial.distance import cityblock

class ForestAnnealing:

    def __init__(self, f, election, iters, metric="group accuracy", guru_changes=True, verbose=False):
        self.forest = f
        self.election = election
        self.num_iterations = iters
        self.score_metric = metric
        self.allow_guru_changes = guru_changes
        self.verbose = verbose

        self.previous_delegation = None
        self.result_accuracy = None

    class StepFunc:
        """
        For stepsize to be adjusted automatically, we must create a callable object with the stepsize attribute.
        This is called whenever the basinhopping algorithm takes a new step, should randomly change a number of
        delegations proportional to step_size
        """
        def __init__(self, annealer, stepsize=5):
            self.annealer = annealer
            self.stepsize = stepsize

        def __call__(self, x):
            """
            Randomly change stepsize delegations. For simplicity while first implementing, don't change the number of gurus.
            :param x:
            :return:
            """

            if self.annealer.verbose:
                print(f"starting step of size {round(self.stepsize)} with state {self.annealer.forest.get_delegation_list()}")


            # for each "step" unit:
            # select random voter
            # find random neighbour of that voter
            # delegate to them
            real_stepsize = round(self.stepsize)
            real_stepsize = 1
            for _ in range(real_stepsize):

                delegations = self.annealer.forest.get_delegation_list()

                d = random.choice(delegations)

                # save where d is currently delegating in case we need to undo a new delegation
                last_good_delegation = (d, delegations[d])

                # continue trying for a delegation until a possible one is found
                success = False
                delegation_attempts = 0
                max_delegation_attempts = 1
                while not success and delegation_attempts < max_delegation_attempts:
                    success, new_delegate = self.annealer.forest.make_random_delegation(d,
                                                                                        voter_network=self.annealer.election.network,
                                                                                        allow_guru_changes=self.annealer.allow_guru_changes)
                    delegation_attempts += 1

                    if success:
                        # save previous state so this delegation can be rolled back if not accepted
                        self.annealer.previous_delegation = last_good_delegation

                    if self.annealer.verbose:
                        print(f"{d} just delegated to {new_delegate} - {success}")

            if self.annealer.verbose:
                print(f"Ending step with state {self.annealer.forest.get_delegation_list()}")

            return self.annealer.forest.get_delegation_list()

    def score_delegations(self):
        """
        The function that will be minimized. Return some score inversely corresponding to how good the current
        delegations are.
        :param x:
        :return:
        """
        score_func = None
        if not isinstance(self.score_metric, str):
            raise NotImplementedError("You must pass a supported string as the score metric for simulated annealing.")

        def group_accuracy(x):
            """
            Optimize directly for overall group accuracy.
            :param x: Current state. Should be a list of where each voter delegates
            :return:
            """
            return 1-self.forest.accuracy_of_forest(self.election.competencies)

        def optimal_weights(x):
            """
            Optimize for the weight of gurus being close to the supposed "optimal" weights. Simply return 1 minus the
            manhattan distance (subject to change) between the current guru weights and the optimal weights if the gurus
            were to remain constant.
            Normalize both weight lists to sum to 1 before comparison.
            :param x:
            :return:
            """
            guru_accs = self.forest.get_guru_accuracies(self.election.competencies)
            guru_weights = self.forest.get_guru_weights()
            gurus = [k for k, v in guru_weights.items()]

            current_weights = [guru_weights[i] for i in gurus]
            current_weights_normalized = [cw/sum(current_weights) for cw in current_weights]

            opt_weights = [np.log(guru_accs[i]/(1-guru_accs[i])) for i in gurus]
            opt_weights_normalized = [ow/sum(opt_weights) for ow in opt_weights]

            return cityblock(current_weights_normalized, opt_weights_normalized)

        if self.score_metric == "group accuracy":
            score_func = group_accuracy
        elif self.score_metric == "optimal weights":
            score_func = optimal_weights

        return score_func

    def callback_func(self):

        # for testing purposes only right now, called for any new minima found
        def print_callback(x, f, accepted):
            # print(f"# gurus: {len(self.forest.get_gurus())}")
            if self.verbose:
                print(f"{x} with accuracy {1-f} accepted {accepted}")

            # if not accepted we need to roll back the most recent change since that does not seem to be happening
            if not accepted:
                # need to store previous state before doing any delegation
                delegation = self.previous_delegation
                self.forest.add_delegation(delegation[0], delegation[1])

            # print(f"current dels: {self.forest.get_delegation_list()} with accuracy {self.forest.accuracy_of_forest(self.election.competencies)}")

        return print_callback

    def run_annealing(self):

        take_step = self.StepFunc(self)
        x0 = self.forest.get_delegation_list()
        ret = basinhopping(self.score_delegations(), x0=x0, niter=self.num_iterations, take_step=take_step, callback=self.callback_func())
        self.result_accuracy = 1 - ret.fun
        print(f"Global min: x = {ret.x} at f(x) = {1-ret.fun} found in {ret.nit} iterations")



if __name__ == "__main__":
    num_voters = 6
    f = forest(n=num_voters)
    import networkx as nx
    from Election import Election
    k = nx.complete_graph(num_voters)
    # competencies = [random.uniform(0.2, 0.7) for _ in range(num_voters)]
    competencies = [0.1, 0.1, 0.1, 0.9, 0.9, 0.9]   # 0.20439 without delegations, 0.972 with best delegations
    # competencies = [0.9, 0.9, 0.9]
    # competencies = [0.9, 0.9]

    no_delegations = [i for i in range(num_voters)]

    test_forest = delegationForest.delegation_forest_from_delegations(no_delegations)
    print(f"initial accuracy {test_forest.accuracy_of_forest(competencies)}")

    # exit()

    el = Election(num_voters, num_samples=1000)
    trial_results = []

    el.set_network(nx.complete_graph(num_voters))
    el.set_competencies(competencies)
    # el.set_delegations(self.guru_chance, self.delegation_mech, self.delegation_args)

    fa = ForestAnnealing(f, el, iters=10000, verbose=False)

    take_step = fa.StepFunc(fa)
    x0 = f.get_delegation_list()
    ret = basinhopping(fa.score_delegations(), x0=x0, niter=10000, take_step=take_step, callback=fa.callback_func())

    # from math import cos
    #
    # func = lambda x: x**2
    #
    # ret = basinhopping(func, x0=[1.], niter=1000, callback=fa.callback_func())
    print(f"Global min: x = {ret.x} at f(x) = {1-ret.fun} found in {ret.nit} iterations")
    # print(f"Final delegations: {fa.forest.get_delegation_list()}")
    # print(f"Final accuracy: {fa.forest.accuracy_of_forest(el.competencies)}")



