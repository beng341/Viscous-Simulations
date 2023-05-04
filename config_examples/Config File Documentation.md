
### Overview

The config file has several sections, including:
- experiment
- output
- election
- liquid
- direct
- sortition
- annealing

In each of these sections there are a number of parameters in the form ``parameter = value``. Each simulation is controlled by the values for each parameter. This document will list all possible parameters (as of time of writing) and the values that go in each parameter.

#### Running an Experiment

There are two ways to use a config file.
First, you can run Experiment.py from terminal and include the config file location as an argument.
e.g.

python Experiment.py "experiments/viscosity/viscous_experiment-er-exponential.txt"

Second, you can modify around line 330 of Experiment.py to point at the config file. If doing that, do not include any arguments when running the code.

#### Experiment
Intended to hold parameters relating to the running of experiments that are more general than a single experiment or not directly related to a single election type.
**trials**: The number of trials to perform with each set of other parameters. Anything randomly generated will be regenerated for each trial. Results are averaged over all trials.

**num_voters**: The number of voters being used in each experiment. If a custom network is used, this value will be overridden and ignored.

**calculate_direct_prob**: Whether to calculate the probability of a correct outcome with direct democracy. Accepted values are True or False.

**calculate_liquid_prob**: See above.

**calculate_sortition_prob**: See above.

#### Output
Has properties that control which values get included in the output. All properties here are either *True* or *False*, indicating whether that property should be output.

There will be weird results if, e.g. "liquid_acc" is True and "calculate_liquid_prob" is False.

**direct_acc**

**liquid_acc**

**sortition_acc**

**num_gurus** - not yet implemented, placeholder to suggest the sort of things that could be useful to add in this component


#### Election
Meant for properties specifically related to the election. e.g. Voter placement on the network, voter competency, etc.
**network_type**: Can be one of three things:
1. "custom" - a custom network will be used, network_path should point to where the file is stored 
2. "folder" - the experiment will report results averaged over all custom networks within a folder. network_path should point to a folder containing **only** network files.
3. A string corresponding to one of the implemented graph generators in networkx. Currently "ER" and "complete" are implemented but more are very easy to add by following the template of the implemented ones (see: network_utils.py). network_args contains all parameters for the graph generator, *except* for the number of nodes which is given by the Experiment section.

**network_args**: Used by above property. Should be formatted as a tuple -- if only a single value add a comma after.
	Valid (without quotes): "(0.4, 0.8)", "(4, )"
	Invalid: "0.4, 0.8", "(4)"
	
**network_path**: Used by two of the possible network_type arguments. If used, should point to file containing a network, formatted as a list of edges in the network, or a folder containing such files.

**competencies_dist**: Distribution that voter competencies will follow. Currently randomly distributed on the network but this could be easily changed. Implemented values are "uniform", "gaussian". More are easy to add (see election.py)

**competencies_args**: Arguments for competency distribution. Should be given as a tuple. See network_args for formatting details.


#### Liquid

#### Direct


#### Sortition

Controls various aspects of selecting a committee via sortition. Two arguments are used:

**sortition_amount**: A numeric value. If greater than or equal to 1, this is the number of voters selected. If less than one, this is the fraction of the population that is selected.

**sortition_method**: Four possible values:
1. "random" - Select voters entirely randomly
2. "most accurate" - Select the voters with the highest competencies.
3. "random weighted" - Select voters randomly but weight according to log(p/(1-p))
4. "most accurate weighted" - Select most competent voters, weighted as above.

NOTE: Weighted methods are giving me some issues. I'm not sure if they're working correctly or not but their results shouldn't be trusted.

#### Annealing
I suspect I implemented this wrong so don't necessarily trust what it says.


### Example Config File
Everything below is copied from my current config file and has all the properties that are implemented.

_--------------------------------_

[experiment]
trials = 2
num_voters = 20
calculate_direct_prob = True
calculate_liquid_prob = True
calculate_sortition_prob = False

[output]
direct_acc = True
liquid_acc = True
sortition_acc = True
num_gurus = True

[election]
network_type = "folder"
network_args = (0.4, )
network_path = "data/generated"
competencies_dist = "uniform"
competencies_args = (0.3, 0.6)

[liquid]
delegation_mech = "max"
delegation_args = ()
delegation_chance = [0.6, 0.8]

[direct]
num_samples = 1000

[sortition]
sortition_amount = 10
sortition_method = "random"

[annealing]
use_annealing = False
score_metric = "group accuracy"
allow_guru_changes = True