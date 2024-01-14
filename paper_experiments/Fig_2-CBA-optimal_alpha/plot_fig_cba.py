import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


# Write as a script first


# 0. Set up plot environment
# plt.figure(figsize=(6.4, 3.1))
fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(12, 2.7))
# fig, axs = plt.subplots(nrows=2, ncols=1, figsize=(6.4, 6.2))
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


def add_plots_from_paths(ax, path_dict, attachment_params, show_opt_alpha, rc_params={}):
    """

    :param ax: Axis to draw upon
    :param path_dict: Should have a path for each key in: uniform, gaussian, exponential
    :param attachment_params: string corresponding to values in the data. One attachment factor per graph.
    :return:
    """
    plt.sca(ax)
    # 1.0 Load data for first subplot
    uniform_df = plt_util.load_results_dataframe(path_dict["uniform"])
    gaussian_df = plt_util.load_results_dataframe(path_dict["gaussian"])
    exponential_df = plt_util.load_results_dataframe(path_dict["exponential"])
    # df = plt_util.load_results_dataframe(path)

    if show_opt_alpha:
        y_val_row = 6   # optimal_alpha
    else:
        y_val_row = 7  # opt_alpha<1
    rc_param_dict = {
        "lines.marker": ".",
        "lines.linewidth": "1",
        # "alpha": 1
    }
    rc_param_dict.update(rc_params)

    draw_single_series(uniform_df,
                       row_labels=["Uniform"],
                       col_values_to_include={1: [attachment_params]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[y_val_row],
                       params=rc_param_dict)

    draw_single_series(gaussian_df,
                       row_labels=["Gaussian"],
                       col_values_to_include={1: [attachment_params]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[y_val_row],
                       params=rc_param_dict)

    draw_single_series(exponential_df,
                       row_labels=["Exponential"],
                       col_values_to_include={1: [attachment_params]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[y_val_row],
                       params=rc_param_dict)




show_opt_alpha = True
paths_dict = {
    "uniform": "paper_experiments/Fig_2-CBA-optimal_alpha/experiment-2023-11-09_13-46-59-847998-competencies_args-delegation_graph_args-name=CBA_uniform/experiment-2023-11-09_13-46-59-847998-competencies_args-delegation_graph_args-name=CBA_uniform.csv",
    "gaussian": "paper_experiments/Fig_2-CBA-optimal_alpha/experiment-2023-11-09_13-47-01-068563-competencies_args-delegation_graph_args-name=CBA_gaussian/experiment-2023-11-09_13-47-01-068563-competencies_args-delegation_graph_args-name=CBA_gaussian.csv",
    "exponential": "paper_experiments/Fig_2-CBA-optimal_alpha/experiment-2023-11-09_13-47-48-776655-competencies_args-delegation_graph_args-name=CBA_exponential/experiment-2023-11-09_13-47-48-776655-competencies_args-delegation_graph_args-name=CBA_exponential.csv"
}
# add_plots_from_paths(axs[0], paths_dict, attachment_params="(0.2, -1.0)", show_opt_alpha=show_opt_alpha)
# add_plots_from_paths(axs[1], paths_dict, attachment_params="(0.2, 0.0)", show_opt_alpha=show_opt_alpha)
# add_plots_from_paths(axs[2], paths_dict, attachment_params="(0.2, 1.0)", show_opt_alpha=show_opt_alpha)

# add_plots_from_paths(axs[0], paths_dict, attachment_params="(0.2, -1.0)", show_opt_alpha=show_opt_alpha)
# add_plots_from_paths(axs[1], paths_dict, attachment_params="(0.2, 0.0)", show_opt_alpha=show_opt_alpha)
add_plots_from_paths(axs[0], paths_dict, attachment_params="(0.2, 1.0)", show_opt_alpha=show_opt_alpha)

# ax2 = axs[0].twinx()
# add_plots_from_paths(ax2, paths_dict, attachment_params="(0.2, 1.0)", show_opt_alpha=not show_opt_alpha, rc_params={"lines.linestyle": "--"})
add_plots_from_paths(axs[1], paths_dict, attachment_params="(0.2, 1.0)", show_opt_alpha=not show_opt_alpha)

# ax2.set_ylabel("Frequency $\\alpha^*$ < 1 (dashed)")
# plt.delaxes(axs[1])

#####################################################
#       Add all non-data elements to figure
#####################################################

# Apply some transformations to all subplots
y_range = (0, 1.1)
x = 0
for y, ax in np.ndenumerate(axs):
    y = y[0]
    plt.sca(ax)
    ax.set_ylim(y_range)
    ax.grid(visible=True, axis="y", alpha=0.6)
    ax.set_xticklabels([])
    ax.set_yticklabels([])

    # First Col
    if y == 0:
        # if show_opt_alpha:
        #     y_axis_label = "Mode of $\\alpha^*$"
        # else:
        #     y_axis_label = "Frequency $\\alpha^*$ < 1"
        y_axis_label = "Mode of $\\alpha^*$"
        plt.ylabel(y_axis_label)
        plt.yticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

    if y == 1:
        # if show_opt_alpha:
        #     y_axis_label = "Mode of $\\alpha^*$"
        # else:
        #     y_axis_label = "Frequency $\\alpha^*$ < 1"
        y_axis_label = "Frequency $\\alpha^*$ < 1"
        plt.ylabel(y_axis_label)

    # Last Row
    if x == 0 and y < 2:
        x_axis_label = "Competence Mean"
        plt.xlabel(x_axis_label)
        plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])
    if x == 0 and y == 2:
        x_axis_label = "Example CBA Network"
        plt.xlabel(x_axis_label)

# # Set 1st column title
# plt.sca(axs[0])
# # plt.title("CBA Attachment = -1")
# plt.title("Mode of $\\alpha^*$")
#
#
# # Set 2nd column title
# plt.sca(axs[1])
# # plt.title("CBA Attachment = 0")
# plt.title("Frequency $\\alpha^*$ < 1")
#
#
# # Set 3rd column title
# plt.sca(axs[2])
# plt.title("")

for a in fig.axes:
    print(f"# lines: {len(a.lines)}")

lines, labels = fig.axes[0].get_legend_handles_labels()
print(labels)
fig.legend(lines, labels, loc='center', bbox_to_anchor=(0.5, 0.07), ncol=5)

# axs[1, 1].legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), fancybox=False, shadow=False, ncol=5)

# fig.legend(loc="lower right")
# fig.legend(bbox_to_anchor=(0, 1, 1, 0), loc="lower left", mode="expand", ncol=4)

# plt.grid(visible=True, axis="y")

# fig.title("Placeholder")
fig.tight_layout()
fig.subplots_adjust(bottom=0.3)

plt.show()
