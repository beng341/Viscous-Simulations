import matplotlib.pyplot as plt
import pandas as pd
import ast
import itertools
import utils.file_utils as fu
import os
import configparser

def load_results_dataframe(path):
    """
    Load a csv file output from running an experiment and return as a DataFrame
    :param path:
    :return:
    """
    df = pd.read_csv(path, index_col=0, header=None)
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
                    for row_idx, good_row_vals in col_values_to_include.items():
                        if df.iloc[row_idx, col_idx] in good_row_vals:
                            matching_column_indices.append(col_idx)
                else:
                    # include all values in matching columns
                    matching_column_indices.append(col_idx)

        if len(matching_column_indices) > 0:
            filtered_df = df.iloc[:, matching_column_indices]
            filtered_dfs.append(filtered_df)

    return filtered_dfs


def filter_df_to_match_values(df, row_indices_to_filter_on, row_values_to_match):
    """
    Filter dataframe by removing columns unless all indicated rows in a column match the indicated values
    :param df:
    :param row_indices_to_filter_on: List of row indices
    :param row_values_to_match: List with one value per row index containing a value the column must have in that row to be kept
    :return:
    """
    # filtered_dfs = []

    matching_column_indices = []
    for col_idx in range(0, len(df.columns)):
        selection = df.iloc[row_indices_to_filter_on, col_idx].tolist()
        if selection == row_values_to_match:
            matching_column_indices.append(col_idx)

    filtered_df = df.iloc[:, matching_column_indices]
    # filtered_dfs.append(filtered_df)
    return filtered_df


def  plot_from_multiple_experiment_variables(df, row_indices_to_filter, series_indices_to_add, row_labels, x_range_row, col_values_to_include=None, use_std=True, show_plot=False):
    """

    :param df:
    :return:
    """
    # Filter on the specified rows so we get a df for each set of columns corresponding to each unique set of values
    # in the rows. Then each df should correspond to one or more rows in a final graph
    # row_indices_to_filter = [0, 1]

    # r0 = df.iloc[0].unique()
    # r1 = df.iloc[1].tolist()
    #
    # r0 = set(r0)
    #
    # single_elem = [r0[0], r0[1]]
    # single_set = set(single_elem)
    print("In middle of updating this code, don't expect it to work right now.")

    # filter_rows = [list(set(df.iloc[row_idx].tolist())) for row_idx in row_indices_to_filter]
    # filter_rows = [sorted(filtered_row) for filtered_row in filter_rows]
    # filter_rows.sort()  # sort so we have a predictable order (assuming we know the values in the row)
    #
    # # get each combination of the unique values in the rows we are filtering on
    # row_values_to_match = list(itertools.product(*filter_rows))
    #
    # for idx, filter_values in enumerate(row_values_to_match):
    #
    #     matching_column_indices = []
    #
    #     for col_idx in range(0, len(df.columns)):
    #         selection = df.iloc[row_indices_to_filter, col_idx]
    #         if selection == filter_values:
    #             matching_column_indices.append(col_idx)
    #
    #     filtered_df = df.iloc[:, matching_column_indices]
    filtered_dfs = separate_dfs_for_unique_col_values(df, row_indices_to_filter, col_values_to_include=col_values_to_include)

    for idx, filtered_df in enumerate(filtered_dfs):

        plot_rows(filtered_df, series_indices=series_indices_to_add, row_labels=[row_labels[idx]], x_range_row=x_range_row, use_std=use_std)

    if show_plot:
        plt.show()


def plot_rows(df, series_indices, row_labels, x_range_row, use_std=True):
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
    # these values are used for setting the x coordinates, will need to be done manually for each different experiment
    first_row = df.iloc[x_range_row].tolist()
    first_row = [ast.literal_eval(item) for item in first_row]

    x_values = first_row

    #########
    ### Graph generation starts here
    #########

    series = [df.iloc[idx].astype(float).tolist() for idx in series_indices]

    if use_std:
        std_rows = [df.iloc[idx+1].astype(float).tolist() for idx in series_indices]

    for idx, series in enumerate(series):

        if x_values is None:
            x_values = range(len(series))

        if use_std:
            plt.errorbar(x_values, series, yerr=std_rows[idx], elinewidth=1, label=row_labels[idx])
        else:
            plt.plot(x_values, series, label=row_labels[idx])


def make_liquid_sortition_plot():
    """
    Load in the relevant result files and make a plot comparing accuracy from liquid democracy with accuracy from
    sortition with the same fraction of voters working directly in each case
    :return:
    """

    use_std = False
    # 1. add liquid democracy results to the plot
    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path)
    row_labels = ["max",
                  "random (liquid)",
                  "random_better"]

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0],
                                            series_indices_to_add=[2],
                                            row_labels=row_labels,
                                            x_range_row=1,
                                            show_plot=False,
                                            use_std=use_std)

    # 2. Add sortition results to the plot
    path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance.csv"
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

    plt.title("Sortition vs Liquid Democracy on ER Network")
    plt.tight_layout()

    plt.show()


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
    path = "results/sampled_dist_on_3437/experiment-2021-10-04_14-21-05-467048-competencies_args-sortition_amount-sortition_method-name=sampled-sortition-exponential/experiment-2021-10-04_14-21-05-467048-competencies_args-sortition_amount-sortition_method-name=sampled-sortition-exponential.csv"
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
    # # path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance.csv"
    # # ER network
    # path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-55-42-sortition_amount-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_15-55-42-sortition_amount-sortition_method-name=liquid_participation_chance.csv"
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
    path = "results/sampled_dist_on_3437/experiment-2021-10-04_14-16-40-453657-competencies_args-sortition_amount-sortition_method-name=sampled-sortition-gaussian/experiment-2021-10-04_14-16-40-453657-competencies_args-sortition_amount-sortition_method-name=sampled-sortition-gaussian.csv"
    df = load_results_dataframe(path)

    # Used to label the data series in the legend. Series should be sorted in ascending order so these values should
    # correspond to that same order.
    row_labels = ["gaussian, mean = 0.10",
                  "gaussian, mean = 0.20",
                  "gaussian, mean = 0.30",
                  "gaussian, mean = 0.40",
                  "gaussian, mean = 0.50",
                  "gaussian, mean = 0.60",
                  "gaussian, mean = 0.70"]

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

    # The single row containing the values to use on the x axis. In this method this should correspond to either the
    # guru_chance or sortition_amount rows.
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

    y_axis_label = "group accuracy"       # probably just depends on the experiment
    x_axis_label = "fraction of voters participating directly"
    y_range = (0, 1)

    plt.ylim(y_range)
    plt.legend(loc="lower right")

    plt.xlabel(x_axis_label)
    plt.ylabel(y_axis_label)

    plt.grid(visible=True, axis="y")

    plt.title("Group accuracy as voter competency changes; So with random voters")
    plt.tight_layout()

    plt.show()


def __prepare_network_plotting_data(network_statistics_path, results_folder, row_indices_to_filter_on, row_values_to_match):
    # network_statistics_path = "data/sampled/athletes-tiny-copy/athletes-100-nodes-sampled_network_statistics.csv"
    network_statistics_df = pd.read_csv(network_statistics_path, index_col=0)

    # results_folder = "results/test_folder_all"
    result_paths = fu.file_paths_in_folder(results_folder, extension=".csv", recursive=True)

    # load configparsers for each result so we can identify which network it used
    config_paths = fu.file_paths_in_folder(results_folder, extension=".txt", recursive=True)
    cparsers = [configparser.ConfigParser() for _ in config_paths]
    [cparsers[i].read(config_paths[i]) for i in range(len(config_paths))]

    print(cparsers[0].sections())

    network_names = [ast.literal_eval(cp.get("election", "network_path")) for cp in cparsers]

    # filter out the config file in the base experiment directory
    # super hardcoded and very badly done
    if ast.literal_eval(cparsers[0].get("election", "network_type")) == "folder_all":
        cparsers = cparsers[1:]
        network_names = network_names[1:]
    print(cparsers[0].get("election", "network_type"))
    network_indices = [int(name.split("-")[-3]) for name in network_names]

    result_dfs = [load_results_dataframe(r_path) for r_path in result_paths]

    all_filtered_dfs = [filter_df_to_match_values(df, row_indices_to_filter_on, row_values_to_match) for df in
                        result_dfs]

    # sort all_filtered_dfs to be in order by network_indices
    l = sorted([(all_filtered_dfs[idx], network_indices[idx]) for idx in range(len(network_indices))],
               key=lambda x: x[1])
    all_filtered_dfs = [l[idx][0] for idx in range(len(l))]

    # sort network statistics to ensure same ordering as filtered dfs
    network_statistics_df.sort_index(ascending=True, inplace=True)

    return network_statistics_df, all_filtered_dfs


def plot_network_properties_and_accuracy(network_statistics_df, all_filtered_dfs, network_statistic, series_labels):
    """
    Plot the desired network metric against
    :return:
    """

    # network_statistics_path = "data/sampled/athletes-tiny-copy/athletes-100-nodes-sampled_network_statistics.csv"
    # network_statistics_df = pd.read_csv(network_statistics_path, index_col=0)
    #
    # results_folder = "results/test_folder_all"
    # result_paths = fu.file_paths_in_folder(results_folder, extension=".csv", recursive=True)
    #
    # # load configparsers for each result so we can identify which network it used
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
    # if ast.literal_eval(cparsers[0].get("election", "network_type")) == "folder_all":
    #     cparsers = cparsers[1:]
    #     network_names = network_names[1:]
    # print(cparsers[0].get("election", "network_type"))
    # network_indices = [int(name.split("-")[-3]) for name in network_names]
    #
    # result_dfs = [load_results_dataframe(r_path) for r_path in result_paths]
    #
    # all_filtered_dfs = [filter_df_to_match_values(df, row_indices_to_filter_on, row_values_to_match) for df in result_dfs]
    #
    # # sort all_filtered_dfs to be in order by network_indices
    # l = sorted([(all_filtered_dfs[idx], network_indices[idx]) for idx in range(len(network_indices))], key=lambda x: x[1])
    # all_filtered_dfs = [l[idx][0] for idx in range(len(l))]
    #
    # # sort network statistics to ensure same ordering as filtered dfs
    # network_statistics_df.sort_index(ascending=True, inplace=True)


    #########
    # now we have network_statistics_df and all_filtered_dfs sorted and ready to pull data from for plotting
    #########

    # choose a network statistic for the x-axis
    x_vals = network_statistics_df[network_statistic]
    x_vals = x_vals.tolist()

    # choose a value to use for series which determines what dfs to get data from
    data_row = 2
    y_vals = [[float(df.iloc[data_row, i]) for df in all_filtered_dfs] for i in range(len(all_filtered_dfs[0].columns))]

    for idx, series in enumerate(y_vals):
        plt.plot(x_vals, y_vals[idx], marker=".", linestyle="None", label=series_labels[idx])

    plt.ylim((0, 1))

    plt.xlabel(network_statistic)
    plt.ylabel("group accuracy")

    plt.legend()
    plt.tight_layout()
    plt.show()

    print(network_statistics_df)
    # print(result_paths)


if __name__ == "__main__":

    # filter_indices = [0]
    # filter_values = ["max"]
    # labels = ["0.10 guru chance", "0.90 guru chance"]
    # network_statistic = "neighbour_degree"
    #
    # network_statistics_df, all_filtered_dfs = __prepare_network_plotting_data(network_statistics_path="data/sampled/athletes/tiny/athletes-100-nodes-sampled_network_statistics.csv",
    #                                                                           results_folder="results/test_folder_all",
    #                                                                           row_indices_to_filter_on=[0],
    #                                                                           row_values_to_match=["max"])
    #
    # plot_network_properties_and_accuracy(network_statistics_df,
    #                                      all_filtered_dfs,
    #                                      network_statistic=network_statistic,
    #                                      series_labels=labels)
    plot_competency_dist_results()
    exit()

    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path=path)

    plot_from_multiple_experiment_variables(df)

    # plot_rows(df)

    row = df.loc[["direct_acc", "direct_acc_std"]]
