import pandas as pd
import config
import os
import Experiment
from datetime import datetime
import ast
import configparser
import pickle
import numpy as np


def file_paths_in_folder(folder_path, extension=".txt", must_contain=[], recursive=False):
    """
    Return a list of paths, one for each file in a given folder.
    :param folder_path:
    :return:
    """
    if not recursive:
        file_paths = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f)) if f.endswith(extension)]
    else:
        file_paths = [os.path.join(dp, f) for dp, dn, filenames in os.walk(folder_path) for f in filenames if os.path.splitext(f)[1] == extension]

    file_paths = [fp for fp in file_paths if all([kp in fp for kp in must_contain])]

    return file_paths


def _find_changed_parameters(config_data):
    """
    Determine which variables have changed over multiple experiments, if any, by comparing each config dict.
    :param config_data:
    :return:
    """
    multi_value_params, single_value_params = config._flatten_multiparam_dict(config_data)
    if len(multi_value_params) > 0:
        import itertools
        param_names, values = zip(*multi_value_params.items())
        param_combos = [v for v in itertools.product(*values)]
    else:
        # if each param has only a single value add some placeholder values to get one combo
        param_names = [("experiment", "trials")]
        param_combos = [(config_data["experiment"]["trials"],)]

    param_combos.sort()
    return param_names, param_combos


def _make_param_value_rows(param_names, param_combos):
    """
    Create a row for each combination of varied param values across experiments.
    :param param_names:
    :param param_combos:
    :return:
    """
    param_value_rows = []
    for i, param_name in enumerate(param_names):  # each (section, param name) tuple that was changed
        row = [param_name]
        for param_values in param_combos:  # should be tuples with all combinations of param values
            row.append(param_values[i])
        param_value_rows.append(row)
    return param_value_rows


def save_detailed_results(experiments, config_data, exp_name):
    """
    Output a file for each experiment listing details of each guru and other statistics too fine-grained for the
    more general experiment results file.
    :param experiments:
    :param config_data:
    :param exp_name:
    :return:
    """
    print(f"exp_name: {exp_name}")

    param_names, param_combos = _find_changed_parameters(config_data)
    if not isinstance(experiments, list):
        experiments = [experiments]

    out_folder = config_data["output"]["output_path"]
    path = os.path.join(os.getcwd(), f"{out_folder}", exp_name, "detailed_results")
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)

    for ex_idx, ex in enumerate(experiments):
        # collect the information that will be output
        unique_values = dict()
        for param_name in param_names:
            unique_values[param_name[1]] = ex.config_data[param_name[0]][param_name[1]]
        changed_params = [f"{k}={v}" for k, v in unique_values.items()]
        unique_string = "-".join(changed_params)

        results_data = {
            "Guru Accuracies": [],
            "Guru Weights": [],
            "Optimal Alpha": [],
            "Grofman Distance": [],
            "Guru Weight Gini": [],
            "Guru Weight Banzhaf": [],
            "Chain Length Gini": []
        }
        df = pd.DataFrame()


        # Collect information from each individual election within each experiment
        for el in ex.elections:
            accs = el.competencies
            guru_accs = el.delegations.get_guru_accuracies(all_accuracies=accs)
            guru_acc_pairs = [(idx, round(comp, 3)) for idx, comp in guru_accs.items()]
            results_data["Guru Accuracies"].append(guru_acc_pairs)

            guru_weights = el.delegations.get_guru_weights()
            guru_weight_pairs = [(idx, round(weight, 3)) for idx, weight in guru_weights.items()]
            results_data["Guru Weights"].append(guru_weight_pairs)

            if len(el.optimal_alphas) > 0:
                alpha_opts = el.optimal_alphas
                results_data["Optimal Alpha"].append(alpha_opts)

        if ex.calculate_grofman_distance:
            results_data["Grofman Distance"] = ex.grofman_distances
        if ex.calculate_gini_weight_index:
            results_data["Guru Weight Gini"] = ex.gini_indices_guru_weight
        if ex.calculate_banzhaf_weight_index:
            results_data["Guru Weight Banzhaf"] = ex.banzhaf_indices_guru_weight
        if ex.calculate_gini_chain_length_index:
            results_data["Chain Length Gini"] = ex.gini_indices_chain_lengths

        # if len(results_data["Optimal Alpha"]) == 0:
        #     del results_data["Optimal Alpha"]
        to_delete = []
        for key, val in results_data.items():
            if len(val) == 0:
                to_delete.append(key)
        for key in to_delete:
            del results_data[key]

        # Output a single file for each Experiment that was run
        df = pd.DataFrame.from_dict(results_data)
        filename = f"detailed_results-{unique_string}"
        if len(experiments) > 1:
            filename += f"{ex_idx} of {len(experiments)}"

        df.to_csv(path + f"/{filename}.csv", index=False)

def dataframe_from_experiments(experiments, config_data, exp_name):
    """
    From a list of experiments and the config data create a Dataframe which is used to save the results in a csv.
    From the config data identify which parameters have varied over experiments and  create a row for each of them.
    :param experiments:
    :param config_data: original config data loaded from file which contains each value to experiment over
    :param exp_name: None if first time calling this. Subsequently, the name of the ongoing results file.
    :return:
    """
    # # first determine which variables have changed over multiple experiments, if any, by comparing each config dict
    #     # e.g. trials and num_voters
    # multi_value_params, single_value_params = config._flatten_multiparam_dict(config_data)
    # if len(multi_value_params) > 0:
    #     import itertools
    #     param_names, values = zip(*multi_value_params.items())
    #     param_combos = [voter for voter in itertools.product(*values)]
    # else:
    #     # if each param has only a single value add some placeholder values to get one combo
    #     param_names = [("experiment", "trials")]
    #     param_combos = [(config_data["experiment"]["trials"], )]
    #
    # param_combos.sort()
    param_names, param_combos = _find_changed_parameters(config_data)

    # want list of changed variables: [trials, num_voters] and pairs of values: [(2, 10), (3, 10), (2, 100), (3, 100)]

    # # add row for each combination of varied param values
    # param_value_rows = []
    # for i, param_name in enumerate(param_names):    # each (section, param name) tuple that was changed
    #     row = [param_name]
    #     for param_values in param_combos:   # should be tuples with all combinations of param values
    #         row.append(param_values[i])
    #     param_value_rows.append(row)
    param_value_rows = _make_param_value_rows(param_names, param_combos)

    # get results from each completed experiment
    ex_results_dict = dict()
    for ex in experiments:
        ex_results = Experiment.experiment_results_dict(config_data, ex)
        ex_key = tuple(ex) if isinstance(ex, list) else tuple([ex])
        ex_results_dict[ex_key] = ex_results

    # add row of results for each voting method calculated
    # Assume that each experiment uses the same set of voting methods (?)
    result_cols = []
    param_name_col = list(list(ex_results_dict.values())[0].keys())
    result_cols.append(param_name_col)

    for param_idx in range(1, len(param_value_rows[0])):    # skip first index, it is the param name
        # make dict of each param value then find the one experiment that matches those values, add results
        specific_values = dict()
        for single_param_row in param_value_rows:
            specific_values[single_param_row[0]] = single_param_row[param_idx]

        # find the specific experiment that matches the current dict of param values
        for ex in experiments:

            perfect_match = True
            for param_name_tuple, param_value in specific_values.items():

                if isinstance(ex, list):
                    if ex[0].config_data[param_name_tuple[0]][param_name_tuple[1]] != param_value:
                        perfect_match = False
                else:
                    if ex.config_data[param_name_tuple[0]][param_name_tuple[1]] != param_value:
                        perfect_match = False

            if perfect_match:

                ex_key = tuple(ex) if isinstance(ex, list) else tuple([ex])
                ex_results = ex_results_dict[ex_key]

                col = []

                for result_name in param_name_col:
                    col.append(ex_results[result_name])

                result_cols.append(col)

    # transpose the result_accuracy columns to match the form of param_value_rows
    result_rows = list(map(list, zip(*result_cols)))

    # from param_names create a good name for the resulting csv
    if exp_name is None:
        exp_name = config_data["experiment"]["experiment_name"]
        changed_params = [name_tuple[1] for name_tuple in param_names]
        param_part = "-".join(changed_params)
        unique_part = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        exp_name = f"experiment-{unique_part}-{param_part}-name={exp_name}"

    all_rows = param_value_rows + result_rows + [[config_data["experiment"]["experiment_name"]]]
    df = pd.DataFrame(data=all_rows, index=None)
    df.name = exp_name

    return df


def save_experiments(configparser, df, save_df_csv=True, save_config_parser=True):
    """
    Given a named dataframe containing the formatted results of an experiment, save it and the config data that created
    it to file in the same folder, within the results folder.
    Create folders that don't exist.
    :param configparser:
    :param df:
    :return:
    """
    ex_name = df.name

    # make results directory if it does not exist
    out_folder = ast.literal_eval(configparser.get("output", "output_path", fallback="results"))
    path = os.path.join(os.getcwd(), f"{out_folder}")
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)

    # make folder to contain the result_accuracy csv and generating config file
    path = os.path.join(os.getcwd(), f"{out_folder}/{ex_name}")
    if not os.path.exists(path):
        os.mkdir(path)

    print(f"Saving results {df.name} to {path}")

    if save_df_csv:
        df.to_csv(path + f"/{df.name}.csv", index=False, header=False )

    if save_config_parser:
        with open(path + f"/config-{ex_name}.txt", 'w') as f:
            configparser.write(f)


def save_configparser(configparser, df):
    """
    Given a named dataframe containing the formatted results of an experiment, save the configparser used to generate
    the data to the parent folder of where save_experiments() above would save the experiment results.
    Create folders that don't exist.
    :param configparser:
    :param df:
    :return:
    """
    ex_name = df.name

    # make results directory if it does not exist
    out_folder = ast.literal_eval(configparser.get("output", "output_path", fallback="results"))
    path = os.path.join(os.getcwd(), f"{out_folder}")
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)

    print(f"Saving configparser to {path}")

    with open(path + f"/config-{ex_name}.txt", 'w') as f:
        configparser.write(f)


def deep_copy(config:configparser.ConfigParser)->configparser.ConfigParser:
    """deep copy config"""
    rep = pickle.dumps(config)
    new_config = pickle.loads(rep)
    return new_config


def extract_delegation_mechanism_from_file(filename):
    """
    Note: Assumes that there is exactly one match and no overlap between delegation mechanisms and anything else.
    (Might become a bad assumption for "max" in particular)
    :param filename:
    :return:
    """
    del_mechs = {
        "max": "Max",
        "random_better": "Random Better",
        "proportional_better": "Prop. Better",
        "proportional_weighted": "Prop. Weighted"
    }
    for del_mech in del_mechs.keys():
        if f"={del_mech}" in filename:
            return del_mech
    return None


def extract_network_type_from_file(filename):
    """
    Note: Assumes that there is exactly one match and no overlap between network types and anything else.
    Might be limiting since the network types are so small...
    For now, assume network type is in the format "={}_" as is the case with my current experiments.
    :param filename:
    :return:
    """
    network_types = {
        "ER",
        "BA"
    }
    for net_type in network_types:
        if f"={net_type}_" in filename:
            return net_type
    return None


def extract_competence_distribution_from_file(filename):
    """
    Note: Assumes that there is exactly one match and no overlap between competence distributions and anything else.
    :param filename:
    :return:
    """
    competencies = {
        "uniform",
        "gaussian",
        "exponential"
    }
    for competence in competencies:
        if f"{competence}" in filename:
            return competence
    return None


def extract_mean_competence_from_file(filename):
    """
    Note: Assumes that there is exactly one match and no overlap between competence distributions and anything else.
    :param filename:
    :return:
    """
    competencies = {
        "uniform",
        "gaussian",
        "exponential"
    }
    competence_dist = extract_competence_distribution_from_file(filename)
    a = filename.find("competencies_args=")
    b = filename[a:].find("-")
    args = eval(filename[a + len("competencies_args="):a+b])

    mean = -1

    if competence_dist == "uniform":
         mean = round(np.mean(args), 3)
    elif competence_dist == "gaussian":
        mean = args[2]
    elif competence_dist == "exponential":
        mean = args[0]

    return mean

