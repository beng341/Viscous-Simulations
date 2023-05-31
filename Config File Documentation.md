Below is an example of a typical configuration file. It is read by Python's built-in module ConfigParser. Each set of parameters is grouped into sections, denoted by the square brackets. ([experiment], [output], etc.) This square bracketed text matters and should not be changed. Parameters must stay in the section they are supposed to be in.
There are three primary items to be aware of when modifying a config file. 
1. Any value can be turned into a list to create multiple experiments simultaneously. Do this by surrounding the desired parameter values with square brackets, like a Python list.
	- e.g. "num_voters = 500" will create one experiment. "num_voters = [5, 50, 500]" will create 3 experiments.
	- Note: Parameter values are multiplicative; "num_voters = [5, 50, 500]" in the same file as "guru_chance = [0.2, 0.4]" will cause the config file to create 6 experiments, one with each combination of parameter values.
	- Note: The combination of parameter values is done naively. There can be combinations that do not fit together, such as network_args for ER or BA networks. Each takes a different format of argument so no valid config file has the line "network_type = [ER, BA]"
2. Values inside a tuple (round brackets, like these) have a specific formatting. Single values inside a tuple, such as network_args for an ER network, must have the relevant value followed by a comma and a space (e.g. "(0.2, )"; NOT "(0.2)") otherwise the ConfigParser will eliminate the brackets and treat it as a singular value which is bad. Tuples with more than one value do not need the trailing comma. "(0.3, 0.7)" is valid.

See below the file for a table of descriptions and possible values for each element that may exist in a config file.

Config File Example:
----------------------------------------------------------

[experiment]
experiment_name = "viscous_experiment-ER-exponential"
trials = 50
num_voters = 500
calculate_direct_prob = True
calculate_liquid_prob = True
calculate_sortition_prob = False

[output]
output_path = "experiments/viscosity/results"
direct_acc = True
liquid_acc = True
annealing_acc = False
sortition_acc = False
num_gurus = True
cpu_time_ms = True

[election]
Note: ER takes n and p as args but n is defined with num_voters so only give p as an arg, n is added in the code. But it must still be given as a tuple, rather than a single value.
network_type = "ER"
network_args = (0.2, )
network_path = "data/email-Eu-core.txt"
competencies_dist = "exponential"
competencies_args = (0.5, )

[liquid]
delegation_mech = "random_better"
delegation_args = ()
guru_chance = 0.4
viscosity = [1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]

[direct]
num_samples = 10000

[sortition]
sortition_args = (0.5,)
sortition_amount = 0.25
sortition_method = "continuous"

[annealing]
use_annealing = True
annealing_iterations = 1000
annealing_strategy = "cooling"
score_metric = "group accuracy"
allow_guru_changes = False


----------------------------------------------------------

# Possible Config File Values:

I've skipped the annealing and sortition sections for now since we probably won't use them imminently.

### Experiment Section
Largely clear from the meaning but included anyway.
| Parameter | Meaning | Values |
| --- | --- | --- |
| experiment_name | A string that will be included as part of the file name of the output. | Any string values. |
| trials | Number of random trials to do with each set of parameters. | Historically I think our experiments have used 50 but use less for faster, noisier results. |
| num_voters | Number of voters in the experiments. Not sure why this section but it's here. | Any integer but probably between 20 and 500. |
| calculate_... | Whether to calculate the group accuracy of the corresponding election method. | True or False |


### Output Section
| Parameter | Meaning | Values |
| --- | --- | --- |
| output_path | Relative path of where a folder containing results for this config file should be stored. The location does not need to exist before the experiment is run. | Any string. Probably with a prefix like "experiments/something/results" |
| [method]\_acc | Whether or not to include the accuracy of the corresponding method in the output files. | True or False |
| num_gurus | Whether or not to include the average number of gurus in each experiment in the output files. | True or False |
| cpu_time | Whether or not to include the cpu runtime of the experiments in the output files. | True or False |

### Election Section
| Parameter | Meaning | Values |
| --- | --- | --- |
| network_type | Network type. Three pre-generated types possible. Use "custom" to load in a file from "network_path". Use "folder" to run experiments on every network file within the specified folder. | "ER", "BA", "complete" "custom", or "folder" |
| network_args | See below. Only relevant for "BA" and "ER" network types. |   |
| network_path | Path of the network file or folder of network files. Only used for "custom" and "folder" network types and ignored otherwise. |   |
| competencies_dist | Distribution that voter competencies should follow. | "exponential", "uniform", or "gaussian" |
| competencies_args | See below. |   |
| direct_participation_chance | The chance that a voter will participate directly in an election. Overrides corresponding values within liquid and sortition sections. |   |

**Network Args**
Arguments require a different format for each of BA and ER network types.
BA:
You must give the number of neighbours each node should connect to when created. Use tuple formatting for a single value (see beginning of document) so if each node should connect to 13 other nodes when it is created, write "network_args = (13, )".

ER:
Give the connection probability for each new node. If you want a new node to have a 5% chance of connecting to each other existing node write "network_args = (0.05, )"

**Competencies Args**
Each different distribution requires different values.
exponential:
Give the desired mean competence; "competencies_args = (0.5, )"

uniform:
Give the upper and lower bounds on competence; "competencies_args = (0.3, 0.7)"

gaussian:
Give the upper and lower bounds on competence, the mean, and the standard deviation. Due to resampling of out-of-bounds values the std will be slightly lower than what's given but ignore that. "competencies_args = (0, 1, 0.5, 0.2)" creates a distribution with values between 0 and 1 with mean of 0.5 and std of 0.2

### Liquid Output Section
| Parameter | Meaning | Values |
| --- | --- | --- |
| delegation_mech | Which delegation method to use. | "random", "random_better", "max" |
| delegation_args |  Not currently used. |   |
| guru_chance | Chance that a voter will be a guru when doing delegations. If direct_participation_chance is set that will override this value. | A float between 0 and 1. |
| viscosity | Value of alpha in viscous democracy. | A float between 0 and 1. |

### Direct Section
| Parameter | Meaning | Values |
| --- | --- | --- |
| num_samples | Number of Monte Carlo election simulations to do while calculating accuracy. | Probably best to leave it at 10000 as a default. Any integer is valid. |


### Sortition Section
| Parameter | Meaning | Values |
| --- | --- | --- |
|   |   |   |
|   |   |   |
|   |   |   |
|   |   |   |

### Annealing Section
| Parameter            | Meaning                                                                                                         | Values                                      |
|----------------------|-----------------------------------------------------------------------------------------------------------------|---------------------------------------------|
| use_annealing        | What it sounds like. Whether or not to calculate annealing.                                                     | True or False                               |
| annealing_iterations | Number of updates to run annealing for. One update is a single delegation.                                      | Any int value (likely between 100 and 100,000) |
| annealing_strategy   | Whether to use annealing with automatic temperature decrease or only accept moves that improve accuracy.        | "greedy" or "cooling"                       |
| score_metric         | deprecated, ignore for now. Always uses group accuracy as the scoring metric.                                   |                                             |
| allow_guru_changes   | deprecated, ignore for now. Currently an annealing step can always create a new guru. Easy to change if desired |                                             |

