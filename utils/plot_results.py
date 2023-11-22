import collections.abc

import matplotlib.pyplot as plt
import pandas as pd
import ast
import itertools
import utils.file_utils as fu
import os
import configparser
import numpy as np

def load_results_dataframe(path, header=None):
    """
    Load a csv file output from running an experiment and return as a DataFrame
    :param path:
    :return:
    """
    df = pd.read_csv(path, index_col=0, header=header)
    return df


def separate_dfs_for_unique_col_values(df, row_indices_to_filter, col_values_to_include=None):
    """

    :param df:
    :param row_indices_to_filter:
    :param col_values_to_include: dict of row index mapped to collection of values; only add column if that row/column
    matches the given value
    :return:
    """
    filter_rows = [list(set(df.iloc[row_idx].tolist())) for row_idx in row_indices_to_filter]
    filter_rows = [sorted(filtered_row) for filtered_row in filter_rows]
    filter_rows.sort()  # sort so we have a predictable order (assuming we know the values in the row)

    # get each combination of the unique values in the rows we are filtering on
    row_values_to_match = list(itertools.product(*filter_rows))

    filtered_dfs = []
    for idx, filter_values in enumerate(row_values_to_match):
        print(f"Added series {idx} of {len(row_values_to_match)}")

        matching_column_indices = []

        for col_idx in range(0, len(df.columns)):
            selection = df.iloc[row_indices_to_filter, col_idx].tolist()

            if set(selection) == set(filter_values):

                if col_values_to_include is not None:
                    # filter only to values that are wanted (e.g. only include random_better delegations)

                    add_col_idx = True  # Add only if all specific values match the data
                    for row_idx, good_row_vals in col_values_to_include.items():
                        tmp = df.iloc[row_idx, col_idx]
                        if df.iloc[row_idx, col_idx] not in good_row_vals:
                            add_col_idx = False

                    if add_col_idx:
                        matching_column_indices.append(col_idx)
                else:
                    # include all values in matching columns
                    matching_column_indices.append(col_idx)

        if len(matching_column_indices) > 0:
            filtered_df = df.iloc[:, matching_column_indices]
            filtered_dfs.append(filtered_df)

    return filtered_dfs


def filter_df_to_match_values(df, row_values_to_match, row_indices_to_filter_on):
    """
    Filter dataframe by removing columns unless all indicated rows in a column match the indicated values
    :param df:
    :param row_indices_to_filter_on: List of row indices
    :param row_values_to_match: List with one value per row index containing a value the column must have in that row to be kept
    :return:
    """
    # filtered_dfs = []

    matching_column_indices = []
    # row_indices_to_filter_on = list(indexed_row_values_to_match.keys())
    # row_values_to_match = [indexed_row_values_to_match[row] for row in row_indices_to_filter_on]

    # TODO: indexed_row_values_to_match gives lists of values, how should we handle that? Probably at a higher level...

    for col_idx in range(0, len(df.columns)):
        selection = df.iloc[row_indices_to_filter_on, col_idx].tolist()[0]
        if selection == row_values_to_match:
            matching_column_indices.append(col_idx)

    print(f"selection: {selection}")
    print(f"len(matching_columns) = {len(matching_column_indices)})")
    print("---------------------------------------------------------------------------")

    filtered_df = df.iloc[:, matching_column_indices]
    # filtered_dfs.append(filtered_df)
    return filtered_df


def plot_from_multiple_experiment_variables(df, row_indices_to_filter, series_indices_to_add, row_labels, x_range_row, col_values_to_include=None, use_std=True, show_plot=False, params=None):
    """

    :param df:
    :return:
    """
    filtered_dfs = separate_dfs_for_unique_col_values(df, row_indices_to_filter, col_values_to_include=col_values_to_include)

    for idx, filtered_df in enumerate(filtered_dfs):

        plot_rows(filtered_df, series_indices=series_indices_to_add, row_labels=[row_labels[idx]], x_range_row=x_range_row, use_std=use_std, params=params)

    if show_plot:
        plt.show()


def plot_rows(df, series_indices, row_labels, x_range_row, use_std=True, params=None):
    """
    Plot one or more rows from the given dataframe.
    :param df:
    :param series_indices: Index of the row being added to plot.
    :param row_labels: String describing the current row, for use in the legend.
    :param use_std: Setting this to true will assume that each row label specified above has a corresponding row
    immediately beneath it containing std for the above row
    :return:
    """

    # should get all values in first row (not column with the label) and convert to the correct type (int, tuple, etc)
    # these values are used for setting the voter_weights coordinates, will need to be done manually for each different experiment
    if x_range_row is None:
        x_values = None
    elif isinstance(x_range_row, collections.abc.Iterable):
        x_values = x_range_row
    else:
        first_row = df.iloc[x_range_row].tolist()
        first_row = [ast.literal_eval(item) if type(item) is str else item for item in first_row]

        x_values = first_row

    #########
    ### Graph generation starts here
    #########

    series = [df.iloc[idx].astype(float).tolist() for idx in series_indices]

    if use_std:
        std_rows = [df.iloc[idx+1].astype(float).tolist() for idx in series_indices]

    for idx, s in enumerate(series):

        if x_values is None:
            x_values = range(len(s))

        if params:
            for name, value in params.items():

                if name == "alpha":
                    from cycler import cycler
                    import matplotlib as mpl
                    to_rgba = mpl.colors.ColorConverter().to_rgba  #
                    color_list = []
                    for i, col in enumerate(plt.rcParams['axes.prop_cycle']):
                        color_list.append(to_rgba(col['color'], value))
                    plt.rcParams['axes.prop_cycle'] = cycler(color=color_list)
                else:
                    plt.rcParams[name] = value
            # from cycler import cycler
            # import matplotlib as mpl
            # to_rgba = mpl.colors.ColorConverter().to_rgba  #
            # color_list = []
            # for i, col in enumerate(plt.rcParams['axes.prop_cycle']):
            #     color_list.append(to_rgba(col['color'], 0.1))
            # plt.rcParams['axes.prop_cycle'] = cycler(color=color_list)


        if use_std:
            plt.errorbar(x_values, s, yerr=std_rows[idx], elinewidth=0.8, label=row_labels[idx])
        else:
            plt.plot(x_values, s, label=row_labels[idx])


def make_liquid_sortition_plot():
    """
    Load in the relevant result_accuracy files and make a plot comparing accuracy from liquid democracy with accuracy from
    sortition with the same fraction of voters working directly in each case
    :return:
    """

    use_std = True
    # 1. add liquid democracy results to the plot
    # Facebook Network
    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    # ER Network
    # path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path)
    row_labels = ["max",
                  "random (liquid)",
                  "random better"]

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0],
                                            series_indices_to_add=[2],
                                            row_labels=row_labels,
                                            x_range_row=1,
                                            show_plot=False,
                                            use_std=use_std)

    # 2. Add sortition results to the plot
    # Facebook Network
    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_17-29-28-sortition_args-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_17-29-28-sortition_args-sortition_method-name=liquid_participation_chance.csv"
    # ER Network
    # path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-55-42-sortition_args-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_15-55-42-sortition_args-sortition_method-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path)
    row_labels = ["most accurate",
                  "random (sortition)"]

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[1],
                                            series_indices_to_add=[2],
                                            row_labels=row_labels,
                                            x_range_row=0,
                                            show_plot=False,
                                            use_std=use_std)


    # 3. Add axis labels, set the correct range, etc.

    y_axis_label = "group accuracy"       # probably just depends on the experiment
    x_axis_label = "fraction of voters participating directly"
    y_range = (0, 1)

    plt.ylim(y_range)
    plt.legend()

    plt.xlabel(x_axis_label)
    plt.ylabel(y_axis_label)

    plt.grid(visible=True, axis="y")

    plt.title("Sortition vs Liquid Democracy on Facebook Network")
    plt.tight_layout()

    folder = "paper_results/liquid_vs_sortition"
    if use_std:
        filename = "Facebook_Network-with_errors.png"
    else:
        filename = "Facebook_Network.png"

    # plt.show()

    plt.savefig(os.path.join(folder, filename), bbox_inches="tight")


def make_liquid_plot_many_dist_parameters():
    """
    Plot just LD with many different parameters, mostly as a way to test the more general plotting code.
    :return:
    """

    use_std = False
    # 1. add liquid democracy results to the plot
    # facebook network
    # path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    # ER network
    # path = "/Users/ben/PycharmProjects/Liquid-Simulations/results/sampled_dist_on_3437/experiment-2021-09-29_22-23-41-competencies_args-delegation_mech-guru_chance-name=sampled-liquid-uniform/experiment-2021-09-29_22-23-41-competencies_args-delegation_mech-guru_chance-name=sampled-liquid-uniform.csv"
    path = "results/sampled_dist_on_3437/experiment-2021-10-04_14-21-05-467048-competencies_args-sortition_args-sortition_method-name=sampled-sortition-exponential/experiment-2021-10-04_14-21-05-467048-competencies_args-sortition_args-sortition_method-name=sampled-sortition-exponential.csv"
    df = load_results_dataframe(path)
    # row_labels = ["max",
    #               "random (liquid)",
    #               "random_better"]
    row_labels = ["exponential, mean = 0.10",
                  "exponential, mean = 0.20",
                  "exponential, mean = 0.30",
                  "exponential, mean = 0.40",
                  "exponential, mean = 0.50",
                  "exponential, mean = 0.60",
                  "exponential, mean = 0.70",]
    col_values_to_include = {2: ["most accurate"]}

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0,2],
                                            series_indices_to_add=[3],
                                            row_labels=row_labels,
                                            x_range_row=1,
                                            col_values_to_include=col_values_to_include,
                                            show_plot=False,
                                            use_std=use_std)


    # # 2. Add sortition results to the plot
    # # facebook network
    # # path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-29-28-sortition_args-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_17-29-28-sortition_args-sortition_method-name=liquid_participation_chance.csv"
    # # ER network
    # path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-55-42-sortition_args-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_15-55-42-sortition_args-sortition_method-name=liquid_participation_chance.csv"
    # df = load_results_dataframe(path)
    # row_labels = ["most accurate",
    #               "random (sortition)"]
    #
    # plot_from_multiple_experiment_variables(df,
    #                                         row_indices_to_filter=1,
    #                                         row_indices_to_add=[2],
    #                                         row_labels=row_labels,
    #                                         x_range_row=0,
    #                                         show_plot=False,
    #                                         use_std=use_std)


    # 3. Add axis labels, set the correct range, etc.

    y_axis_label = "group accuracy"       # probably just depends on the experiment
    x_axis_label = "fraction of voters participating directly"
    y_range = (0, 1)

    plt.ylim(y_range)
    plt.legend(loc="lower right")

    plt.xlabel(x_axis_label)
    plt.ylabel(y_axis_label)

    plt.grid(visible=True, axis="y")

    plt.title("Group accuracy as voter competency changes; SO with most accurate voters")
    plt.tight_layout()

    plt.show()


def plot_competency_dist_results():
    """
    Make a plot comparing results of one or more voting methods across several parameters of a competency distribution.
    Meant to be used with data in paper_results/competency_distribution folder.
    :return:
    """

    # Load data
    path = "paper_results/competency_distributions/experiment-2021-10-04_14-18-14-309668-competencies_args-sortition_args-sortition_method-name=sampled-sortition-uniform/experiment-2021-10-04_14-18-14-309668-competencies_args-sortition_args-sortition_method-name=sampled-sortition-uniform.csv"
    df = load_results_dataframe(path)

    # Used to label the data series in the legend. Series should be sorted in ascending order so these values should
    # correspond to that same order.
    row_labels = ["uniform, mean = 0.10",
                  "uniform, mean = 0.20",
                  "uniform, mean = 0.30",
                  "uniform, mean = 0.40",
                  "uniform, mean = 0.50",
                  "uniform, mean = 0.60",
                  "uniform, mean = 0.70"]

    # Whether or not to include bars showing standard deviation. Generally the std plots are much noisier and less
    # appealing to look at but it is good to use at times.
    use_std = False

    # Set to None to include all values (e.g. "random", "random_better", "max"), or filter to only the matching values
    # To filter: Map the row index to filter on to a list of acceptable values for that row. Only columns matching those
    # values will be included.
    col_values_to_include = {2: ["random"]}

    # List of rows, each set of unique values in a column at these rows will be grouped together to form a data series
    # e.g. you could put the index of competencies_args and delegation_mech rows in here to get one series for
    # each delegation mechanism/competency distribution pair. Then a series might be "uniform mean 0.7 with max dels"
    rows_to_group_by = [0, 2]

    # The single row containing the values to use on the voter_weights axis. In this method this should correspond to either the
    # guru_chance or sortition_args rows.
    x_range_row = 1

    # The row(s) containing the actual y values we want in the plot. Usually only a single value here but if the same
    # file has liquid accuracy and sortition accuracy you can plot them both by including both row indices.
    y_val_rows = [3]

    # Add the data specified above to the plot but do not yet show it.
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=rows_to_group_by,
                                            series_indices_to_add=y_val_rows,
                                            row_labels=row_labels,
                                            x_range_row=x_range_row,
                                            col_values_to_include=col_values_to_include,
                                            show_plot=False,
                                            use_std=use_std)


    # The above process to call plot_from_multiple_experiment_variables can be repeated to add data from a second
    # file to the same plot.


    # Add axis labels, set the correct range, etc.

    y_axis_label = "group accuracy"
    x_axis_label = "fraction of voters participating directly"
    y_range = (0, 1)

    plt.ylim(y_range)
    plt.legend(loc="lower right")

    plt.xlabel(x_axis_label)
    plt.ylabel(y_axis_label)

    plt.grid(visible=True, axis="y")

    plt.title("Group accuracy as voter competency changes; SO with random voters")
    plt.tight_layout()

    folder = "paper_results/competency_distributions"
    filename = "random-uniform.png"

    # plt.show()

    plt.savefig(os.path.join(folder, filename), bbox_inches="tight")


def __prepare_network_plotting_data(network_statistics_path, results_folder, filename_substrings_by_series, series_filter_dict, row_indices_to_filter_on):

    network_statistics_df = pd.read_csv(network_statistics_path, index_col=0)

    df_network_idx_pairs = dict()

    # for simplicity of coding treat each series separately; load data and repeat all processing for each series
    for series_label, filename_substrings in filename_substrings_by_series.items():

        # load all results files in specified folder
        result_paths = fu.file_paths_in_folder(results_folder, extension=".csv", must_contain=filename_substrings, recursive=True)

        # load configparsers for each result_accuracy so we can identify which network it used
        config_paths = fu.file_paths_in_folder(results_folder, extension=".txt", must_contain=filename_substrings, recursive=True)
        cparsers = [configparser.ConfigParser() for _ in config_paths]
        [cparsers[i].read(config_paths[i]) for i in range(len(config_paths))]

        print(cparsers[0].sections())

        network_names = [ast.literal_eval(cp.get("election", "network_path")) for cp in cparsers]

        # filter out any config files in the base experiment directory
        # these are the ones corresponding to folder_all config files, rather than the ones in subfolders
        bad_cp_indices = []
        for cp_idx in range(len(cparsers)):
            try:
                if ast.literal_eval(cparsers[cp_idx].get("election", "voter_network_type")) == "folder_all":
                    bad_cp_indices.append(cp_idx)
            except ValueError:
                continue
        for bad_idx in sorted(bad_cp_indices, reverse=True):
            cparsers.pop(bad_idx)
            network_names.pop(bad_idx)

        # if multiple files are referring to the same networks, we need to ignore duplicates and get the unique index
        # number of each network
        # get list with those indices in order corresponding to the existing list of network indices

        # we want a list wherein idx i contains the index of the network being used in experiment i
        # we can only reliably get that from parsing out the actual network path
        # ASSUME: that the network filename begins with the index of the network in the network statistics file
        # unique_network_indices = dict()
        unique_network_indices = []
        for net_name in network_names:
            # if net_name not in unique_network_indices:
            #     unique_network_indices[net_name] = len(unique_network_indices)

            # assumes a path/filename such as: '/Users/ben/PycharmProjects/Liquid-Simulations/data/Unit-tests/ER-range_of_connectivity/43-generated-ER-100-16383087999836.edges'
            net_idx = int(net_name.split("/")[-1].split("-")[0])
            unique_network_indices.append(net_idx)
        # unique_network_indices = [unique_network_indices[net_name] for net_name in network_names]

        # for testing with less waiting just load a subset of results
        print(f"There are a total of {len(result_paths)} relevant experiments.")
        # result_paths = result_paths[:10]

        result_dfs = [load_results_dataframe(r_path) for r_path in result_paths]

        # make sure that we only keep the columns containing the data specified in each
        all_filtered_dfs = [filter_df_to_match_values(df, series_filter_dict[series_label], row_indices_to_filter_on)
                                   for df in result_dfs]

        # sort all_filtered_dfs to be in order by their unique network index
        l = sorted([(all_filtered_dfs[idx], unique_network_indices[idx]) for idx in range(len(all_filtered_dfs))],
                   key=lambda x: x[1])

        # filter out empty dataframes and keep pairs to return
        df_network_idx_pairs[series_label] = [(df, idx) for df, idx in l if not df.empty]

    return network_statistics_df, df_network_idx_pairs


def plot_network_properties_with_accuracy():
    """

    :return:
    """
    # network_statistics_path = "data/generated/generated_small_BA/generated-BA-sampled_network_statistics.csv"
    # network_statistics_path = "data/sampled/athletes/300-spartans-1000-fights/athletes-300-nodes-sampled_network_statistics.csv"
    network_statistics_path = "data/Unit-tests/ER-100_networks/generated-ER-sampled_network_statistics.csv"
    # results_folder = "paper_results/generated_small_set_copy/BA"
    # results_folder = "paper_results/spartans_results"
    results_folder = "results/Unit-Tests/ER-100_networks"

    # should have one value to correspond with each entry in row_indices_to_filter_on
    # the key in this dict is just a name for the filter, not corresponding to anything in the data
    # row_indices_to_filter_on = [0, 1, 2]
    # series_filter_dict = {"gaussian-better": ["(0, 1, 0.4, 0.1)", "random_better", "0.05"],
    #                       "gaussian-max": ["(0, 1, 0.4, 0.1)", "max", "0.05"]}
    row_indices_to_filter_on = [0]
    series_filter_dict = {"gaussian-better-0.1": [0.1],
                          "gaussian-better-0.5": [0.5],
                          "gaussian-better-0.9": [0.9]}

    # The files being used for each series must have *all* of the strings here in their path+filename
    # Should have one entry corresponding to each series in the dict above, even if just an empty list
    # Mostly used to filer for distribution and liquid/sortition
    filename_substrings = {"gaussian-better-0.1": ["gaussian", "Test"],
                           "gaussian-better-0.5": ["gaussian", "Test"],
                           "gaussian-better-0.9": ["gaussian", "Test"]}

    # get network index and dataframe pairs as a dict, a different list of pairs for each series.
    network_stats_df, df_network_idx_pairs = __prepare_network_plotting_data(network_statistics_path, results_folder, filename_substrings, series_filter_dict, row_indices_to_filter_on)

    # remove from this list if you don't want to save images for each statistic
    all_statistics = [
        "mean neighbour degree",
        "mean degree",
        "connectivity",
        "clustering coefficient",
        "radius",
        "diameter"
    ]

    # title = "300 Spartans, Gaussian 0.4, random_better+max, guru_chance=0.05"
    title = "100 voters, Gaussian(0.5, 0.2), varying guru chance and network attachment"
    title = "ER 100 Voters - Liquid Better"
    data_row = 1

    for network_statistic in all_statistics:

        print(f"About to plot {network_statistic}")

        plot_network_properties_and_accuracy(network_stats_df,
                                             df_network_idx_pairs,
                                             network_statistic,
                                             data_row)


        # If desired, could repeat the above process before saving the figure in order to add series from, e.g. a different
        # network type

        plt.ylim((0, 1))

        plt.xlabel(network_statistic.title())
        plt.ylabel("Group Accuracy")
        plt.grid(visible=True, axis="y", alpha=0.6)

        plt.title(title)
        plt.legend()
        plt.tight_layout()


        ax = plt.gca()
        lines, labels = ax.get_legend_handles_labels()

        print(labels)
        labels = ["10% Active Participation", "50% Active Participation", "90% Active Participation", ]
        plt.legend(lines, labels)

        # plt.show()

        folder = "paper_results/network_statistics/ER-100"

        plot_title = "Unit-Tests-gaussian"

        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        plt.savefig(os.path.join(folder, f"{plot_title}-{network_statistic}.png"), bbox_inches="tight")
        plt.clf()


def plot_network_properties_and_accuracy(network_statistics_df, df_network_idx_pairs, network_statistic, data_row):
    """
    Plot the desired network metric against
    :param data_row: The row in DataFrames in df_network_idx_pairs where the value to be plotted exists.
    :return:
    """

    # network_statistics_path = "data/sampled/athletes-tiny-copy/athletes-100-nodes-sampled_network_statistics.csv"
    # network_statistics_df = pd.read_csv(network_statistics_path, index_col=0)
    #
    # results_folder = "results/test_folder_all"
    # result_paths = fu.file_paths_in_folder(results_folder, extension=".csv", recursive=True)
    #
    # # load configparsers for each result_accuracy so we can identify which network it used
    # config_paths = fu.file_paths_in_folder(results_folder, extension=".txt", recursive=True)
    # cparsers = [configparser.ConfigParser() for _ in config_paths]
    # [cparsers[i].read(config_paths[i]) for i in range(len(config_paths))]
    #
    # print(cparsers[0].sections())
    #
    # network_names = [ast.literal_eval(cp.get("election", "network_path")) for cp in cparsers]
    #
    # # filter out the config file in the base experiment directory
    # # super hardcoded and very badly done
    # if ast.literal_eval(cparsers[0].get("election", "voter_network_type")) == "folder_all":
    #     cparsers = cparsers[1:]
    #     network_names = network_names[1:]
    # print(cparsers[0].get("election", "voter_network_type"))
    # network_indices = [int(name.split("-")[-3]) for name in network_names]
    #
    # result_dfs = [load_results_dataframe(r_path) for r_path in result_paths]
    #
    # all_filtered_dfs = [filter_df_to_match_values(df, row_indices_to_filter_on, row_values_to_match) for df in result_dfs]
    #
    # # sort all_filtered_dfs to be in order by network_indices
    # l = sorted([(all_filtered_dfs[idx], network_indices[idx]) for idx in range(len(network_indices))], key=lambda voter_weights: voter_weights[1])
    # all_filtered_dfs = [l[idx][0] for idx in range(len(l))]
    #
    # # sort network statistics to ensure same ordering as filtered dfs
    # network_statistics_df.sort_index(ascending=True, inplace=True)


    #########
    # now we have network_statistics_df and all_filtered_dfs sorted and ready to pull data from for plotting
    #########

    # choose a network statistic for the voter_weights-axis

    x_vals = network_statistics_df[network_statistic]
    x_vals = x_vals.tolist()

    all_x_s = []
    all_y_s = []

    for series, pairs in df_network_idx_pairs.items():
        pairs = [(x_vals[net_idx], float(df.iloc[data_row, 0])) for df, net_idx in pairs]
        # TODO: Check where net_idx in pairs gets assigned. Is it definitely corresponding to the correct list?


        pairs = np.array(pairs)
        x_s = pairs[:, 0]
        all_x_s.append(x_s)
        y_s = pairs[:, 1]
        all_y_s.append(y_s)

        plt.plot(x_s, y_s, marker=".", linestyle="None", label=series)

    return all_x_s, all_y_s


def plot_viscous_delegation_mechanism_accuracy_competence_placement():
    """
    Plot accuracy of multiple delegation mechanisms, each mechanism as one series.
    voter_weights-axis is viscosity
    y-axis is accuracy
    I'm making this for data that has three different network types so make three subplots. Can adjust if reusing later.
    :return:
    """
    # (voter_weights, y) - voter_weights indicates row in axs grid
    fig, axs = plt.subplots(nrows=3, ncols=3, figsize=(12, 6))

    # Despite name, this uses exponential competence
    path = "results/experiment-2023-08-23_15-48-24-729388-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-uniform/experiment-2023-08-23_15-48-24-729388-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-uniform.csv"
    df = load_results_dataframe(path)

    plt.sca(axs[0, 0])
    plt.ylim((0, 1))
    # draw three series - one for each degree based delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to rows forming the unique combinations that match with a series
                                            series_indices_to_add=[5],  # row where the data being plotted is stored
                                            row_labels=["ER p=0.1", "ER p=0.3", "ER p=0.5"],    # label for legend only
                                            x_range_row=2,    # values that go on the voter_weights axis (one int)
                                            col_values_to_include={1: ["degree_based"]},   # row_idx: row_value for what columns to include
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[1, 0])
    plt.ylim((0, 1))
    # draw three series - one for each max delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["max p=0.1", "max p=0.3", "max p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["max"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[2, 0])
    plt.ylim((0, 1))
    # draw three series - one for each random better delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["random better p=0.1", "random better p=0.3", "random better p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["random_better"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)


    ################################################
    # Plot data from uniform competence distribution
    ################################################
    path = "results/experiment-2023-08-24_09-37-17-029413-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-uniform/experiment-2023-08-24_09-37-17-029413-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-uniform.csv"
    df = load_results_dataframe(path)

    plt.sca(axs[0, 1])
    plt.ylim((0, 1))
    # draw three series - one for each degree based delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to rows forming the unique combinations that match with a series
                                            series_indices_to_add=[5],  # row where the data being plotted is stored
                                            row_labels=["degree based p=0.1", "degree based p=0.3", "degree based p=0.5"],    # label for legend only
                                            x_range_row=2,    # values that go on the voter_weights axis (one int)
                                            col_values_to_include={1: ["degree_based"]},   # row_idx: row_value for what columns to include
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[1, 1])
    plt.ylim((0, 1))
    # draw three series - one for each max delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["max p=0.1", "max p=0.3", "max p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["max"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[2, 1])
    plt.ylim((0, 1))
    # draw three series - one for each random better delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["random better p=0.1", "random better p=0.3", "random better p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["random_better"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)


    ################################################
    # Plot data from gaussian competence distribution
    ################################################
    path = "results/experiment-2023-08-24_09-50-29-823568-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-gaussian/experiment-2023-08-24_09-50-29-823568-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-gaussian.csv"
    df = load_results_dataframe(path)

    plt.sca(axs[0, 2])
    plt.ylim((0, 1))
    # draw three series - one for each degree based delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to rows forming the unique combinations that match with a series
                                            series_indices_to_add=[5],  # row where the data being plotted is stored
                                            row_labels=["degree based p=0.1", "degree based p=0.3", "degree based p=0.5"],    # label for legend only
                                            x_range_row=2,    # values that go on the voter_weights axis (one int)
                                            col_values_to_include={1: ["degree_based"]},   # row_idx: row_value for what columns to include
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[1, 2])
    plt.ylim((0, 1))
    # draw three series - one for each max delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["max p=0.1", "max p=0.3", "max p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["max"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[2, 2])
    plt.ylim((0, 1))
    # draw three series - one for each random better delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["random better p=0.1", "random better p=0.3", "random better p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["random_better"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    # Add labels etc, to plot
    y_range = (0, 1)
    for (x, y), ax in np.ndenumerate(axs):
        plt.sca(ax)
        ax.set_ylim(y_range)
        ax.grid(visible=True, axis="y", alpha=0.6)
        ax.set_xticklabels([])
        ax.set_yticklabels([])

        # First Col
        if y == 0:
            y_axis_label = "Group Accuracy"
            plt.ylabel(y_axis_label)
            plt.yticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

        # Last Row
        if x == 2:
            x_axis_label = "Viscosity"
            plt.xlabel(x_axis_label)
            plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

        # Last Col
        if y == 2:
            pass

    # Set row annotations
    rows = ["Degree Based", "Max", "Random Better"]
    pad = 3
    for ax, row in zip(axs[:, 0], rows):
        ax.annotate(row, xy=(0, 0.5), xytext=(-ax.yaxis.labelpad - pad, 0),
                    xycoords=ax.yaxis.label, textcoords='offset points',
                    size=14, ha='right', va='center', rotation=90)

    plt.sca(axs[0, 0])
    plt.title("Exponential")

    plt.sca(axs[0, 1])
    plt.title("Uniform")

    plt.sca(axs[0, 2])
    plt.title("Gaussian")

    lines, labels = fig.axes[0].get_legend_handles_labels()
    fig.legend(lines, labels, loc='center', bbox_to_anchor=(0.5, 0.03), ncol=3)
    plt.tight_layout()

    plt.show()

def plot_viscous_delegation_mechanism_accuracy_random_placement():
    """
    Plot accuracy of multiple delegation mechanisms, each mechanism as one series.
    voter_weights-axis is viscosity
    y-axis is accuracy
    I'm making this for data that has three different network types so make three subplots. Can adjust if reusing later.
    :return:
    """
    # (voter_weights, y) - voter_weights indicates row in axs grid
    fig, axs = plt.subplots(nrows=3, ncols=3, figsize=(12, 6))

    ################################################
    # Plot data from uniform competence distribution
    ################################################
    path = "results/experiment-2023-08-24_10-05-48-127027-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-gaussian-random_placement/experiment-2023-08-24_10-05-48-127027-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-gaussian-random_placement.csv"
    df = load_results_dataframe(path)

    plt.sca(axs[0, 0])
    plt.ylim((0, 1))
    # draw three series - one for each degree based delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to rows forming the unique combinations that match with a series
                                            series_indices_to_add=[5],  # row where the data being plotted is stored
                                            row_labels=["ER p=0.1", "ER p=0.3", "ER p=0.5"],    # label for legend only
                                            x_range_row=2,    # values that go on the voter_weights axis (one int)
                                            col_values_to_include={1: ["degree_based"]},   # row_idx: row_value for what columns to include
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[1, 0])
    plt.ylim((0, 1))
    # draw three series - one for each max delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["max p=0.1", "max p=0.3", "max p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["max"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[2, 0])
    plt.ylim((0, 1))
    # draw three series - one for each random better delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["random better p=0.1", "random better p=0.3", "random better p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["random_better"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)


    ################################################
    # Plot data from uniform competence distribution
    ################################################
    path = "results/experiment-2023-08-24_10-22-04-440283-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-uniform-random_placement/experiment-2023-08-24_10-22-04-440283-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-uniform-random_placement.csv"
    df = load_results_dataframe(path)

    plt.sca(axs[0, 1])
    plt.ylim((0, 1))
    # draw three series - one for each degree based delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to rows forming the unique combinations that match with a series
                                            series_indices_to_add=[5],  # row where the data being plotted is stored
                                            row_labels=["degree based p=0.1", "degree based p=0.3", "degree based p=0.5"],    # label for legend only
                                            x_range_row=2,    # values that go on the voter_weights axis (one int)
                                            col_values_to_include={1: ["degree_based"]},   # row_idx: row_value for what columns to include
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[1, 1])
    plt.ylim((0, 1))
    # draw three series - one for each max delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["max p=0.1", "max p=0.3", "max p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["max"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[2, 1])
    plt.ylim((0, 1))
    # draw three series - one for each random better delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["random better p=0.1", "random better p=0.3", "random better p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["random_better"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)


    ################################################
    # Plot data from gaussian competence distribution
    ################################################
    path = "results/experiment-2023-08-24_10-05-48-127027-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-gaussian-random_placement/experiment-2023-08-24_10-05-48-127027-voter_network_args-delegation_mech-viscosity-name=viscous_experiment-ER-gaussian-random_placement.csv"
    df = load_results_dataframe(path)

    plt.sca(axs[0, 2])
    plt.ylim((0, 1))
    # draw three series - one for each degree based delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to rows forming the unique combinations that match with a series
                                            series_indices_to_add=[5],  # row where the data being plotted is stored
                                            row_labels=["degree based p=0.1", "degree based p=0.3", "degree based p=0.5"],    # label for legend only
                                            x_range_row=2,    # values that go on the voter_weights axis (one int)
                                            col_values_to_include={1: ["degree_based"]},   # row_idx: row_value for what columns to include
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[1, 2])
    plt.ylim((0, 1))
    # draw three series - one for each max delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["max p=0.1", "max p=0.3", "max p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["max"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    plt.sca(axs[2, 2])
    plt.ylim((0, 1))
    # draw three series - one for each random better delegation mechanism
    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0, 1],  # should point to delegation mechs and possible another row
                                            series_indices_to_add=[5],  # replace with row containing liquid accuracy
                                            row_labels=["random better p=0.1", "random better p=0.3", "random better p=0.5"],    # label for legend only
                                            x_range_row=2,    # point at viscosity
                                            col_values_to_include={1: ["random_better"]},   # row_idx: row_value
                                            show_plot=False,
                                            use_std=False)

    # Add labels etc, to plot
    y_range = (0, 1)
    for (x, y), ax in np.ndenumerate(axs):
        plt.sca(ax)
        ax.set_ylim(y_range)
        ax.grid(visible=True, axis="y", alpha=0.6)
        ax.set_xticklabels([])
        ax.set_yticklabels([])

        # First Col
        if y == 0:
            y_axis_label = "Group Accuracy"
            plt.ylabel(y_axis_label)
            plt.yticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

        # Last Row
        if x == 2:
            x_axis_label = "Viscosity"
            plt.xlabel(x_axis_label)
            plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

        # Last Col
        if y == 2:
            pass

    # Set row annotations
    rows = ["Degree Based", "Max", "Random Better"]
    pad = 3
    for ax, row in zip(axs[:, 0], rows):
        ax.annotate(row, xy=(0, 0.5), xytext=(-ax.yaxis.labelpad - pad, 0),
                    xycoords=ax.yaxis.label, textcoords='offset points',
                    size=14, ha='right', va='center', rotation=90)

    plt.sca(axs[0, 0])
    plt.title("Exponential")

    plt.sca(axs[0, 1])
    plt.title("Uniform")

    plt.sca(axs[0, 2])
    plt.title("Gaussian")

    lines, labels = fig.axes[0].get_legend_handles_labels()
    fig.legend(lines, labels, loc='center', bbox_to_anchor=(0.5, 0.03), ncol=3)
    plt.tight_layout()

    plt.show()

def __plot_distribution():
    """
    Plot some points from a distribution just to see what it looks like and compare against another
    :return:
    """

    from scipy.stats import truncexpon
    from scipy.stats import expon
    fig, axs = plt.subplots(1, 2)

    b = 1
    loc = 0
    scale = 1
    r_trunc = truncexpon.rvs(b, loc=loc, scale=scale, size=1000)
    stats = truncexpon.stats(b, loc=loc, scale=scale)
    print("Truncated stats")
    print(stats)
    print(np.mean(r_trunc))

    axs[0].hist(r_trunc, density=False)
    axs[0].set_title("Truncated Exponential")


    r_full = expon.rvs(loc=0, scale=0.5, size=1000).tolist()
    for i in range(len(r_full)):
        while r_full[i] > 1:
            r_full[i] = 1
            # could resample if over 1 but instead just truncate it to 1 to align with the distribution
            # competencies[i] = np.random.exponential(scale)

    # r_full = expon.rvs(loc=0, scale=10, size=1000)
    # stats = expon.stats(loc=0, scale=10)
    print("\n\nFull stats")
    # print(stats)
    print(np.mean(r_full))
    print(np.std(r_full))
    axs[1].hist(r_full, density=False)
    axs[1].set_title("Exponential")

    # plt.legend(loc="best")
    plt.show()


if __name__ == "__main__":

    # make_liquid_sortition_plot()
    # plot_viscous_delegation_mechanism_accuracy_competence_placement()
    plot_viscous_delegation_mechanism_accuracy_random_placement()
    # plot_competency_dist_results()
    # __plot_distribution()

    # plot_network_properties_with_accuracy()
    exit()
