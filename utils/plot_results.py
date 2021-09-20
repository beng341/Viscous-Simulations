import matplotlib.pyplot as plt
import pandas as pd
import ast

def load_results_dataframe(path):
    """
    Load a csv file output from running an experiment and return as a DataFrame
    :param path:
    :return:
    """
    df = pd.read_csv(path, index_col=0, header=None)
    return df


def plot_rows(df):
    """
    Plot one or more rows from the given dataframe.
    :param df:
    :return:
    """

    #######
    # Set parameters here
    #######
    row_labels = [
        "direct_acc",
        "liquid_acc",
        "sortition_acc",
    ]

    # Setting this to true will assume that each row label specified above has a corresponding row immediately
    # beneath it containing std for the above row
    use_std = True

    y_range = (0, 1)
    y_axis_label = "group accuracy"       # probably just depends on the experiment

    # should get all values in first row (not column with the label) and convert to the correct type (int, tuple, etc)
    # these values are used for setting the x coordinates, will need to be done manually for each different experiment
    first_row = df.iloc[0].tolist()
    first_row = [ast.literal_eval(item) for item in first_row]

    x_values = [col[3] for col in first_row]
    x_tick_labels = None    # can be extracted from first row(s)
    x_axis_label = "competency st. dev. (mean 0.45)"

    use_legend = True


    #########
    ### Graph generation starts here
    #########

    rows = [df.loc[label].astype(float).tolist() for label in row_labels]



    if use_std:
        row_indices = [df.loc[label] for label in row_labels]
        index = df.index.tolist()
        # error_rows =

    for idx, row in enumerate(rows):

        if x_values is None:
            x_values = range(len(row))

        # if use_std:
        #     errors.app = []

        plt.plot(x_values, row, label=row_labels[idx])

    plt.ylim(y_range)
    plt.legend()

    plt.xlabel(x_axis_label)
    plt.ylabel(y_axis_label)

    plt.show()


if __name__ == "__main__":
    path = "results/experiment-2021-09-16_16-10-28-competencies_args-name=gaussian_experiment/experiment-2021-09-16_16-10-28-competencies_args-name=gaussian_experiment.csv"
    df = load_results_dataframe(path=path)

    plot_rows(df)

    row = df.loc[["direct_acc", "direct_acc_std"]]
