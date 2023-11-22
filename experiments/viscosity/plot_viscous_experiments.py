import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util

# Write as a script first

# 0. Set up plot environment
# fig, axs = plt.subplots(nrows=2, ncols=5, figsize=(12, 4))


def draw_single_series(df, use_std=False, row_labels=[], col_values_to_include=dict(), rows_to_group_by=[], x_range_row=0, y_val_rows=[]):
    """

    :return:
    """

    plt_util.plot_from_multiple_experiment_variables(df,
                                                     row_indices_to_filter=rows_to_group_by,
                                                     series_indices_to_add=y_val_rows,
                                                     row_labels=row_labels,
                                                     x_range_row=x_range_row,
                                                     col_values_to_include=col_values_to_include,
                                                     show_plot=False,
                                                     use_std=use_std)


def add_plot_from_path(ax, path, annealing_in_data=False):
    """
    Draw (1,1) positioned plot -- the top left one.
    :param annealing_in_data: True iff the data at the given path is an experiment that was run using annealing.
    :return:
    """

    plt.sca(ax)
    # 1.0 Load data for first subplot
    df = plt_util.load_results_dataframe(path)

    # x_range_row should point at the row containing the competency variance
    x_range_row = 11
    if not annealing_in_data:
        x_range_row = 9

    # sort rows by variance so voter_weights value is always increasing in plot as it should be
    df.sort_values(by=df.index[x_range_row], axis=1, inplace=True)

    # Draw each individual series
    draw_single_series(df,
                       row_labels=["direct"],
                       col_values_to_include={1: ["max"]},
                       rows_to_group_by=[1],
                       x_range_row=x_range_row,
                       y_val_rows=[2])

    draw_single_series(df,
                       row_labels=["liquid better"],
                       col_values_to_include={1: ["random_better"]},
                       rows_to_group_by=[1],
                       x_range_row=x_range_row,
                       y_val_rows=[4])

    draw_single_series(df,
                       row_labels=["liquid max"],
                       col_values_to_include={1: ["max"]},
                       rows_to_group_by=[1],
                       x_range_row=x_range_row,
                       y_val_rows=[4])


    if annealing_in_data:
        draw_single_series(df,
                           row_labels=["sortition"],
                           col_values_to_include={1: ["max"]},
                           rows_to_group_by=[1],
                           x_range_row=x_range_row,
                           y_val_rows=[8])

        draw_single_series(df,
                           row_labels=["annealing (max)"],
                           col_values_to_include={1: ["max"]},
                           rows_to_group_by=[1],
                           x_range_row=x_range_row,
                           y_val_rows=[6])
    else:
        draw_single_series(df,
                           row_labels=["sortition"],
                           col_values_to_include={1: ["max"]},
                           rows_to_group_by=[1],
                           x_range_row=x_range_row,
                           y_val_rows=[6])


def draw_viscous_er_plot():

    # Plot first set of series - uniform distribution
    path = "experiments/viscosity/results/experiment-2023-04-28_13-46-55-325274-competencies_args-viscosity-name=viscous_experiment-ER-uniform/experiment-2023-04-28_13-46-55-325274-competencies_args-viscosity-name=viscous_experiment-ER-uniform.csv"
    df = plt_util.load_results_dataframe(path)
    x_range_row = 1
    draw_single_series(df,
                       row_labels=["Uniform Comps - High std"],
                       col_values_to_include={0: ["(0.1, 0.9)"]},
                       rows_to_group_by=[0],
                       x_range_row=x_range_row,
                       y_val_rows=[4])
    draw_single_series(df,
                       row_labels=["Uniform Comps - Low std"],
                       col_values_to_include={0: ["(0.4, 0.6)"]},
                       rows_to_group_by=[0],
                       x_range_row=x_range_row,
                       y_val_rows=[4])

    # Plot second set of series - gaussian distribution
    path = "experiments/viscosity/results/experiment-2023-04-28_13-21-42-346784-competencies_args-viscosity-name=viscous_experiment-ER-gaussian/experiment-2023-04-28_13-21-42-346784-competencies_args-viscosity-name=viscous_experiment-ER-gaussian.csv"
    df = plt_util.load_results_dataframe(path)
    x_range_row = 1
    draw_single_series(df,
                       row_labels=["Gaussian Comps - High std"],
                       col_values_to_include={0: ["(0, 1, 0.5, 0.4)"]},
                       rows_to_group_by=[0],
                       x_range_row=x_range_row,
                       y_val_rows=[4])
    draw_single_series(df,
                       row_labels=["Gaussian Comps - Low std"],
                       col_values_to_include={0: ["(0, 1, 0.5, 0.1)"]},
                       rows_to_group_by=[0],
                       x_range_row=x_range_row,
                       y_val_rows=[4])

    # # Plot final series - exponential distribution
    # path = "experiments/viscosity/results/experiment-2023-04-28_14-13-52-285940-viscosity-name=viscous_experiment-ER-exponential/experiment-2023-04-28_14-13-52-285940-viscosity-name=viscous_experiment-ER-exponential.csv"
    # df = plt_util.load_results_dataframe(path)
    # x_range_row = 1
    # draw_single_series(df,
    #                    row_labels=["Exponential Comps"],
    #                    col_values_to_include=None,
    #                    rows_to_group_by=[0],
    #                    x_range_row=x_range_row,
    #                    y_val_rows=[3])


    plt.xlabel("Viscosity")
    plt.ylabel("Group Accuracy")
    plt.ylim((0, 1))

    plt.title("Random Better Accuracy")

    plt.legend()
    plt.show()


draw_viscous_er_plot()


