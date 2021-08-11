# Liquid-Simulations
A repository dedicated for Liquid Democracy simulations 

## Structure of the code :

A class for the delegation forest F :
- Digraph (NetwrokX package)
- weights 
- method to calculate p_l (dynamcally).
- method to calculate p_l (Monte Carlo).
- Competence initialization : Uniform, or mix of gaussians. 

Next we have the data generator class :

Generates a set of Fs,

PUMPED (F, k) :
@returns
- new p_l.
- The set of edges removed.
- A copy of the modified F.



### Examples of experiments that might be run

 1. On a complete graph with uniformly random voter competencies, what is the probability of a correct outcome with LD and with direct democracy?
    
    - averaged over t trials
    - for some fixed delegation mechanism
    - graphs and competencies get randomly regenerated each trial
 
 2. On a custom graph with normally distributed voter competencies, what is the probability of a correct outcome with LD, direct democracy, and sortition?
 
    - averaged over t trials
    - delegation and sortition mechanisms are fixed across all trials
    - voters exist on a particular graph that is created before the experiment and is used across all experiments
    
### Experiment configuration

Experiments are controlled by config files that get loaded by running Experiment.
By default, "experiment_config.ini" in the root directory is loaded.

A config file lets you run one or more experiments, varying over several different parameter values. Experiment results are then saved to a results directory.

Running Experiment.py will automatically run all combinations of parameter values for any values that are lists (with rare exception).
Example:


    num_voters = [100, 1000]
    delegation_mech = ["max", "random"]
 
This will result in 4 experiments run, one for each combination of these values.
Note that this is done automatically, config parameters that affect each other are not treated intelligently. Some implications of this:
- running experiments with two different competency distributions at the same time will use all combinations of `competencies_args` for each distribution
- If using a custom network, which overrides the set number of voters, multiple values for `num_voters` will lead to multiple, identical experiments being done 

See `config_examples` folder for several examples of possible config files. Some other exceptional cases are covered there (e.g. ER graphs)


