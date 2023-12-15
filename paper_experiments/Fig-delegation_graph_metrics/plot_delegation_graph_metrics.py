from tqdm import tqdm
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util
import utils.file_utils as fu
import os
from Election import Election
from scipy.stats import spearmanr
from scipy.stats import pearsonr


def draw_single_series(df, use_std=False, row_labels=[], col_values_to_include=dict(), rows_to_group_by=[],
                       x_range_row=0, y_val_rows=[], params=None):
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


def add_plot_from_path(ax, path, ax2s, include_accuracy=True):
    """
    Draw (1,1) positioned plot -- the top left one.
    :param annealing_in_data: True iff the data at the given path is an experiment that was run using annealing.
    :return:
    """

    plt.sca(ax)
    # 1.0 Load data for first subplot
    df = plt_util.load_results_dataframe(path)

    rc_param_dict = {
        "lines.marker": ".",
        "lines.linewidth": "1",
    }

    draw_single_series(df,
                       row_labels=["Random Better"],
                       col_values_to_include={1: ["random_better"]},
                       rows_to_group_by=[1],
                       x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                       y_val_rows=[6],
                       params=rc_param_dict)


def plot_metric_values(file_names, metric_name, title, y_value="accuracy"):
    """

    :param file_names:
    :param metric_name:
    :param title:
    :param y_value:
    :return:
    """
    default_colours = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2',
                       '#7f7f7f', '#bcbd22', '#17becf']

    rows = []
    for idx, file_name in enumerate(file_names):
        df = pd.read_csv(file_name)
        competencies = file_name[file_name.find("competencies_args=") + len("competencies_args="):file_name.find("-delegation_mech=")]

        # get y values (either accuracy or optimal alpha)
        y_vals = []
        if y_value == "Accuracy":
            # need to compute accuracy from weights and individual accuracies
            all_accs = df["Guru Accuracies"]
            all_accs = all_accs.tolist()
            all_accs = [eval(x) for x in all_accs]
            all_weights = df["Guru Weights"]
            all_weights = all_weights.tolist()
            all_weights = [eval(x) for x in all_weights]

            for accs, weights in zip(all_accs, all_weights):
                accs = {v: acc for (v, acc) in accs}
                weights = {v: weight for (v, weight) in weights}
                acc_list = []
                weight_list = []
                for v in sorted(accs.keys()):
                    acc_list.append(accs[v])
                    weight_list.append(weights[v])
                config = {
                    "election": {
                        "num_voters": 100,
                        "num_samples": 1000
                    },
                    "viscosity": {
                        "alpha": -1,
                        "skip_delegation": True
                    }
                }
                e = Election(config)
                group_acc = e.prob_correct_approximate(voter_competencies=acc_list, weights=weight_list)
                y_vals.append(group_acc)
        elif y_value == "Optimal Alpha":
            all_opts = df["Optimal Alpha"].tolist()
            all_opts = [eval(x) for x in all_opts]
            for a in all_opts:
                y_vals.append(a[0])

        # get metric values for x value

        metric_values = df[metric_name]
        metric_values = metric_values.tolist()
        metric_values = [float(x) for x in metric_values]

        plt.scatter(metric_values, y_vals, s=10, c=default_colours[idx], label=competencies)

        spearman = spearmanr(a=metric_values, b=y_vals)
        if spearman is np.nan:
            spearman = -1
        print(f"Spearman correlation between {metric_name}, {y_value}: {spearman.pvalue}")
        pearson = pearsonr(x=metric_values, y=y_vals)
        if pearson is np.nan:
            pearson = -1
        print(f"Pearson correlation between {metric_name}, {y_value}: {pearson.pvalue}")

        rows.append([title, competencies, metric_name, str(y_value), str(round(spearman.pvalue, 5)), str(round(pearson.pvalue, 5))])

    # columns = ["Details", "Y Value", "Spearman p", "Pearson p"]
    # correlation_df = pd.DataFrame(data=rows, columns=columns)
    # correlation_df.to_csv(f"paper_experiments/Fig-delegation_graph_metrics/plots/correlations.csv", index=False)

    plt.legend()
    # plt.show()
    plt.tight_layout()
    plt.savefig(f"paper_experiments/Fig-delegation_graph_metrics/plots/{y_value}-{metric_name}-{title}.png")
    plt.close()
    plt.clf()

    return rows


def parse_file_names(folder_path, del_mech):
    """
    Return all file names in the given folder corresponding to the given delegation mechanism.
    Sort the names so that they are ordered by ascending competence mean.
    :param folder_path:
    :param del_mech:
    :return:
    """

    # load experiment results file
    file_names = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith(".csv"):
                if del_mech in file:
                    file_names.append(f"{folder_path}{file}")
    file_names.sort()
    return file_names


def calculate_accuracies_from_detailed_results(df):
    """

    :param df:
    :return:
    """
    group_accs = []

    all_accs = df["Guru Accuracies"]
    all_accs = all_accs.tolist()
    all_accs = [eval(x) for x in all_accs]
    all_weights = df["Guru Weights"]
    all_weights = all_weights.tolist()
    all_weights = [eval(x) for x in all_weights]

    for accs, weights in zip(all_accs, all_weights):
        accs = {v: acc for (v, acc) in accs}
        weights = {v: weight for (v, weight) in weights}
        acc_list = []
        weight_list = []
        for v in sorted(accs.keys()):
            acc_list.append(accs[v])
            weight_list.append(weights[v])
        config = {
            "election": {
                "num_voters": 100,
                "num_samples": 1000
            },
            "viscosity": {
                "alpha": -1,
                "skip_delegation": True
            }
        }
        e = Election(config)
        group_acc = e.prob_correct_approximate(voter_competencies=acc_list, weights=weight_list)
        group_accs.append(group_acc)
    return group_accs


def merge_result_files():
    """
    Merge detailed_results folders from across 6 experiments into a single file and save that file.
    :return:
    """

    base_directory = "paper_experiments/Fig-delegation_graph_metrics"
    subfolders = [
        "experiment-2023-11-23_16-08-35-805101-competencies_args-delegation_mech-name=BA_uniform",
        "experiment-2023-11-23_16-10-37-391691-competencies_args-delegation_mech-name=BA_gaussian",
        "experiment-2023-11-23_16-10-48-642192-competencies_args-delegation_mech-name=BA_exponential",
        "experiment-2023-11-23_16-11-30-810406-competencies_args-delegation_mech-name=ER_uniform",
        "experiment-2023-11-23_16-11-31-203187-competencies_args-delegation_mech-name=ER_gaussian",
        "experiment-2023-11-23_16-12-02-128116-competencies_args-delegation_mech-name=ER_exponential"
    ]

    all_dfs = []

    for sf in tqdm(subfolders):
        print(sf)
        detail_file_names = []
        path = os.path.join(base_directory, sf, "detailed_results")

        # find all filenames within this subfolder
        for root, dirs, files in os.walk(path):
            for file in files:
                if file.endswith(".csv") and "correlations" not in file:
                    detail_file_names.append(f"{path}/{file}")

        # load each file, extract relevant columns
        for detail_file in detail_file_names:
            df = pd.read_csv(detail_file)

            group_accs = calculate_accuracies_from_detailed_results(df)

            df = df[["Optimal Alpha", "Grofman Distance", "Guru Weight Gini", "Chain Length Gini"]]

            competence_distribution = fu.extract_competence_distribution_from_file(detail_file)
            mean_comp = fu.extract_mean_competence_from_file(detail_file)
            del_mechanism = fu.extract_delegation_mechanism_from_file(detail_file)
            network_type = fu.extract_network_type_from_file(detail_file)

            df["Network Type"] = [network_type for _ in range(len(df))]
            df["Mean Competence"] = [mean_comp for _ in range(len(df))]
            df["Competence Distribution"] = [competence_distribution for _ in range(len(df))]
            df["Delegation Mechanism"] = [del_mechanism for _ in range(len(df))]
            df["Group Accuracies"] = group_accs

            all_dfs.append(df)

    # merge everything into a single dataframe
    mega_df = pd.concat(all_dfs, ignore_index=True, sort=True)

    # tidy up optimal alpha column
    optimal_alphas = []
    for index, row in mega_df.iterrows():
        optimal_alphas.append(eval(row["Optimal Alpha"])[0])
    mega_df["Optimal Alpha"] = optimal_alphas

    mega_df.to_csv("paper_experiments/Fig-delegation_graph_metrics/aggregate_results_data.csv", index=False)

merge_result_files()
exit()

# default_colours = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2',
#                    '#7f7f7f', '#bcbd22', '#17becf']
#
# metric_names = ["Grofman Distance", "Guru Weight Gini", "Chain Length Gini"]
# y_values = ["Accuracy", "Optimal Alpha"]
# folders = [
#     "paper_experiments/Fig-delegation_graph_metrics/experiment-2023-11-23_16-08-35-805101-competencies_args-delegation_mech-name=BA_uniform/detailed_results/",
#     "paper_experiments/Fig-delegation_graph_metrics/experiment-2023-11-23_16-10-37-391691-competencies_args-delegation_mech-name=BA_gaussian/detailed_results/",
#     "paper_experiments/Fig-delegation_graph_metrics/experiment-2023-11-23_16-10-48-642192-competencies_args-delegation_mech-name=BA_exponential/detailed_results/",
#     "paper_experiments/Fig-delegation_graph_metrics/experiment-2023-11-23_16-11-30-810406-competencies_args-delegation_mech-name=ER_uniform/detailed_results/",
#     "paper_experiments/Fig-delegation_graph_metrics/experiment-2023-11-23_16-11-31-203187-competencies_args-delegation_mech-name=ER_gaussian/detailed_results/",
#     "paper_experiments/Fig-delegation_graph_metrics/experiment-2023-11-23_16-12-02-128116-competencies_args-delegation_mech-name=ER_exponential/detailed_results/"
# ]
# del_mechs = {
#     "max": "Max",
#     "random_better": "Random Better",
#     "proportional_better": "Prop. Better",
#     "proportional_weighted": "Prop. Weighted"
# }
#
# for folder in folders:
#
#     rows = []
#     for del_mech, metric_name, y_val in itertools.product(del_mechs.keys(), metric_names, y_values):
#         file_names = parse_file_names(folder_path=folder, del_mech=del_mech)
#
#         plt.ylabel(y_val)
#         plt.xlabel(f"{metric_name}")
#         plt.ylim((0, 1))
#
#         if metric_name == "Grofman Distance":
#             plt.xlim((0, 100))
#         else:
#             plt.xlim((0, 1))
#         network_type = "BA"
#         if "name=ER" in folder:
#             network_type = "ER"
#         comps = "Uniform"
#         if "_exponential" in folder:
#             comps = "Exponential"
#         if "_gaussian" in folder:
#             comps = "Gaussian"
#         title = f"{network_type} {del_mechs[del_mech]} with {comps} Competencies"
#         plt.title(title)
#
#         new_rows = plot_metric_values(file_names, metric_name, title, y_value=y_val)
#         rows += new_rows
#
#     columns = ["Details", "Competence Params", "metric value", "Y Value", "Spearman p", "Pearson p"]
#     correlation_df = pd.DataFrame(data=rows, columns=columns)
#     correlation_df.to_csv(f"{folder}/correlations.csv", index=False)


# folder = "paper_experiments/Fig-delegation_graph_metrics/experiment-2023-11-23_16-08-35-805101-competencies_args-delegation_mech-name=BA_uniform/detailed_results/"
# del_mech = "delegation_mech=max"
# title = "BA Max with Uniform Competencies"
# metric_name = "Grofman Distance"
#
#
#
# file_names = parse_file_names(folder_path=folder, del_mech=del_mech)
#
#
#
# plot_metric_values(file_names, metric_name, title, y_value="Optimal Alpha")
