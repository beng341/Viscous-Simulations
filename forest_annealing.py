from delegationForest import forest
import numpy as np
from scipy.optimize import basinhopping
import random
from scipy.spatial.distance import cityblock

class ForestAnnealing:

    def __init__(self, f, election, metric="group accuracy", guru_changes=False):
        self.forest = f
        self.election = election
        self.score_metric = metric
        self.allow_guru_changes = guru_changes

    class StepFunc:
        """
        For stepsize to be adjusted automatically, we must create a callable object with the stepsize attribute.
        This is called whenever the basinhopping algorithm takes a new step, should randomly change a number of
        delegations proportional to step_size
        """
        def __init__(self, annealer, stepsize=20):
            self.annealer = annealer
            self.stepsize = stepsize

        def __call__(self, x):
            """
            Randomly change stepsize delegations. For simplicity while first implementing, don't change the number of gurus.
            :param x:
            :return:
            """

            # for each "step" unit:
            # select random delegator (assume that is possible)
            # find random neighbour of that delegator
            # delegate to them
            start_gurus = self.annealer.forest.get_gurus()
            real_stepsize = int(self.stepsize)
            for _ in range(real_stepsize):
                # TODO: should get all voters if allowing changes in gurus
                delegators = self.annealer.forest.get_delegators()
                if len(delegators) == 0:
                    # TODO: should do something more sophisticated if there are no delegators
                    continue

                d = random.choice(delegators)
                new_delegate = self.annealer.forest.make_random_delegation(d,
                                                            voter_network=self.annealer.election.network,
                                                            allow_guru_changes=self.annealer.allow_guru_changes)

            end_gurus = self.annealer.forest.get_gurus()
            if start_gurus != end_gurus:
                print("not optimized away")

            if len(self.annealer.forest.get_delegators()) == 0:
                print("everyone delegates")

            return self.annealer.forest.get_gurus()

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
            :param x:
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
            print(f"# gurus: {len(self.forest.get_gurus())}")
            # print(f"{x} at minimum {f} accepted {accepted}")

        return print_callback

    def run_annealing(self, niter=100):

        take_step = self.StepFunc(self)
        x0 = self.forest.get_gurus()
        ret = basinhopping(self.score_delegations(), x0=x0, niter=niter, take_step=take_step,
                           disp=True, callback=self.callback_func())
        print(f"Global min: x = {ret.x} found in {ret.nit} iterations")


if __name__ == "__main__":
    f = forest(n=10)
    import networkx as nx
    k = nx.complete_graph(10)
    fa = ForestAnnealing(f, k)

    take_step = fa.StepFunc(fa)
    ret = basinhopping(fa.score_delegations(), x0=10000, niter=1000, take_step=take_step, callback=fa.callback_func())
    print(f"Global min: x = {ret.x} found in {ret.nit} iterations")



