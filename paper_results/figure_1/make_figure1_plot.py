import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


# Write as a script first


# 0. Set up plot environment
fig, axs = plt.subplots(nrows=3, ncols=5, figsize=(12, 6))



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


def add_plot_from_path(ax, path, annealing_in_data=True):
    """
    Draw (1,1) positioned plot -- the top left one.
    :param annealing_in_data: True iff the data at the given path is an experiment that was run using annealing.
    :return:
    """

    plt.sca(ax)
    # 1.0 Load data for first subplot
    # path = "paper_results/figure_1/uniform/experiment-2021-12-13_18-48-45-250295-direct_participation_chance-delegation_mech-name=uniform-ER-small/experiment-2021-12-13_18-48-45-250295-direct_participation_chance-delegation_mech-name=uniform-ER-small.csv"
    # path = "paper_results/figure_1/uniform/experiment-2021-12-16_00-59-45-329117-direct_participation_chance-delegation_mech-name=uniform-ER-small/experiment-2021-12-16_00-59-45-329117-direct_participation_chance-delegation_mech-name=uniform-ER-small.csv"
    df = plt_util.load_results_dataframe(path)

    # Draw each individual series
    draw_single_series(df,
                       row_labels=["direct"],
                       col_values_to_include={1: ["max"]},
                       rows_to_group_by=[1],
                       x_range_row=0,
                       y_val_rows=[2])

    draw_single_series(df,
                       row_labels=["liquid better"],
                       col_values_to_include={1: ["random_better"]},
                       rows_to_group_by=[1],
                       x_range_row=0,
                       y_val_rows=[4])

    draw_single_series(df,
                       row_labels=["liquid max"],
                       col_values_to_include={1: ["max"]},
                       rows_to_group_by=[1],
                       x_range_row=0,
                       y_val_rows=[4])

    if annealing_in_data:
        draw_single_series(df,
                           row_labels=["sortition"],
                           col_values_to_include={1: ["max"]},
                           rows_to_group_by=[1],
                           x_range_row=0,
                           y_val_rows=[8])

        draw_single_series(df,
                           row_labels=["annealing (max)"],
                           col_values_to_include={1: ["max"]},
                           rows_to_group_by=[1],
                           x_range_row=0,
                           y_val_rows=[6])

        # draw_single_series(df,
        #                    row_labels=["annealing (better)"],
        #                    col_values_to_include={1: ["random_better"]},
        #                    rows_to_group_by=[1],
        #                    x_range_row=0,
        #                    y_val_rows=[6])
    else:
        draw_single_series(df,
                           row_labels=["sortition"],
                           col_values_to_include={1: ["max"]},
                           rows_to_group_by=[1],
                           x_range_row=0,
                           y_val_rows=[6])


# Draw (0, 0) plot for uniform small ER
path = "paper_results/figure_1/uniform/experiment-2021-12-16_00-59-45-329117-direct_participation_chance-delegation_mech-name=uniform-ER-small/experiment-2021-12-16_00-59-45-329117-direct_participation_chance-delegation_mech-name=uniform-ER-small.csv"
add_plot_from_path(axs[0, 0], path)

# Draw (0, 1) plot for uniform large ER
path = "paper_results/figure_1/figure_1-without_annealing/uniform/experiment-2022-01-12_08-11-12-527477-direct_participation_chance-delegation_mech-name=uniform-ER-large/experiment-2022-01-12_08-11-12-527477-direct_participation_chance-delegation_mech-name=uniform-ER-large.csv"
add_plot_from_path(axs[0, 1], path, annealing_in_data=False)

# Draw (0, 2) plot for uniform small BA
path = "paper_results/figure_1/uniform/experiment-2021-12-16_01-04-58-881074-direct_participation_chance-delegation_mech-name=uniform-BA-small/experiment-2021-12-16_01-04-58-881074-direct_participation_chance-delegation_mech-name=uniform-BA-small.csv"
add_plot_from_path(axs[0, 2], path)

# Draw (0, 3) plot for uniform large BA
path = "paper_results/figure_1/figure_1-without_annealing/uniform/experiment-2022-01-12_08-09-52-652619-direct_participation_chance-delegation_mech-name=uniform-BA-large/experiment-2022-01-12_08-09-52-652619-direct_participation_chance-delegation_mech-name=uniform-BA-large.csv"
add_plot_from_path(axs[0, 3], path, annealing_in_data=False)

# Draw (0, 4) plot for uniform FB network
path = "paper_results/figure_1/figure_1-without_annealing/uniform/experiment-2022-01-12_08-04-49-034217-direct_participation_chance-delegation_mech-name=uniform-FB-large/experiment-2022-01-12_08-04-49-034217-direct_participation_chance-delegation_mech-name=uniform-FB-large.csv"
add_plot_from_path(axs[0, 4], path, annealing_in_data=False)

###########

# Draw (1, 0) plot for gaussian small ER
path = "paper_results/figure_1/gaussian/experiment-2021-12-16_01-13-12-012162-direct_participation_chance-delegation_mech-name=gaussian-ER-small/experiment-2021-12-16_01-13-12-012162-direct_participation_chance-delegation_mech-name=gaussian-ER-small.csv"
add_plot_from_path(axs[1, 0], path)

# Draw (0, 1) plot for gaussian large ER
path = "paper_results/figure_1/figure_1-without_annealing/gaussian/experiment-2022-01-12_08-14-46-365461-direct_participation_chance-delegation_mech-name=gaussian-ER-large/experiment-2022-01-12_08-14-46-365461-direct_participation_chance-delegation_mech-name=gaussian-ER-large.csv"
add_plot_from_path(axs[1, 1], path, annealing_in_data=False)

# Draw (1, 2) plot for gaussian small BA
path = "paper_results/figure_1/gaussian/experiment-2021-12-16_01-13-00-257900-direct_participation_chance-delegation_mech-name=gaussian-BA-small/experiment-2021-12-16_01-13-00-257900-direct_participation_chance-delegation_mech-name=gaussian-BA-small.csv"
add_plot_from_path(axs[1, 2], path)

# Draw (0, 3) plot for gaussian large BA
path = "paper_results/figure_1/figure_1-without_annealing/gaussian/experiment-2022-01-12_08-13-38-347025-direct_participation_chance-delegation_mech-name=gaussian-BA-large/experiment-2022-01-12_08-13-38-347025-direct_participation_chance-delegation_mech-name=gaussian-BA-large.csv"
add_plot_from_path(axs[1, 3], path, annealing_in_data=False)

# Draw (0, 4) plot for gaussian FB network
path = "paper_results/figure_1/figure_1-without_annealing/gaussian/experiment-2022-01-12_08-06-08-762384-direct_participation_chance-delegation_mech-name=gaussian-FB-large/experiment-2022-01-12_08-06-08-762384-direct_participation_chance-delegation_mech-name=gaussian-FB-large.csv"
add_plot_from_path(axs[1, 4], path, annealing_in_data=False)

##########

# Draw (2, 0) plot for exponential small ER
path = "paper_results/figure_1/exponential/experiment-2021-12-16_01-10-24-878923-direct_participation_chance-delegation_mech-name=exponential-ER-small/experiment-2021-12-16_01-10-24-878923-direct_participation_chance-delegation_mech-name=exponential-ER-small.csv"
add_plot_from_path(axs[2, 0], path)

# Draw (1, 1) plot for exponential large ER
path = "paper_results/figure_1/figure_1-without_annealing/exponential/experiment-2022-01-12_08-15-34-693881-direct_participation_chance-delegation_mech-name=exponential-ER-large/experiment-2022-01-12_08-15-34-693881-direct_participation_chance-delegation_mech-name=exponential-ER-large.csv"
add_plot_from_path(axs[2, 1], path, annealing_in_data=False)

# Draw (2, 2) plot for exponential small BA
path = "paper_results/figure_1/exponential/experiment-2021-12-16_01-14-40-508153-direct_participation_chance-delegation_mech-name=exponential-BA-small/experiment-2021-12-16_01-14-40-508153-direct_participation_chance-delegation_mech-name=exponential-BA-small.csv"
add_plot_from_path(axs[2, 2], path)

# Draw (2, 3) plot for exponential large BA
path = "paper_results/figure_1/figure_1-without_annealing/exponential/experiment-2022-01-12_08-15-21-474345-direct_participation_chance-delegation_mech-name=exponential-BA-large/experiment-2022-01-12_08-15-21-474345-direct_participation_chance-delegation_mech-name=exponential-BA-large.csv"
add_plot_from_path(axs[2, 3], path, annealing_in_data=False)

# Draw (2, 4) plot for exponential FB network
path = "paper_results/figure_1/figure_1-without_annealing/exponential/experiment-2022-01-12_08-10-14-859929-direct_participation_chance-delegation_mech-name=exponential-FB-large/experiment-2022-01-12_08-10-14-859929-direct_participation_chance-delegation_mech-name=exponential-FB-large.csv"
add_plot_from_path(axs[2, 4], path, annealing_in_data=False)


# # Used to label the data series in the legend. Series should be sorted in ascending order so these values should
# # correspond to that same order.
# row_labels = ["direct"]
#
# # Whether or not to include bars showing standard deviation. Generally the std plots are much noisier and less
# # appealing to look at but it is good to use at times.
# use_std = False
#
# # Set to None to include all values (e.g. "random", "random_better", "max"), or filter to only the matching values
# # To filter: Map the row index to filter on to a list of acceptable values for that row. Only columns matching those
# # values will be included.
# col_values_to_include = {1: ["max"]}
#
# # List of rows, each set of unique values in a column at these rows will be grouped together to form a data series
# # e.g. you could put the index of competencies_args and delegation_mech rows in here to get one series for
# # each delegation mechanism/competency distribution pair. Then a series might be "uniform mean 0.7 with max dels"
# rows_to_group_by = [1]
# # TODO: Not entirely clear how this value can be ignored and all values are used
#
# # The single row containing the values to use on the x axis. In this method this should correspond to either the
# # guru_chance or sortition_args rows.
# x_range_row = 0
#
# # The row(s) containing the actual y values we want in the plot. Usually only a single value here but if the same
# # file has liquid accuracy and sortition accuracy you can plot them both by including both row indices.
# y_val_rows = [2]
#
# # Add the data specified above to the plot but do not yet show it.
# plt_util.plot_from_multiple_experiment_variables(df,
#                                         row_indices_to_filter=rows_to_group_by,
#                                         series_indices_to_add=y_val_rows,
#                                         row_labels=row_labels,
#                                         x_range_row=x_range_row,
#                                         col_values_to_include=col_values_to_include,
#                                         show_plot=False,
#                                         use_std=use_std)



#####################################################
#       Add all non-data elements to figure
#####################################################



# Apply some transformations to all subplots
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
        x_axis_label = "Active Participation"
        plt.xlabel(x_axis_label)
        plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

    # Last Col
    if y == 3:
        pass

# Set row annotations
rows = ["Uniform", "Gaussian", "Exponential"]

pad = 3
for ax, row in zip(axs[:,0], rows):
    ax.annotate(row, xy=(0, 0.5), xytext=(-ax.yaxis.labelpad - pad, 0),
                xycoords=ax.yaxis.label, textcoords='offset points',
                size=14, ha='right', va='center', rotation=90)

# # Set 1st row label and ticks
# plt.sca(axs[0, 0])
# y_axis_label = "group accuracy"
# plt.ylabel(y_axis_label)
# x_axis_label = "direct participation"
# plt.xlabel(x_axis_label)
#
# # Set 2nd row label
# plt.sca(axs[1, 0])
# y_axis_label = "group accuracy"
# plt.ylabel(y_axis_label)
#
# # Set 3rd row label
# plt.sca(axs[2, 0])
# y_axis_label = "group accuracy"
# plt.ylabel(y_axis_label)


# Set 1st column title
plt.sca(axs[0, 0])
plt.title("ER 100 Voters")


# Set 2nd column title
plt.sca(axs[0, 1])
plt.title("ER 1000 Voters")


# Set 3rd column title
plt.sca(axs[0, 2])
plt.title("BA 100 Voters")


# Set 4th column title
plt.sca(axs[0, 3])
plt.title("BA 1000 Voters")


# Set 4th column title
plt.sca(axs[0, 4])
plt.title("Facebook 534 Voters")



lines, labels = fig.axes[0].get_legend_handles_labels()
fig.legend(lines, labels, loc='center', bbox_to_anchor=(0.5, 0.03), ncol=5)

# axs[1, 1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), fancybox=False, shadow=False, ncol=5)

# fig.legend(loc="lower right")
# fig.legend(bbox_to_anchor=(0, 1, 1, 0), loc="lower left", mode="expand", ncol=4)


# plt.grid(visible=True, axis="y")

# fig.title("Placeholder")
fig.tight_layout()
fig.subplots_adjust(bottom=0.15)

plt.show()
