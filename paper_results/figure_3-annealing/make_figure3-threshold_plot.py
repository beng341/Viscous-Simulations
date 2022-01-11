import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


# Write as a script first


# 0. Set up plot environment
fig, axs = plt.subplots(nrows=1, ncols=4, figsize=(12, 4))
ax2s = []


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
    ax2s.append(ax2)
    ax2.plot(current_time, best_difference, label="weight difference", color="tab:orange", linewidth=1)


# Draw plot 0 for annealing on BA network
path = "paper_results/figure_3-annealing/threshold-test/threshold_prob_100-nodes_gau_FA.csv"
add_plot_from_path(axs[0], path, label="Gaussian p=0.01")

# Draw plot 0 for annealing on complete network
path = "paper_results/figure_3-annealing/threshold-test/under-threshold_prob_100-nodes_gau_FA.csv"
add_plot_from_path(axs[1], path, label="Gaussian p=0.001")

# Draw plot 0 for annealing on ER network
path = "paper_results/figure_3-annealing/threshold-test/threshold_prob_100-nodes_uni_FA.csv"
add_plot_from_path(axs[2], path, label="Uniform p=0.01")

# Draw plot 0 for annealing on complete network
path = "paper_results/figure_3-annealing/threshold-test/under-threshold_prob_100-nodes_uni_FA.csv"
add_plot_from_path(axs[3], path, label="Uniform p=0.001")



#####################################################
#       Add all non-data elements to figure
#####################################################


# Apply some transformations to all subplots
y_range = (0.5, 1)
y2_range = (0, 2000)
for idx, ax in enumerate(axs):
    plt.sca(ax)
    ax.set_ylim(y_range)
    ax.grid(visible=True, axis="y", alpha=0.6)

    # ax.set_xscale('log')
    # ax.set_yscale('log')
    # ax.yaxis.set_minor_formatter(plt.ScalarFormatter())
    # ax.yaxis.set_major_formatter(plt.ScalarFormatter())
    # ax.ticklabel_format(useOffset=False, axis="y")
    # ax.ticklabel_format(style='plain', axis="y")
    # ax.set_xticklabels([])
    # ax.set_yticklabels([])

    ax2s[idx].set_ylim(y2_range)
    if idx < 2:
        ax2s[idx].set_yticklabels([])

    # First Col
    if idx == 0:
        y_axis_label = "Annealing Accuracy"
        plt.ylabel(y_axis_label)

    # Last Col
    if idx == 3:
        ax.yaxis.set_label_position("right")
        y_axis_label = "Optimal L2 Distance"
        plt.ylabel(y_axis_label, labelpad=40)


# Set 1st column title
plt.sca(axs[0])
plt.title("Gaussian p=0.01")


# Set 2nd column title
plt.sca(axs[1])
plt.title("Gaussian p=0.001")


# Set 3rd column title
plt.sca(axs[2])
plt.title("Uniform p=0.01")


# Set 3rd column title
plt.sca(axs[3])
plt.title("Uniform p=0.001")



custom_lines = [plt.Line2D([0], [0], color="tab:blue", lw=1),
                plt.Line2D([0], [0], color="tab:orange", lw=1)]
labels = ["Annealing Accuracy", "L2 Distance"]
fig.legend(custom_lines, labels, loc='center', bbox_to_anchor=(0.5, 0.04), ncol=2)



fig.tight_layout()
fig.subplots_adjust(bottom=0.15)

plt.show()
