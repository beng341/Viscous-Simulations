import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import utils.plot_results as plt_util
import os
import copy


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


def draw_competence_results():
    # 0. Set up plot environment
    fig, axs = plt.subplots(nrows=2, ncols=3, figsize=(12, 6))
    ax2s = []

    # Draw (0, 0) plot for uniform ER
    path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform.csv"
    ax2s.append(axs[0, 0].twinx())
    add_plot_from_path(axs[0, 0], path, ax2s)

    # Draw (0, 1) plot for gaussian ER
    path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform.csv"
    ax2s.append(axs[0, 1].twinx())
    add_plot_from_path(axs[0, 1], path, ax2s)
    #
    # Draw (0, 2) plot for exponential ER
    path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-23-13-231811-competencies_args-delegation_mech-name=ER_exponential/experiment-2023-10-12_15-23-13-231811-competencies_args-delegation_mech-name=ER_exponential.csv"
    ax2s.append(axs[0, 2].twinx())
    add_plot_from_path(axs[0, 2], path, ax2s)

    # Draw (1, 0) plot for uniform BA
    path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_12-37-32-519637-competencies_args-delegation_mech-name=BA_uniform/experiment-2023-10-12_12-37-32-519637-competencies_args-delegation_mech-name=BA_uniform.csv"
    ax2s.append(axs[1, 0].twinx())
    add_plot_from_path(axs[1, 0], path, ax2s)

    # Draw (1, 1) plot for gaussian BA
    path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_12-39-01-005404-competencies_args-delegation_mech-name=BA_gaussian/experiment-2023-10-12_12-39-01-005404-competencies_args-delegation_mech-name=BA_gaussian.csv"
    ax2s.append(axs[1, 1].twinx())
    add_plot_from_path(axs[1, 1], path, ax2s)

    # Draw (1, 2) plot for exponential BA
    path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_14-21-09-546160-competencies_args-delegation_mech-name=BA_exponential/experiment-2023-10-12_14-21-09-546160-competencies_args-delegation_mech-name=BA_exponential.csv"
    ax2s.append(axs[1, 2].twinx())
    add_plot_from_path(axs[1, 2], path, ax2s)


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

    # fig.title("Placeholder")
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.15)

    plt.show()


def plot_optimal_alpha_heatmap(result_folders, network_name=None):
    """

    :return:
    """

    def plot_heatmap_data(results_folder_path, del_mech):
        """
        Do everything with the actual data related to the plotting of heat maps.
        Do nothing visual beyond that.
        :return:
        """
        # load experiment results file
        print(f"Beginning heatmaps for: {results_folder_path}")
        results = dict()
        for root, dirs, files in os.walk(results_folder_path):
            for file in files:
                if file.endswith(".csv"):
                    if del_mech in file:
                        # print(file)
                        df = pd.read_csv(os.path.join(root, file))
                        results[file] = df

        # parse files for desired data
        opt_results = dict()
        means = []
        mean_keys = dict()

        # extract mean competence and optimal alpha from the file
        for name, df in results.items():
            opt_alpha = df["Optimal Alpha"].tolist()
            opt_alpha = [round(eval(oa)[0], 4) for oa in opt_alpha]

            key = eval(
                name[name.find("competencies_args=") + len("competencies_args="):name.find("-delegation_mech")])

            if "gaussian" in exp_name:
                means.append(key[2])
            elif "uniform" in exp_name:
                means.append(round(np.mean(key), 2))
            elif "exponential" in exp_name:
                means.append(key[0])

            mean_keys[means[-1]] = key
            opt_results[key] = opt_alpha

        # sort mean competence values
        means = list(set(means))
        means.sort()
        alphas = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
        alphas_dict = {round(j / 10, 3): j for j in range(len(alphas))}
        data = np.zeros((len(alphas), len(means)))

        # map data onto array
        for idx, mean in enumerate(means):
            opts = opt_results[mean_keys[mean]]
            # opts = opt_results[(0, 1, mean, 0.05)]

            for o in opts:
                try:
                    data[alphas_dict[o], idx] += 1
                except KeyError:
                    # Probably the value is some 0.x5 that's between 2 existing values. Add 0.5 to each nearby value.
                    if f"{o}".endswith("5"):
                        upper = round(o+0.05, 3)
                        lower = round(o+0.05, 3)
                        data[alphas_dict[upper], idx] += 0.5
                        data[alphas_dict[lower], idx] += 0.5
                    # print(f"KeyError - {o} not a valid alpha value.")
                    # print(f"During error: mean={mean}, del_mech={del_mech}, idx={idx}")
        print(f"# means: {len(means)}")
        print(f"means: {means}")

        # put data onto a plot and save it
        # cmap = copy.copy(plt.get_cmap('plasma'))
        # cmap.set_under('white')
        # im = plt.imshow(data, cmap=cmap, interpolation='nearest', origin="lower", vmin=1)

        im = plt.imshow(data, cmap="hot", interpolation='nearest', origin="lower")
        # im = sns.heatmap(data,
        #                  vmin=0,
        #                  vmax=300,
        #                  cmap="hot",
        #                  ax=plt.gca(),
        #                  cbar_ax=cbar_ax)
        return means, alphas, im

    # result_folders_list = ["BA_gaussian", "BA_uniform", "BA_exponential", "ER_gaussian", "ER_uniform", "ER_exponential"]
    result_folders_list = ["BA_gaussian", "BA_uniform", "BA_exponential"]
    # result_folders_list = ["ER_gaussian", "ER_uniform", "ER_exponential"]
    del_mechs = ["delegation_mech=max", "delegation_mech=random_better", "delegation_mech=proportional_better",
                 "delegation_mech=proportional_weighted"]
    # results_folder_path = "paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-25_17-39-46-087868-competencies_args-delegation_mech-name=BA_gaussian/detailed_results"
    # del_mech = "delegation_mech=max"

    fig, axs = plt.subplots(nrows=3, ncols=4, figsize=(10, 4.5))
    # cbar_ax = fig.add_axes([.91, .3, .02, .4])
    # fig, axs = plt.subplots(nrows=3, ncols=4, figsize=(8, 6), gridspec_kw=dict(hspace=0.1))

    for (r, c), ax in np.ndenumerate(axs):
        exp_name = result_folders_list[r]
        results_folder_path = result_folders[exp_name]
        del_mech = del_mechs[c]
        plt.sca(ax)

        means, alphas, im = plot_heatmap_data(results_folder_path, del_mech)
        plt.gca().set_aspect(4/9)

        if c == 0:
            y_label = "Mode of $\\alpha^*$"
            plt.ylabel(ylabel=y_label)
            plt.yticks(ticks=range(0, len(alphas), 2), labels=alphas[::2])
        else:
            plt.yticks(ticks=[], labels=[])
        if r == 0:
            if c == 0:
                plt.title("Max")
            if c == 1:
                plt.title("Random Better")
            if c == 2:
                plt.title("Prop. Better")
            if c == 3:
                plt.title("Prop. Weighted")
        if r == 2:
            x_label = "Mean Competence"
            plt.xlabel(xlabel=x_label)
            plt.xticks(ticks=range(0, len(means), 2), labels=means[::2])
            # plt.xticks(ticks=range(len(means)), labels=means)
        else:
            plt.xticks(ticks=[], labels=[])

        # plt.colorbar(fraction=0.1)


    plt.colorbar(ax=axs, orientation="vertical", shrink=0.5, fraction=0.02, anchor=(8, 0.5))


    # plt.suptitle("Frequency of Optimal $\\alpha$ Values by Mean Voter Competence - BA Networks")
    # plt.suptitle("Frequency of Optimal $\\alpha$ Values by Mean Voter Competence - ER Networks")
    if network_name is None:
        plt.suptitle("Frequency of Optimal $\\alpha$ Values by Mean Voter Competence")
    else:
        plt.suptitle(f"Frequency of Optimal $\\alpha$ Values by Mean Voter Competence - {network_name}")

    rows = ["Gaussian", "Uniform", "Exponential"]
    pad = 3
    for ax, row in zip(axs[:, 0], rows):
        ax.annotate(row, xy=(0, 0.5), xytext=(-ax.yaxis.labelpad - pad, 0),
                    xycoords=ax.yaxis.label, textcoords='offset points',
                    size=14, ha='right', va='center', rotation=90)

    plt.subplots_adjust(hspace=0.1, wspace=0.1)
    plt.tight_layout(rect=(-0.02, 0, 0.91, 1))
    # plt.show()
    plt.savefig(f"paper_experiments/Fig_1-optimal_alpha/plots/{network_name}.png")
    plt.clf()
    plt.close()
    plt.cla()
            # plt.savefig(f"paper_experiments/Fig_1-optimal_alpha/plots/optimal_viscosity/{exp_name}-optimal_viscosity-{del_mech}.png")


def plot_grofman_distance():
    """

    :return:
    """
    # path = "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_16-53-39-516246-competencies_args-delegation_mech-alpha-name=ER_gaussian/experiment-2023-10-12_16-53-39-516246-competencies_args-delegation_mech-alpha-name=ER_gaussian.csv"
    # df = pd.read_csv(path, header=None)

    paths = {
        "ER-gaussian": "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_16-53-39-516246-competencies_args-delegation_mech-alpha-name=ER_gaussian/experiment-2023-10-12_16-53-39-516246-competencies_args-delegation_mech-alpha-name=ER_gaussian.csv",
        "ER-uniform": "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_17-14-18-061272-competencies_args-delegation_mech-alpha-name=ER_uniform/experiment-2023-10-12_17-14-18-061272-competencies_args-delegation_mech-alpha-name=ER_uniform.csv",
        "ER-exponential": "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_17-14-26-198998-competencies_args-delegation_mech-alpha-name=ER_exponential/experiment-2023-10-12_17-14-26-198998-competencies_args-delegation_mech-alpha-name=ER_exponential.csv",
        "BA-gaussian": "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_17-14-40-711243-competencies_args-delegation_mech-alpha-name=BA_gaussian/experiment-2023-10-12_17-14-40-711243-competencies_args-delegation_mech-alpha-name=BA_gaussian.csv",
        "BA-uniform": "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_17-14-50-491152-competencies_args-delegation_mech-alpha-name=BA_uniform/experiment-2023-10-12_17-14-50-491152-competencies_args-delegation_mech-alpha-name=BA_uniform.csv",
        "BA-exponential": "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_17-14-59-997834-competencies_args-delegation_mech-alpha-name=BA_exponential/experiment-2023-10-12_17-14-59-997834-competencies_args-delegation_mech-alpha-name=BA_exponential.csv",
    }
    means = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    del_mechs = ["max", "random_better", "proportional_better", "proportional_weighted"]

    for exp_name, path in paths.items():
        df = pd.read_csv(path, header=None)
        for idx, mean in enumerate(means):
            for del_mech in del_mechs:
                filtered_df = plt_util.filter_df_to_match_values(df, row_values_to_match=del_mech, row_indices_to_filter_on=[1])
                competence_format = "error"
                if "gaussian" in exp_name:
                    competence_format = f"(0, 1, {mean}, 0.05)"
                elif "uniform" in exp_name:
                    competence_format = f"({mean-0.1}, {mean+0.1})"
                elif "exponential" in exp_name:
                    competence_format = f"({mean}, )"
                filtered_df = plt_util.filter_df_to_match_values(filtered_df, row_values_to_match=competence_format, row_indices_to_filter_on=[0])

                accs = filtered_df.iloc[5, 1:].tolist()
                accs = [eval(x) for x in accs]
                grofman_distances = filtered_df.iloc[9, 1:].tolist()
                grofman_distances = [eval(x) for x in grofman_distances]

                plt.scatter(x=grofman_distances, y=accs, label=del_mech, marker=".")

            plt.title(f"Grofman distance and Accuracy, mean competence = {mean}")
            plt.xlabel("Grofman Distance")
            plt.ylabel("Accuracy")
            plt.legend()
            axlim = False
            # plt.xscale("log")
            if axlim:
                plt.xlim((0, 1000))
                plt.ylim((0, 1))
                out_path = f"paper_experiments/Fig_x-alpha_accuracy/plots/regularized-{exp_name}-mean_competence={mean}.png"
            else:
                out_path = f"paper_experiments/Fig_x-alpha_accuracy/plots/unregularized-{exp_name}-mean_competence={mean}.png"
            plt.savefig(out_path)
            plt.close()
            plt.cla()
            # plt.show()

    # draw_single_series(df,
    #                    row_labels=["Max"],
    #                    col_values_to_include={1: ["max"]},
    #                    rows_to_group_by=[1],
    #                    x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
    #                    y_val_rows=[6],
    #                    params=rc_param_dict)
    #
    # plt.show()


def plot_optimal_alpha_benefit():

    def plot_single_file(df, cols_to_include, label=""):
        # del_mech = df[["('delegation', 'delegation_mech')"]]
        # competence = df["('election', 'competencies_args')"]
        liquid_acc = df.iloc[4].tolist()                        # row 2
        viscous_acc = df.iloc[8].tolist()          # row 8

        # make new row containing difference between liquid and viscous acc
        viscous_benefit = ["viscous benefit"] + [round(eval(viscous_acc[i]) - eval(liquid_acc[i]), 4) for i in range(1, len(liquid_acc))]
        # viscous_benefit.insert("viscous benefit", 0)
        df.loc[len(df)] = viscous_benefit
        x = df.loc[15]
        print(f"{label}: {viscous_benefit}")

        draw_single_series(df,
                           row_labels=[f"{label}"],
                           col_values_to_include=cols_to_include,
                           rows_to_group_by=[1],
                           x_range_row=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                           y_val_rows=[15])

    files = {
        "BA Uniform": "/Users/ben/PycharmProjects/Viscous-Simulations/paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_12-37-32-519637-competencies_args-delegation_mech-name=BA_uniform/experiment-2023-10-12_12-37-32-519637-competencies_args-delegation_mech-name=BA_uniform.csv",
        "BA Gaussian": "/Users/ben/PycharmProjects/Viscous-Simulations/paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_12-39-01-005404-competencies_args-delegation_mech-name=BA_gaussian/experiment-2023-10-12_12-39-01-005404-competencies_args-delegation_mech-name=BA_gaussian.csv",
        "BA Exponential": "/Users/ben/PycharmProjects/Viscous-Simulations/paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_14-21-09-546160-competencies_args-delegation_mech-name=BA_exponential/experiment-2023-10-12_14-21-09-546160-competencies_args-delegation_mech-name=BA_exponential.csv",
        "ER Uniform": "/Users/ben/PycharmProjects/Viscous-Simulations/paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform/experiment-2023-10-12_15-22-30-208920-competencies_args-delegation_mech-name=ER_uniform.csv",
        "ER Gaussian": "/Users/ben/PycharmProjects/Viscous-Simulations/paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-22-58-182354-competencies_args-delegation_mech-name=ER_gaussian/experiment-2023-10-12_15-22-58-182354-competencies_args-delegation_mech-name=ER_gaussian.csv",
        "ER Exponential": "/Users/ben/PycharmProjects/Viscous-Simulations/paper_experiments/Fig_1-optimal_alpha/experiment-2023-10-12_15-23-13-231811-competencies_args-delegation_mech-name=ER_exponential/experiment-2023-10-12_15-23-13-231811-competencies_args-delegation_mech-name=ER_exponential.csv",
    }

    all_dfs = {name: pd.read_csv(file, header=None) for name, file in files.items()}

    del_mechs = ["max", "random_better", "proportional_better", "proportional_weighted"]
    plt.rcParams.update({'font.size': 12})
    # plt.rc('figure', titlesize=14)
    # plt.rc('axes', labelsize=12)
    plt.figure(figsize=(6.4, 3))
    for name, df in all_dfs.items():
        plot_single_file(df, cols_to_include={1: ["max"]}, label=f"{name}")
    plt.title("Improvement from Optimal Alpha - Max")
    plt.legend(loc="upper left")
    plt.ylim((-0.01, 0.20))
    plt.xlabel("Mean Competence")
    plt.ylabel("Accuracy Improvement")
    plt.tight_layout()
    plt.show()
    plt.clf()
    plt.close()

    # plt.rcParams.update({'font.size': 12})
    plt.figure(figsize=(6.4, 3))
    for name, df in all_dfs.items():
        plot_single_file(df, cols_to_include={1: ["random_better"]}, label=f"{name}")
    plt.legend(loc="upper left")
    plt.title("Improvement from Optimal Alpha - Random Better")
    plt.ylim((-0.01, 0.20))
    plt.xlabel("Mean Competence")
    plt.ylabel("Accuracy Improvement")
    plt.tight_layout()
    # plt.rc('axes', labelsize=12)
    plt.show()
    plt.clf()
    plt.close()

    # plt.rcParams.update({'font.size': 12})
    plt.figure(figsize=(6.4, 3))
    for name, df in all_dfs.items():
        plot_single_file(df, cols_to_include={1: ["proportional_better"]}, label=f"{name}")
    plt.legend(loc="upper left")
    plt.title("Improvement from Optimal Alpha - Prop. Better")
    plt.ylim((-0.01, 0.20))
    # plt.rcParams.update({'font.size': 12})
    plt.xlabel("Mean Competence")
    plt.ylabel("Accuracy Improvement")
    plt.tight_layout()
    plt.show()
    plt.clf()
    plt.close()

    # plt.rcParams.update({'font.size': 12})
    plt.figure(figsize=(6.4, 3))
    for name, df in all_dfs.items():
        plot_single_file(df, cols_to_include={1: ["proportional_weighted"]}, label=f"{name}")
    plt.legend(loc="upper left")
    plt.title("Improvement from Optimal Alpha - Prop. Weighted")
    plt.ylim((-0.01, 0.20))
    plt.xlabel("Mean Competence")
    plt.ylabel("Accuracy Improvement")
    plt.tight_layout()
    plt.show()
    plt.clf()
    plt.close()





# plot_optimal_alpha_benefit()
# exit()

# result_folders = {
#     "BA_gaussian": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-43-57-129031-competencies_args-delegation_mech-name=BA_gaussian/detailed_results",
#     "BA_uniform": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-44-15-461351-competencies_args-delegation_mech-name=BA_uniform/detailed_results",
#     "BA_exponential": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-44-05-916800-competencies_args-delegation_mech-name=BA_exponential/detailed_results",
#     "ER_gaussian": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-43-02-365895-competencies_args-delegation_mech-name=ER_gaussian/detailed_results",
#     "ER_uniform": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-42-35-573598-competencies_args-delegation_mech-name=ER_uniform/detailed_results",
#     "ER_exponential": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-43-12-500611-competencies_args-delegation_mech-name=ER_exponential/detailed_results",
# }

# celegansneural
network_name = "celegansneural"
result_folders = {
    "BA_gaussian": "paper_experiments/Fig-real_networks/celegansneural/experiment-2023-12-20_14-32-09-843011-competencies_args-delegation_mech-alpha-name=celegansneural_gaussian/detailed_results",
    "BA_uniform": "paper_experiments/Fig-real_networks/celegansneural/experiment-2023-12-20_14-31-56-198909-competencies_args-delegation_mech-alpha-name=celegansneural_uniform/detailed_results",
    "BA_exponential": "paper_experiments/Fig-real_networks/celegansneural/experiment-2023-12-20_14-32-17-840454-competencies_args-delegation_mech-alpha-name=celegansneural_exponential/detailed_results",
}
plot_optimal_alpha_heatmap(result_folders=result_folders, network_name=network_name)

# karate
network_name = "karate"
result_folders = {
    "BA_gaussian": "paper_experiments/Fig-real_networks/karate/experiment-2023-12-20_14-25-59-361812-competencies_args-delegation_mech-alpha-name=karate_gaussian/detailed_results",
    "BA_uniform": "paper_experiments/Fig-real_networks/karate/experiment-2023-12-20_14-26-26-022346-competencies_args-delegation_mech-alpha-name=karate_uniform/detailed_results",
    "BA_exponential": "paper_experiments/Fig-real_networks/karate/experiment-2023-12-20_14-25-34-219933-competencies_args-delegation_mech-alpha-name=karate_exponential/detailed_results",
}
plot_optimal_alpha_heatmap(result_folders=result_folders, network_name=network_name)

# jazz
network_name = "jazz"
result_folders = {
    "BA_gaussian": "paper_experiments/Fig-real_networks/jazz/experiment-2023-12-20_14-27-35-103482-competencies_args-delegation_mech-alpha-name=jazz_gaussian/detailed_results",
    "BA_uniform": "paper_experiments/Fig-real_networks/jazz/experiment-2023-12-20_14-27-23-666170-competencies_args-delegation_mech-alpha-name=jazz_uniform/detailed_results",
    "BA_exponential": "paper_experiments/Fig-real_networks/jazz/experiment-2023-12-20_14-27-54-380849-competencies_args-delegation_mech-alpha-name=jazz_exponential/detailed_results",
}
plot_optimal_alpha_heatmap(result_folders=result_folders, network_name=network_name)

# lesmis
network_name = "lesmis"
result_folders = {
    "BA_gaussian": "paper_experiments/Fig-real_networks/lesmis/experiment-2023-12-20_14-27-59-774960-competencies_args-delegation_mech-alpha-name=lesmis_gaussian/detailed_results",
    "BA_uniform": "paper_experiments/Fig-real_networks/lesmis/experiment-2023-12-20_14-27-56-105205-competencies_args-delegation_mech-alpha-name=lesmis_uniform/detailed_results",
    "BA_exponential": "paper_experiments/Fig-real_networks/lesmis/experiment-2023-12-20_14-28-28-547255-competencies_args-delegation_mech-alpha-name=lesmis_exponential/detailed_results",
}
plot_optimal_alpha_heatmap(result_folders=result_folders, network_name=network_name)

# dolphins
network_name = "dolphins"
result_folders = {
    "BA_gaussian": "paper_experiments/Fig-real_networks/dolphins/experiment-2023-12-20_14-24-30-160145-competencies_args-delegation_mech-alpha-name=dolphin_gaussian/detailed_results",
    "BA_uniform": "paper_experiments/Fig-real_networks/dolphins/experiment-2023-12-20_14-25-00-173836-competencies_args-delegation_mech-alpha-name=dolphins_uniform/detailed_results",
    "BA_exponential": "paper_experiments/Fig-real_networks/dolphins/experiment-2023-12-20_14-24-13-609860-competencies_args-delegation_mech-alpha-name=dolphins_exponential/detailed_results",
}
plot_optimal_alpha_heatmap(result_folders=result_folders, network_name=network_name)

# dolphins
network_name = "email"
result_folders = {
    "BA_gaussian": "paper_experiments/Fig-real_networks/email/experiment-2023-12-20_14-59-05-412762-competencies_args-delegation_mech-alpha-name=email_gaussian/detailed_results",
    "BA_uniform": "paper_experiments/Fig-real_networks/email/experiment-2023-12-20_14-58-49-837160-competencies_args-delegation_mech-alpha-name=email_uniform/detailed_results",
    "BA_exponential": "paper_experiments/Fig-real_networks/email/experiment-2023-12-20_14-59-07-097246-competencies_args-delegation_mech-alpha-name=email_exponential/detailed_results",
}
plot_optimal_alpha_heatmap(result_folders=result_folders, network_name=network_name)


# network_name = "artificial"
# result_folders = {
#     "BA_gaussian": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-43-57-129031-competencies_args-delegation_mech-name=BA_gaussian/detailed_results",
#     "BA_uniform": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-44-15-461351-competencies_args-delegation_mech-name=BA_uniform/detailed_results",
#     "BA_exponential": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-44-05-916800-competencies_args-delegation_mech-name=BA_exponential/detailed_results",
#     "ER_gaussian": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-43-02-365895-competencies_args-delegation_mech-name=ER_gaussian/detailed_results",
#     "ER_uniform": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-42-35-573598-competencies_args-delegation_mech-name=ER_uniform/detailed_results",
#     "ER_exponential": "paper_experiments/Fig_1-optimal_alpha/long/experiment-2023-11-01_17-43-12-500611-competencies_args-delegation_mech-name=ER_exponential/detailed_results",
# }
# plot_optimal_alpha_heatmap(result_folders=result_folders, network_name="BA Networks")