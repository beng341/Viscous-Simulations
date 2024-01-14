#!/usr/bin/env python3

import copy
import os
import sys

import Experiment as exp
import config
from utils import file_utils as fu

# config_path = os.getcwd() + "/config_examples/config_documented.txt"
config_path = os.getcwd() + "/paper_experiments/Fig_2-CBA-optimal_alpha/config-experiment-2023-11-09_12-49-00-983866-competencies_args-name=CBA_exponential.txt"
# config_path = os.getcwd() + "/paper_experiments/Fig-competence_placement/ER_gaussian-teeny.txt"
# config_path = os.getcwd() + "/paper_experiments/Fig-competence_placement/BA_gaussian_degree_inverse-teeny.txt"
# config_path = os.getcwd() + "/paper_experiments/Fig-competence_placement/BA_gaussian-teeny.txt"

s = sys.argv
if len(sys.argv) > 1:
    config_path = f"{os.getcwd()}/{sys.argv[1]}"

print(f"Starting run using config in: {config_path}")

param_dict, configparser = config.parse_config_file(config_path)

# check to see if the network type is folder_all
# if so, break it down into many experiments with "custom" voter_network_type and save them as a normal experiment
all_folder_params = []
all_configparsers = []
if param_dict["election"]["voter_network_type"] == "folder_all":

    folder_path = param_dict["election"]["network_path"]
    if not os.path.isabs(folder_path):
        folder_path = os.path.abspath(folder_path)
    paths = fu.file_paths_in_folder(folder_path=folder_path, extension=".edges")

    batch_experiments = []
    for path in paths:
        # make new param dict
        new_folder_experiment_param_dict = copy.deepcopy(param_dict)
        new_folder_experiment_param_dict["election"]["voter_network_type"] = "custom"
        new_folder_experiment_param_dict["election"]["voter_network_path"] = os.path.join(folder_path, path)

        # make new configparser
        new_configparser = fu.deep_copy(configparser)
        new_configparser.set("election", "voter_network_type", "custom")
        new_configparser.set("election", "voter_network_path", f"'{os.path.join(folder_path, path)}'")

        all_folder_params.append(new_folder_experiment_param_dict)
        all_configparsers.append(new_configparser)
else:
    all_folder_params.append(param_dict)
    all_configparsers.append(configparser)

# run and save separate results file for each network pointed at
for idx, param_dict in enumerate(all_folder_params):

    all_experiment_params = config.all_experiment_params_from_config_data(param_dict)
    all_experiments = exp.experiments_from_config_params(all_experiment_params)
    # all_experiments = [init_from_config_file(param_dict) for param_dict in all_experiment_params]

    exp_name = None
    complete_experiments = []
    for inner_idx, ex in enumerate(all_experiments):
        print(f"Starting experiment {inner_idx+1} of {len(all_experiments)}")

        if isinstance(ex, list):
            exp.run_batch_experiments(ex)
        elif isinstance(ex, exp.Experiment):
            exp.run_single_experiment(ex)
        complete_experiments.append(ex)

        df = fu.dataframe_from_experiments(complete_experiments, param_dict, exp_name)
        fu.save_experiments(all_configparsers[idx], df, save_df_csv=True, save_config_parser=True)
        exp_name = df.name

        if "individual_details" in param_dict["output"] and param_dict["output"]["individual_details"]:
            fu.save_detailed_results(ex, param_dict, exp_name)

fu.save_configparser(configparser, df)
