import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


# Write as a script first


# 0. Set up plot environment
fig, axs = plt.subplots(nrows=2, ncols=3, figsize=(12, 6))
ax2s = []

def draw_single_series(df, use_std=False, row_labels=[], col_values_to_include=dict(), rows_to_group_by=[], x_range_row=0, y_val_rows=[], params=None):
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
                                                     use_std=use_std,
                                                     params=params)


def add_plot_from_path(ax, path, include_accuracy=True):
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

    # # Draw each individual series
    # draw_single_series(df,
    #                    row_labels=["Direct"],
    #                    col_values_to_include={1: ["max"]},
    #                    rows_to_group_by=[1],
    #                    x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
    #                    y_val_rows=[2])
    rc_param_dict = {
        "lines.marker": ".",
        "lines.linewidth": "1",
        # "alpha": 1
    }

    draw_single_series(df,
                       row_labels=["Random Better"],
                       col_values_to_include={1: ["random_better"]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[6],
                       params=rc_param_dict)

    draw_single_series(df,
                       row_labels=["Max"],
                       col_values_to_include={1: ["max"]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[6],
                       params=rc_param_dict)

    draw_single_series(df,
                       row_labels=["Proportional Better"],
                       col_values_to_include={1: ["proportional_better"]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[6],
                       params=rc_param_dict)

    draw_single_series(df,
                       row_labels=["Proportional Weighted"],
                       col_values_to_include={1: ["proportional_weighted"]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[6],
                       params=rc_param_dict)

    if include_accuracy:
        ax2 = ax2s[-1]
        plt.sca(ax2)
        rc_param_dict = {
            "lines.marker": "None",
            "lines.linewidth": "0.4",
            # "alpha": 0.1
        }

        draw_single_series(df,
                           row_labels=["Random Better"],
                           col_values_to_include={1: ["random_better"]},
                           rows_to_group_by=[1],
                           x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                           y_val_rows=[4],
                           params=rc_param_dict)

        draw_single_series(df,
                           row_labels=["Max"],
                           col_values_to_include={1: ["max"]},
                           rows_to_group_by=[1],
                           x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                           y_val_rows=[4],
                           params=rc_param_dict)

        draw_single_series(df,
                           row_labels=["Proportional Better"],
                           col_values_to_include={1: ["proportional_better"]},
                           rows_to_group_by=[1],
                           x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                           y_val_rows=[4],
                           params=rc_param_dict)

        draw_single_series(df,
                           row_labels=["Proportional Weighted"],
                           col_values_to_include={1: ["proportional_weighted"]},
                           rows_to_group_by=[1],
                           x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                           y_val_rows=[4],
                           params=rc_param_dict)


# Draw (0, 0) plot for uniform ER
path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform.csv"
ax2s.append(axs[0, 0].twinx())
add_plot_from_path(axs[0, 0], path)

# Draw (0, 1) plot for gaussian ER
path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform.csv"
ax2s.append(axs[0, 1].twinx())
add_plot_from_path(axs[0, 1], path)
#
# Draw (0, 2) plot for exponential ER
path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-23-13-231811-competencies_args-delegation_mech-name=ER_exponential/experiment-2023-10-12_15-23-13-231811-competencies_args-delegation_mech-name=ER_exponential.csv"
ax2s.append(axs[0, 2].twinx())
add_plot_from_path(axs[0, 2], path)

# Draw (1, 0) plot for uniform BA
path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_12-37-32-519637-competencies_args-delegation_mech-name=BA_uniform/experiment-2023-10-12_12-37-32-519637-competencies_args-delegation_mech-name=BA_uniform.csv"
ax2s.append(axs[1, 0].twinx())
add_plot_from_path(axs[1, 0], path)

# Draw (1, 1) plot for gaussian BA
path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_12-39-01-005404-competencies_args-delegation_mech-name=BA_gaussian/experiment-2023-10-12_12-39-01-005404-competencies_args-delegation_mech-name=BA_gaussian.csv"
ax2s.append(axs[1, 1].twinx())
add_plot_from_path(axs[1, 1], path)

# Draw (1, 2) plot for exponential BA
path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_14-21-09-546160-competencies_args-delegation_mech-name=BA_exponential/experiment-2023-10-12_14-21-09-546160-competencies_args-delegation_mech-name=BA_exponential.csv"
ax2s.append(axs[1, 2].twinx())
add_plot_from_path(axs[1, 2], path)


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
        # y_axis_label = "opt_alpha"
        y_axis_label = "% alpha != 1"
        plt.ylabel(y_axis_label)
        plt.yticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])


    # Last Row
    if x == 1:
        x_axis_label = "Competence Mean"
        plt.xlabel(x_axis_label)
        plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

    # Last Col
    if y == 2:
        if x == 0:
            ax2s[2].set_ylabel("Group Accuracy")
        if x == 1:
            ax2s[5].set_ylabel("Group Accuracy")

# Set row annotations
rows = ["ER Networks", "BA Networks"]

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
plt.title("Uniform")


# Set 2nd column title
plt.sca(axs[0, 1])
plt.title("Gaussian")


# Set 3rd column title
plt.sca(axs[0, 2])
plt.title("Exponential")

for a in fig.axes:
    print(f"# lines: {len(a.lines)}")

lines, labels = fig.axes[4].get_legend_handles_labels()
print(labels)
fig.legend(lines, labels, loc='center', bbox_to_anchor=(0.5, 0.03), ncol=5)

# axs[1, 1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), fancybox=False, shadow=False, ncol=5)

# fig.legend(loc="lower right")
# fig.legend(bbox_to_anchor=(0, 1, 1, 0), loc="lower left", mode="expand", ncol=4)

# plt.grid(visible=True, axis="y")

# fig.title("Placeholder")
fig.tight_layout()
fig.subplots_adjust(bottom=0.15)

plt.show()
