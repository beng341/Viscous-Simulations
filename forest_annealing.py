#!/usr/bin/env python3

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
        self.current_step = 0
        self.num_iterations = iters
        self.score_metric = metric
        self.allow_guru_changes = guru_changes
        self.verbose = verbose

        self.previous_delegation = None
        self.result_accuracy = None

        self.result_interval = 100

        # Used for saving results of annealing to file, showing learning over time
        self.results_over_time = dict()
        self.best_accuracy = 0
        self.distance_at_most_accurate = 0  # difference from optimal gurus in the most accurate state encountered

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

            # print(self.annealer.current_step)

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
            Optimize directly for overall group accuracy. (Invert since we are trying to minimize accuracy)
            :param x: Current state. Should be a list of where each voter delegates
            :return:
            """
            # acc = self.forest.accuracy_of_forest(self.election.competencies)
            # use prob_liquid method to calculate accuracy so that it uses the right method depending on whether or not
            # viscosity is being used.
            # However, that is very slow so use way fewer samples to guide the annealing process.
            # Kinda hacky right now, should make this a parameter of annealing I suppose
            old_n_samples = self.election.num_samples
            self.election.num_samples = 100
            acc = self.election.prob_liquid()
            self.election.num_samples = old_n_samples
            return 1-acc    #self.forest.accuracy_of_forest(self.election.competencies)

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

        def accuracy_recorder_callback(x, f, accepted):

            print(f"current iteration: {self.current_step}")
            # if not accepted we need to roll back the most recent change since that does not seem to be happening
            if not accepted:
                # need to store previous state before doing any delegation
                delegation = self.previous_delegation
                self.forest.add_delegation(delegation[0], delegation[1])

            if accepted and 1-f > self.best_accuracy:
                self.best_accuracy = 1-f
                diff = __calculate_guru_difference()
                self.distance_at_most_accurate = diff
                print(f"{self.current_step}, {1-f}, {diff}")
                # print(1-f)
            # elif accepted:
            #     print(f"accepted nonoptimal state {1-f}")

            if self.current_step % self.result_interval == 0 or self.current_step == self.num_iterations-1:
            # if True:
                # compute some results

                if "current_time" in self.results_over_time:
                    self.results_over_time["current_time"].append(self.current_step)
                if "current_accuracy" in self.results_over_time:
                    self.results_over_time["current_accuracy"].append(1-f)
                if "best_accuracy" in self.results_over_time:
                    self.results_over_time["best_accuracy"].append(self.best_accuracy)
                if "best_l2_difference" in self.results_over_time:
                    self.results_over_time["best_l2_difference"].append(self.distance_at_most_accurate)
                if "current_l2_difference" in self.results_over_time:
                    self.results_over_time["current_l2_difference"].append(__calculate_guru_difference())

                # self.results_over_time.append((self.current_step, self.best_accuracy, diff))

                if self.verbose:
                    print(self.current_step)
                    print(f"gurus: {self.forest.get_gurus()}")
                    print([(k, v[-1]) for k, v in self.results_over_time.items()])
            self.current_step += 1

        def __calculate_guru_difference():
            """
            Calculate and return the vector difference between current guru weights and normalized optimal weights
            based on 13 Theorems paper.
            :return:
            """
            # Calculate similarity between real guru weights and "optimal"
            all_accuracies = self.election.competencies
            num_voters = self.election.n

            real_weights = sorted(self.forest.get_guru_weights().values(), reverse=True)  # these sum to num_voters

            opt_weights = self.forest.get_guru_accuracies(all_accuracies).values()  # get current guru accuracies
            opt_weights = [np.log(w / (1.0001 - w)) for w in opt_weights]  # optimal weight for each accuracy
            opt_weights = sorted([num_voters * w / np.sum(opt_weights) for w in opt_weights], reverse=True)

            # get difference of two lists
            real_weights = np.array(real_weights)
            opt_weights = np.array(opt_weights)

            diff = np.sqrt(np.sum((real_weights - opt_weights) ** 2))

            # if diff < 0.1:
            #     gurus = self.forest.get_gurus()
            #     accs = self.forest.get_guru_accuracies(self.election.competencies)
            #     print("take break at this point")
            return diff

        return accuracy_recorder_callback
        # return print_callback

    def run_annealing(self):

        take_step = self.StepFunc(self)
        x0 = self.forest.get_delegation_list()
        ret = basinhopping(self.score_delegations(), x0=x0, niter=self.num_iterations, take_step=take_step, callback=self.callback_func())
        self.result_accuracy = 1 - ret.fun
        print(f"Global min: x = {ret.x} at f(x) = {1-ret.fun} found in {ret.nit} iterations")


def run_annealing_experiment():
    """
    Run annealing and output learning rate over time along with similarity to optimal guru weight.
    Save results for each individual trial and again for the average of all trials.
    :return:
    """
    # Aim to output results every ~10 steps
    # Format of csv file:
    '''
    <experiment details>
    time, 0, 10, 20, ...
    ex1 accuracy, 60, 65, 69, ...
    ex2 optimal similarity, 0.1, 0.11, 0.2, ...
    .
    .
    .
    avg accuracy 53, 58, ...
    avg optimal similarity, ...
    '''
    import networkx as nx
    from Election import Election

    out_file = "complete_small_annealing_experiment.csv"

    num_trials = 50
    num_voters = 100

    annealing_iterations = 10000
    results_interval = 10

    ##################
    # Set Competency Distribution
    ##################

    # competency_dist = "uniform"
    # competency_args = (0.1, 0.9)

    competency_dist = "gaussian"
    competency_args = (0, 1, 0.5, 0.2)

    ##################
    # Set Network
    ##################

    network_type = "complete"
    network_args = ()

    # network_type = "BA"
    # network_args = (10, )
    
    # this matches figure 1 data for 100 voters, change if changing number of voter
    # network_type = "ER"
    # network_args = (0.20202, )   



    all_annealing_results = []

    for _ in range(num_trials):

        # 1. Initialize election

        el = Election(num_voters, num_samples=1000)

        el.set_network(nx.complete_graph(num_voters))
        el.set_network(network_type=network_type, args=network_args)
        el.set_competencies(competency_dist, competency_args)
        # EL.set_delegations(self.guru_chance, self.delegation_mech, self.delegation_args)

        # 1.1 (optional) Run some delegation mode initially
        # TODO: Do random delegations here

        # 2. Run annealing with specific callback function
            # Save results to file after every update

        f = forest(n=num_voters, network=el.network)
        fa = ForestAnnealing(f, el, iters=annealing_iterations, verbose=False)
        fa.result_interval = results_interval

        keys = [
            "current_time",
            "current_accuracy",
            "best_accuracy",
            "best_l2_difference",
            "current_l2_difference"
        ]
        for k in keys:
            fa.results_over_time[k] = []

        take_step = fa.StepFunc(fa)
        x0 = f.get_delegation_list()    # initial state
        ret = basinhopping(fa.score_delegations(), x0=x0, niter=annealing_iterations, take_step=take_step, callback=fa.callback_func())

        print(f"Global min: x = {ret.x} at f(x) = {1-ret.fun} found in {ret.nit} iterations")

        # After all trials, output average accuracy as well
        all_annealing_results.append(fa.results_over_time)

        save_experiment_results_single(out_file, all_annealing_results, keys, include_averages=True)


def save_experiment_results_single(filename, ex_results, keys, include_averages=False):
    """
    Save results of one annealing experiment to file.
    :param ex_results:
    :return:
    """
    import pandas as pd

    all_rows = []

    for idx, single_results in enumerate(ex_results):
        # make rows starting with name that is dict key then values
        rows = [[f"{k}-{idx}"] + v for k, v in single_results.items()]
        all_rows += rows

    if include_averages:
        mean_data = dict()
        for key in keys:
            mean_data[key] = []
            for single_result in ex_results:
                mean_data[key].append(single_result[key])
            mean_data[key] = np.mean(mean_data[key], axis=0).tolist()
            all_rows.append([f"{key}-avg"] + mean_data[key])

        std_data = dict()
        for key in keys:
            std_data[key] = []
            for single_result in ex_results:
                std_data[key].append(single_result[key])
            std_data[key] = np.std(std_data[key], axis=0).tolist()
            all_rows.append([f"{key}-std"] + std_data[key])


    df = pd.DataFrame(data=all_rows, index=None)
    df.to_csv(filename, index=False, header=False)


if __name__ == "__main__":

    run_annealing_experiment()
    exit()

    # num_voters = 6
    # f = forest(n=num_voters)
    # import networkx as nx
    # from Election import Election
    # k = nx.complete_graph(num_voters)
    # # competencies = [random.uniform(0.2, 0.7) for _ in range(num_voters)]
    # competencies = [0.1, 0.1, 0.1, 0.9, 0.9, 0.9]   # 0.20439 without delegations, 0.972 with best delegations
    # # competencies = [0.9, 0.9, 0.9]
    # # competencies = [0.9, 0.9]
    #
    # no_delegations = [i for i in range(num_voters)]
    #
    # test_forest = delegationForest.delegation_forest_from_delegations(no_delegations)
    # print(f"initial accuracy {test_forest.accuracy_of_forest(competencies)}")
    #
    # # exit()
    #
    # EL = Election(num_voters, num_samples=1000)
    # trial_results = []
    #
    # EL.set_network(nx.complete_graph(num_voters))
    # EL.set_competencies(competencies)
    # # EL.set_delegations(self.guru_chance, self.delegation_mech, self.delegation_args)
    #
    # fa = ForestAnnealing(f, EL, iters=10000, verbose=False)
    #
    # take_step = fa.StepFunc(fa)
    # x0 = f.get_delegation_list()
    # ret = basinhopping(fa.score_delegations(), x0=x0, niter=10000, take_step=take_step, callback=fa.callback_func())
    #
    # # from math import cos
    # #
    # # func = lambda x: x**2
    # #
    # # ret = basinhopping(func, x0=[1.], niter=1000, callback=fa.callback_func())
    # print(f"Global min: x = {ret.x} at f(x) = {1-ret.fun} found in {ret.nit} iterations")
    # # print(f"Final delegations: {fa.forest.get_delegation_list()}")
    # # print(f"Final accuracy: {fa.forest.accuracy_of_forest(EL.competencies)}")



