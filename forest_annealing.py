from delegationForest import forest
import numpy as np
from scipy.optimize import basinhopping

class ForestAnnealing:

    def __init__(self, f):
        self.forest = f

    class StepFunc:
        """
        For stepsize to be adjusted automatically, we must create a callable object with the stepsize attribute.
        """
        def __init__(self, stepsize=10):
            self.stepsize = stepsize

        def __call__(self, x):
            if self.stepsize != 10:
                print(self.stepsize)
            s = self.stepsize
            x += np.random.uniform(-s, s)
            return x

    def score_delegations(self):
        """
        The function that will be minimized. Return some score inversely corresponding to how good the current
        delegations are.
        :param x:
        :return:
        """
        def callable_score_func(x):
            return x**2
        return callable_score_func

    def callback_func(self):

        def print_callback(x, f, accepted):
            print(f"{x} at minimum {f} accepted {accepted}")

        return print_callback


if __name__ == "__main__":
    f = forest(n=10)
    fa = ForestAnnealing(f)

    take_step = fa.StepFunc()
    ret = basinhopping(fa.score_delegations(), x0=10000, niter=1000, take_step=take_step, callback=fa.callback_func())
    print(f"Global min: x = {ret.x} found in {ret.nit} iterations")



