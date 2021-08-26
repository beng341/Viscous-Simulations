import pandas as pd
import config
import string
import random
import os
from datetime import datetime


def read_network_file(filename):
    """
    Load a file that contains a list of edges describing a particular network.
    Assumes the file has one edge per line, formatted as two node indices; "0 1" is an edge from 0 to 1
    :param filename: path+name of the file
    :return: List of edges that can be used to construct an nx.DiGraph
    """
    file = open(filename, "r")
    edges = []
    for line in file.readlines():
        nodes = line.split(" ")
        edges.append(tuple([int(node) for node in nodes]))

    return edges


def file_paths_in_folder(folder_path, format=".txt"):
    """
    Return a list of paths, one for each file in a given folder.
    :param folder_path:
    :return:
    """
    file_paths = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f)) if f.endswith(format)]
    return file_paths


def dataframe_from_experiments(experiments, config_data):
    """
    From a list of experiments and the config data create a Dataframe which is used to save the results in a csv.
    From the config data identify which parameters have varied over experiments and  create a row for each of them.
    :param config_data: original config data loaded from file which contains each value to experiment over
    :return:
    """
    # first determine which variables have changed over multiple experiments, if any, by comparing each config dict
        # e.g. trials and num_voters
    multi_value_params, single_value_params = config._flatten_multiparam_dict(config_data)
    if len(multi_value_params) > 0:
        import itertools
        param_names, values = zip(*multi_value_params.items())
        param_combos = [v for v in itertools.product(*values)]
    else:
        # if each param has only a single value add some placeholder values to get one combo
        param_names = [("experiment", "trials")]
        param_combos = [(config_data["experiment"]["trials"], )]

    param_combos.sort()

    # want list of changed variables: [trials, num_voters] and pairs of values: [(2, 10), (3, 10), (2, 100), (3, 100)]

    # add row for each combination of varied param values
    param_value_rows = []
    for i, param_name in enumerate(param_names):    # each (section, param name) tuple that was changed
        row = [param_name]
        for param_values in param_combos:   # should be tuples with all combinations of param values
            row.append(param_values[i])
        param_value_rows.append(row)

    # add row of results for each voting method calculated
    result_cols = []
    for param_idx in range(1, len(param_value_rows[0])):    # skip first index, it is the param name
        # make dict of each param value then find the one experiment that matches those values, add results
        specific_values = dict()
        for single_param_row in param_value_rows:
            specific_values[single_param_row[0]] = single_param_row[param_idx]

        col = []
        # find the specific experiment that matches the current dict of param values
        for ex in experiments:
            if len(result_cols) == 0:
                # add first column with labels for each voting method used
                name_col = []
                if ex.calculate_direct_prob:
                    name_col.append("direct")
                if ex.calculate_liquid_prob:
                    name_col.append("liquid")
                if ex.use_annealing:
                    name_col.append("liquid-annealing")
                if ex.calculate_sortition_prob:
                    name_col.append("sortition")
                result_cols.append(name_col)

            perfect_match = True
            for param_name_tuple, param_value in specific_values.items():
                if ex.config_data[param_name_tuple[0]][param_name_tuple[1]] != param_value:
                    perfect_match = False

            if perfect_match:
                ex_results = ex.mean_results()
                if ex.calculate_direct_prob:
                    col.append(ex_results[0])
                if ex.calculate_liquid_prob:
                    col.append(ex_results[1])
                if ex.use_annealing:
                    col.append(ex_results[2])
                if ex.calculate_sortition_prob:
                    col.append(ex_results[3])
                result_cols.append(col)

    # transpose the result columns to match the form of param_value_rows
    result_rows = list(map(list, zip(*result_cols)))

    # from param_names create a good name for the resulting csv
    changed_params = [name_tuple[1] for name_tuple in param_names]
    param_part = "-".join(changed_params)
    unique_part = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"experiment-{unique_part}-{param_part}"

    all_rows = param_value_rows + result_rows
    df = pd.DataFrame(data=all_rows, index=None)
    df.name = filename

    return df


def save_experiments(configparser, df):
    """
    Given a named dataframe containing the formatted results of an experiment, save it and the config data that created
    it to file in the same folder, within the results folder.
    Create folders that don't exist.
    :param configparser:
    :param df:
    :return:
    """
    print(df.name)
    ex_name = df.name

    # make results directory if it does not exist
    path = os.path.join(os.getcwd(), f"results")
    if not os.path.exists(path):
        os.mkdir(path)

    # make folder to contain the result csv and generating config file
    path = os.path.join(os.getcwd(), f"results/{ex_name}")
    if not os.path.exists(path):
        os.mkdir(path)

    df.to_csv(path + f"/{df.name}.csv", index=False, header=False )

    with open(path + f"/config-{ex_name}.txt", 'w') as f:
        configparser.write(f)


