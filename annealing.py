import random
import numpy as np
from simanneal import Annealer
from forest_annealing import forest
import math
import time


class DelegationAnnealer(Annealer):

    def __init__(self, state, election, delegation_forest, new_gurus=False):
        """

        :param state: delegationForest object.
        :param election: Election object
        :param delegation_forest: DelegationForest object that is within the current Election
        :param new_gurus:
        """
        self.election = election
        # self.delegation_forest: forest = delegation_forest
        self.new_gurus = new_gurus
        super(DelegationAnnealer, self).__init__(state)

    def move(self):
        """
        Make a random delegation. If, and only if, new_gurus is true that delegation can cause a delegator to begin
        voting directly again.
        Only make acceptable delegations; no delegation cycles (other than delegating directly to yourself).
        :return:
        """
        # TODO: Not strictly guaranteed to find an acceptable delegation

        changing_delegator = random.randint(0, len(self.state.G)-1)
        neighbours = list(self.election.network.neighbors(changing_delegator))
        neighbours.append(changing_delegator)   # allow delegating to yourself

        new_delegatee = random.sample(neighbours, k=1)[0]
        delegation_attempts = 0

        while not self.state.add_delegation(changing_delegator, new_delegatee):
            changing_delegator = random.randint(0, len(self.state.G) - 1)
            neighbours = list(self.election.network.neighbors(changing_delegator))
            new_delegatee = random.sample(neighbours, k=1)[0]
            delegation_attempts += 1

            if delegation_attempts > 50:
                break

        # self.state = self.delegation_forest.get_delegation_list()
        # no return value necessary?

    def energy(self):
        """
        Calculate the current group accuracy (which, in this context, is energy). We want to minimize energy so
        return 1-accuracy.
        :return:
        """

        # get weight of every voter and filter out those with zero weight
        weights_dict = self.state.get_guru_weights()
        weights = [weights_dict[w_idx] for w_idx in weights_dict.keys() if weights_dict[w_idx] > 0]
        competencies = [self.election.competencies[w_idx] for w_idx in weights_dict.keys() if weights_dict[w_idx] > 0]

        # calculate accuracy; don't mess up num samples outside of annealing
        old_n_samples = self.election.num_samples
        self.election.num_samples = 100
        acc = self.election.prob_correct_approximate(competencies, weights=weights)
        self.election.num_samples = old_n_samples

        return 1 - acc

    def run_greedy(self, steps):
        """
        Use this to run "annealing" that only accepts greedy improvements.
        NOTE: Mostly copied from auto() method in superclass.
        """
        self.start = time.time()

        E = self.energy()
        prevState = self.copy_state(self.state)
        prevEnergy = E
        accepts, improves = 0, 0

        self.best_state = self.copy_state(self.state)
        self.best_energy = E

        if self.updates > 0:
            updateWavelength = self.steps / self.updates
            self.update(0, math.inf, E, None, None)

        for step in range(steps):
            self.move()
            E = self.energy()
            dE = E - prevEnergy

            if dE < 0.0:
                # Accept new state IFF new energy is lower; ie. new state is strictly better
                accepts += 1
                improves += 1
                prevState = self.copy_state(self.state)
                prevEnergy = E
                if E < self.best_energy:
                    self.best_state = self.copy_state(self.state)
                    self.best_energy = E
            else:
                # Revert to previous state if new energy is not lower
                self.state = self.copy_state(prevState)
                E = prevEnergy

            if self.updates > 1:
                if (step // updateWavelength) > ((step - 1) // updateWavelength):
                    self.update(step, math.inf, E, float(accepts) / (1+step), float(improves) / (1+step))

        return E, float(accepts) / steps, float(improves) / steps
