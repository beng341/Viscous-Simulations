import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import utils.plot_results as plt_util


def make_heatmap(df, del_method, title, out_path):
    """

    :param df:
    :return:
    """
    # filter df into raw data to plot
    # competence_dists = df.columns.tolist()
    competence_dists = df.iloc[0, :].tolist()
    competence_dists = [eval(cd) for cd in competence_dists]
    cd_means = sorted(list({cd[2] for cd in competence_dists}))
    # cd_stds = sorted(list({cd[3] for cd in competence_dists}))
    # data = np.ones((len(cd_stds), len(cd_means)))

    alphas = df.iloc[2, :].tolist()
    alphas = sorted(list({eval(alpha) for alpha in alphas}))

    # assemble one row for each different standard deviation value
    data = np.ones((len(alphas), len(cd_means)))
    for i, mean in enumerate(cd_means):
        # for j, std in enumerate(cd_stds):
        # acc = df.loc["opt_alpha<1", f"(0, 1, {mean}, {std})"]
        for j, alpha in enumerate(alphas):
            matching_val = plt_util.filter_df_to_match_values(df, [f"(0, 1, {mean}, 0.05)", del_method, str(alpha)],
                                                              [0, 1, 2])
            acc = eval(matching_val.iloc[5, 0])
            # acc = df.loc["liquid_acc", f"(0, 1, {mean}, 0.05)"]
            data[j, i] = acc

    plt.imshow(data, cmap='hot', interpolation='nearest')
    plt.colorbar()
    plt.title(title)
    plt.xticks(ticks=range(len(cd_means)), labels=cd_means)
    plt.yticks(ticks=range(len(alphas)), labels=alphas)
    plt.xlabel("Mean Competence")
    plt.ylabel("Alpha Value")
    # plt.yticks(ticks=range(len(cd_stds)), labels=cd_stds)
    # plt.xlabel("Mean Competence")
    # plt.ylabel("Competence Std.")
    # plt.show()
    plt.savefig(out_path)
    plt.cla()
    plt.clf()
    plt.close()


# path = "experiments/competence_variation/experiment-2023-10-18_12-22-21-454787-random_better_gaussian-competence_variation/experiment-2023-10-18_12-22-21-454787-random_better_gaussian-competence_variation.csv"
# df = plt_util.load_results_dataframe(path, header=0)

out_prefix = "experiments/competence_variation/plots/ER-acc-"
del_methods = ["random_better", "max", "proportional_better", "proportional_weighted"]
for del_method in del_methods:
    path = "paper_experiments/Fig_x-alpha_accuracy/experiment-2023-10-12_16-53-39-516246-competencies_args-delegation_mech-alpha-name=ER_gaussian/experiment-2023-10-12_16-53-39-516246-competencies_args-delegation_mech-alpha-name=ER_gaussian.csv"


    df = plt_util.load_results_dataframe(path)
    df = plt_util.filter_df_to_match_values(df, [del_method], [1])


    make_heatmap(df, del_method=del_method, title=f"Delegation Accuracy - {del_method}", out_path=f"{out_prefix}{del_method}")



# make heat map from data