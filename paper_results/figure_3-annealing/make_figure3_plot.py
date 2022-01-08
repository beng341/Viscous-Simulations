import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


# Write as a script first


# 0. Set up plot environment
fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(12, 4))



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


def add_plot_from_path(ax, path, label):
    """
    Draw (1,1) positioned plot -- the top left one.
    :return:
    """

    plt.sca(ax)
    # 1.0 Load data for first subplot
    df = plt_util.load_results_dataframe(path)

    df2 = df.loc["current_time-avg"]
    current_time = list(df2)
    df2 = df.loc["best_accuracy-avg"]
    best_accuracy = list(df2)
    df2 = df.loc["best_l2_difference-avg"]
    best_difference = list(df2)

    # Draw first line -- accuracy over time
    ax.plot(current_time, best_accuracy, label="accuracy", color="tab:blue", linewidth=1)

    # Draw first line -- l2 difference from "optimal weight distribution" over time
    ax2 = plt.twinx()
    ax2.plot(current_time, best_difference, label="weight difference", color="tab:orange", linewidth=1)


# Draw plot 0 for annealing on BA network
path = "paper_results/figure_3-annealing/Small-gau-100-nodes/BA_small_gau_forest_annealing.csv"
add_plot_from_path(axs[0], path, label="BA Network")

# Draw plot 0 for annealing on ER network
path = "paper_results/figure_3-annealing/Small-gau-100-nodes/ER_small_annealing_experiment.csv"
add_plot_from_path(axs[1], path, label="ER Network")

# Draw plot 0 for annealing on complete network
path = "paper_results/figure_3-annealing/Small-gau-100-nodes/complete_small_annealing_experiment.csv"
add_plot_from_path(axs[2], path, label="Complete Network")



#####################################################
#       Add all non-data elements to figure
#####################################################


# Apply some transformations to all subplots
y_range = (0.5, 1)
for idx, ax in enumerate(axs):
    plt.sca(ax)
    ax.set_ylim(y_range)
    # ax.set_yscale('log')
    # ax.yaxis.set_minor_formatter(plt.ScalarFormatter())
    # ax.yaxis.set_major_formatter(plt.ScalarFormatter())
    ax.grid(visible=True, axis="y", alpha=0.6)

    # ax.ticklabel_format(useOffset=False, axis="y")
    # ax.ticklabel_format(style='plain', axis="y")
    # ax.set_xticklabels([])
    # ax.set_yticklabels([])

    # First Col
    if idx == 0:
        y_axis_label = "annealing accuracy"
        plt.ylabel(y_axis_label)
    #
    # # First Col
    # if y == 0:
    #     y_axis_label = "group accuracy"
    #     plt.ylabel(y_axis_label)
    #     plt.yticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])
    #
    # # Last Row
    # if x == 1:
    #     x_axis_label = "competency variance"
    #     plt.xlabel(x_axis_label)
    #     # plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])
    #
    # Last Col
    if idx == 2:
        ax.yaxis.set_label_position("right")
        y_axis_label = "optimal l2 difference"
        plt.ylabel(y_axis_label, labelpad=40)

# # Set row annotations
# rows = ["Uniform", "Gaussian"]
#
# pad = 3
# for ax, row in zip(axs[:,0], rows):
#     ax.annotate(row, xy=(0, 0.5), xytext=(-ax.yaxis.labelpad - pad, 0),
#                 xycoords=ax.yaxis.label, textcoords='offset points',
#                 size=14, ha='right', va='center', rotation=90)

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
plt.sca(axs[0])
plt.title("BA Network")


# Set 2nd column title
plt.sca(axs[1])
plt.title("ER Network")


# Set 3rd column title
plt.sca(axs[2])
plt.title("Complete Network")

# lines, labels = fig.axes[0].get_legend_handles_labels()
# # fig.legend(lines, labels, loc='center', bbox_to_anchor=(0.5, 0.03), ncol=2)
# fig.legend(lines, labels)

custom_lines = [plt.Line2D([0], [0], color="tab:blue", lw=1),
                plt.Line2D([0], [0], color="tab:orange", lw=1)]
labels = ["annealing accuracy", "l2 distance"]
fig.legend(custom_lines, labels, loc='center', bbox_to_anchor=(0.5, 0.04), ncol=2)

# axs[1, 1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), fancybox=False, shadow=False, ncol=5)

# fig.legend(loc="lower right")
# fig.legend(bbox_to_anchor=(0, 1, 1, 0), loc="lower left", mode="expand", ncol=4)


# plt.grid(visible=True, axis="y")

# fig.title("Placeholder")
fig.tight_layout()
fig.subplots_adjust(bottom=0.15)

plt.show()
