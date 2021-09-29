import matplotlib.pyplot as plt
import pandas as pd
import ast
import itertools

def load_results_dataframe(path):
    """
    Load a csv file output from running an experiment and return as a DataFrame
    :param path:
    :return:
    """
    df = pd.read_csv(path, index_col=0, header=None)
    return df


def plot_from_multiple_experiment_variables(df, row_indices_to_filter, row_indices_to_add, row_labels, x_range_row, use_std=True, show_plot=False):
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

    filter_rows = [list(set(df.iloc[row_idx].tolist())) for row_idx in row_indices_to_filter]
    filter_rows = [sorted(filtered_row) for filtered_row in filter_rows]
    filter_rows.sort()  # sort so we have a predictable order (assuming we know the values in the row)

    # get each combination of the unique values in the rows we are filtering on
    row_values_to_match = list(itertools.product(*filter_rows))

    for idx, filter_values in enumerate(row_values_to_match):

        matching_column_indices = []

        for col_idx in range(0, len(df.columns)):
            selection = df.iloc[row_indices_to_filter, col_idx]
            if selection == filter_values:
                matching_column_indices.append(col_idx)

        filtered_df = df.iloc[:, matching_column_indices]

        plot_rows(filtered_df, row_indices=row_indices_to_add, row_labels=[row_labels[idx]], x_range_row=x_range_row, use_std=use_std)

    if show_plot:
        plt.show()


def plot_rows(df, row_indices, row_labels, x_range_row, use_std=True):
    """
    Plot one or more rows from the given dataframe.
    :param df:
    :param row_indices: Index of the row being added to plot.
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

    rows = [df.iloc[idx].astype(float).tolist() for idx in row_indices]

    if use_std:
        std_rows = [df.iloc[idx+1].astype(float).tolist() for idx in row_indices]

    for idx, row in enumerate(rows):

        if x_values is None:
            x_values = range(len(row))

        if use_std:
            plt.errorbar(x_values, row, yerr=std_rows[idx], elinewidth=1, label=row_labels[idx])
        else:
            plt.plot(x_values, row, label=row_labels[idx])


def make_liquid_sortition_plot():
    """
    Load in the relevant result files and make a plot comparing accuracy from liquid democracy with accuracy from
    sortition with the same fraction of voters working directly in each case
    :return:
    """

    use_std = False
    # 1. add liquid democracy results to the plot
    # facebook network
    # path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    # ER network
    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path)
    row_labels = ["max",
                  "random (liquid)",
                  "random_better"]

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=0,
                                            row_indices_to_add=[2],
                                            row_labels=row_labels,
                                            x_range_row=1,
                                            show_plot=False,
                                            use_std=use_std)


    # 2. Add sortition results to the plot
    # facebook network
    # path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance.csv"
    # ER network
    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-55-42-sortition_amount-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_15-55-42-sortition_amount-sortition_method-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path)
    row_labels = ["most accurate",
                  "random (sortition)"]

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=1,
                                            row_indices_to_add=[2],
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

    :return:
    """

    use_std = False
    # 1. add liquid democracy results to the plot
    # facebook network
    # path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_17-30-57-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    # ER network
    path = "results/sampled_dist_on_3437/experiment-2021-09-28_02-07-24-competencies_args-delegation_mech-guru_chance-name=sampled-liquid-gaussian/experiment-2021-09-28_02-07-24-competencies_args-delegation_mech-guru_chance-name=sampled-liquid-gaussian.csv"
    df = load_results_dataframe(path)
    row_labels = ["max",
                  "random (liquid)",
                  "random_better"]

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=[0,1],
                                            row_indices_to_add=[2],
                                            row_labels=row_labels,
                                            x_range_row=1,
                                            show_plot=False,
                                            use_std=use_std)


    # 2. Add sortition results to the plot
    # facebook network
    # path = "/Users/ben/PycharmProjects/Liquid-Simulations/paper_results/liquid_vs_sortition/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_17-29-28-sortition_amount-sortition_method-name=liquid_participation_chance.csv"
    # ER network
    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-55-42-sortition_amount-sortition_method-name=liquid_participation_chance/experiment-2021-09-21_15-55-42-sortition_amount-sortition_method-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path)
    row_labels = ["most accurate",
                  "random (sortition)"]

    plot_from_multiple_experiment_variables(df,
                                            row_indices_to_filter=1,
                                            row_indices_to_add=[2],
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

if __name__ == "__main__":

    make_liquid_plot_many_dist_parameters()
    exit()

    path = "paper_results/liquid_vs_sortition/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance/experiment-2021-09-21_15-54-11-delegation_mech-guru_chance-name=liquid_participation_chance.csv"
    df = load_results_dataframe(path=path)

    plot_from_multiple_experiment_variables(df)

    # plot_rows(df)

    row = df.loc[["direct_acc", "direct_acc_std"]]
