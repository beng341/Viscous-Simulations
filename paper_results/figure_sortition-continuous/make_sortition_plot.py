import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


# Create a sortition plot
# One single graph with several series
# x-axis: changing value of p in p-sortition
# y-axis: group accuracy
# Exponential - 1 series
# Gaussian - 2 series; 1 each with low/high variance
# Uniform - 2 series; 1 each with low/high variance


# 0. Set up plot environment
fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(12, 5))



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


def draw_plot_0(ax):
    """
    Draw 0th positioned plot -- the left one with sortition_args at 0.1
    :return:
    """

    plt.sca(ax)

    ######
    # Draw each gaussian plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_21-23-23-487843-competencies_args-sortition_args-sortition_amount-name=gaussian_sortition/experiment-2022-04-27_21-23-23-487843-competencies_args-sortition_args-sortition_amount-name=gaussian_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["gaussian low variance"],
                       col_values_to_include={2: ["0.1"], 0: ["(0, 1, 0.5, 0.1)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    draw_single_series(df,
                       row_labels=["gaussian high variance"],
                       col_values_to_include={2: ["0.1"], 0: ["(0, 1, 0.5, 0.5)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    ######
    # Draw each uniform plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_23-08-38-998792-competencies_args-sortition_args-sortition_amount-name=uniform_sortition/experiment-2022-04-27_23-08-38-998792-competencies_args-sortition_args-sortition_amount-name=uniform_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["uniform low variance"],
                       col_values_to_include={2: ["0.1"], 0: ["(0.4, 0.6)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    draw_single_series(df,
                       row_labels=["uniform high variance"],
                       col_values_to_include={2: ["0.1"], 0: ["(0.1, 0.9)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])


    ######
    # Draw the exponential plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_18-28-02-164211-sortition_args-sortition_amount-name=exponential_sortition/experiment-2022-04-27_18-28-02-164211-sortition_args-sortition_amount-name=exponential_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["exponential"],
                       col_values_to_include={1: ["0.1"]},
                       rows_to_group_by=[1],
                       x_range_row=0,
                       y_val_rows=[2])


def draw_plot_1(ax):
    """
    Draw 1-positioned plot -- the middle one with sortition_args at 0.25
    :return:
    """

    plt.sca(ax)

    ######
    # Draw each gaussian plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_21-23-23-487843-competencies_args-sortition_args-sortition_amount-name=gaussian_sortition/experiment-2022-04-27_21-23-23-487843-competencies_args-sortition_args-sortition_amount-name=gaussian_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["gaussian low variance"],
                       col_values_to_include={2: ["0.25"], 0: ["(0, 1, 0.5, 0.1)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    draw_single_series(df,
                       row_labels=["gaussian high variance"],
                       col_values_to_include={2: ["0.25"], 0: ["(0, 1, 0.5, 0.5)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    ######
    # Draw each uniform plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_23-08-38-998792-competencies_args-sortition_args-sortition_amount-name=uniform_sortition/experiment-2022-04-27_23-08-38-998792-competencies_args-sortition_args-sortition_amount-name=uniform_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["uniform low variance"],
                       col_values_to_include={2: ["0.25"], 0: ["(0.4, 0.6)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    draw_single_series(df,
                       row_labels=["uniform high variance"],
                       col_values_to_include={2: ["0.25"], 0: ["(0.1, 0.9)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])


    ######
    # Draw the exponential plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_18-28-02-164211-sortition_args-sortition_amount-name=exponential_sortition/experiment-2022-04-27_18-28-02-164211-sortition_args-sortition_amount-name=exponential_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["exponential"],
                       col_values_to_include={1: ["0.25"]},
                       rows_to_group_by=[1],
                       x_range_row=0,
                       y_val_rows=[2])

def draw_plot_2(ax):
    """
    Draw 2-positioned plot -- the right one with sortition_args at 0.5
    :return:
    """

    plt.sca(ax)

    ######
    # Draw each gaussian plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_21-23-23-487843-competencies_args-sortition_args-sortition_amount-name=gaussian_sortition/experiment-2022-04-27_21-23-23-487843-competencies_args-sortition_args-sortition_amount-name=gaussian_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["gaussian low variance"],
                       col_values_to_include={2: ["0.5"], 0: ["(0, 1, 0.5, 0.1)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    draw_single_series(df,
                       row_labels=["gaussian high variance"],
                       col_values_to_include={2: ["0.5"], 0: ["(0, 1, 0.5, 0.5)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    ######
    # Draw each uniform plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_23-08-38-998792-competencies_args-sortition_args-sortition_amount-name=uniform_sortition/experiment-2022-04-27_23-08-38-998792-competencies_args-sortition_args-sortition_amount-name=uniform_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["uniform low variance"],
                       col_values_to_include={2: ["0.5"], 0: ["(0.4, 0.6)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])

    draw_single_series(df,
                       row_labels=["uniform high variance"],
                       col_values_to_include={2: ["0.5"], 0: ["(0.1, 0.9)"]},
                       rows_to_group_by=[2, 0],
                       x_range_row=1,
                       y_val_rows=[3])


    ######
    # Draw the exponential plot
    ######
    path = "paper_results/figure_sortition-continuous/experiment-2022-04-27_18-28-02-164211-sortition_args-sortition_amount-name=exponential_sortition/experiment-2022-04-27_18-28-02-164211-sortition_args-sortition_amount-name=exponential_sortition.csv"
    df = plt_util.load_results_dataframe(path)

    # sortition args are a tuple in the csv so convert them to a float here
    df.loc["('sortition', 'sortition_args')"] = df.loc["('sortition', 'sortition_args')"].apply(lambda row: eval(row)[0])

    draw_single_series(df,
                       row_labels=["exponential"],
                       col_values_to_include={1: ["0.5"]},
                       rows_to_group_by=[1],
                       x_range_row=0,
                       y_val_rows=[2])



draw_plot_0(axs[0])
draw_plot_1(axs[1])
draw_plot_2(axs[2])

# plt.show()
# plt.legend()
# exit()





#####################################################
#       Add all non-data elements to figure
#####################################################



# Apply some transformations to all subplots
y_range = (0, 1)
for x, ax in np.ndenumerate(axs):
    plt.sca(ax)
    ax.set_ylim(y_range)
    ax.grid(visible=True, axis="both", alpha=0.6)
    ax.set_xticklabels([])
    ax.set_yticklabels([])

    x_axis_label = r'$\rho$'
    plt.xlabel(x_axis_label)
    plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

    if x == 0:
        y_axis_label = "Group Accuracy"
        plt.ylabel(y_axis_label)
        plt.yticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

plt.sca(axs[0])
y_axis_label = "Group Accuracy"
plt.ylabel(y_axis_label)
plt.yticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])

# x_axis_label = "p"
# plt.xlabel(x_axis_label)
# plt.xticks(ticks=[0, 0.2, 0.4, 0.6, 0.8, 1], labels=[0, 0.2, 0.4, 0.6, 0.8, 1])



# Set 1st column title
plt.sca(axs[0])
plt.title("Top 10% Vote")

# Set 2nd column title
plt.sca(axs[1])
plt.title("Top 25% Vote")

# Set 3rd column title
plt.sca(axs[2])
plt.title("Top 50% Vote")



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
