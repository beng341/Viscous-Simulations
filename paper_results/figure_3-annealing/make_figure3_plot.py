import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


# Write as a script first


# 0. Set up plot environment
fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(12, 3))
ax2s = []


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
y2_range = (0, 3500)
for idx, ax in enumerate(axs):
    plt.sca(ax)
    ax.set_ylim(y_range)
    ax.grid(visible=True, axis="y", alpha=0.6)

    ax.set_xscale('log')
    # ax.set_yscale('log')
    # ax.yaxis.set_minor_formatter(plt.ScalarFormatter())
    # ax.yaxis.set_major_formatter(plt.ScalarFormatter())
    # ax.ticklabel_format(useOffset=False, axis="y")
    # ax.ticklabel_format(style='plain', axis="y")
    # ax.set_xticklabels([])
    # ax.set_yticklabels([])
    x_axis_label = "Annealing Steps"
    plt.xlabel(x_axis_label)

    ax2s[idx].set_ylim(y2_range)
    if idx < 2:
        ax2s[idx].set_yticklabels([])

    # First Col
    if idx == 0:
        y_axis_label = "Annealing Accuracy"
        plt.ylabel(y_axis_label)

    # Last Col
    if idx == 2:
        ax.yaxis.set_label_position("right")
        y_axis_label = "Optimal L2 Distance"
        plt.ylabel(y_axis_label, labelpad=40)


# Set 1st column title
plt.sca(axs[0])
plt.title("BA Network")


# Set 2nd column title
plt.sca(axs[1])
plt.title("ER Network")


# Set 3rd column title
plt.sca(axs[2])
plt.title("Complete Network")



custom_lines = [plt.Line2D([0], [0], color="tab:blue", lw=1),
                plt.Line2D([0], [0], color="tab:orange", lw=1)]
labels = ["Annealing Accuracy", "L2 Distance"]
fig.legend(custom_lines, labels, loc='center', bbox_to_anchor=(0.5, 0.05), ncol=2)



fig.tight_layout()
fig.subplots_adjust(bottom=0.26)

plt.show()
