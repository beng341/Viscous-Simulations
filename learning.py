import numpy as np
from sklearn import preprocessing
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import pandas as pd
import matplotlib.pyplot as plt


def learn_optimal_alpha():
    """

    :return:
    """
    df = pd.read_csv("paper_experiments/Fig-delegation_graph_metrics/aggregate_results_data.csv")
    features = [
        "Chain Length Gini",
        "Grofman Distance",
        "Guru Weight Gini",
        "Mean Competence",
        "Network Type",
        "Competence Distribution",
        "Delegation Mechanism",
    ]
    feature_cols = dict()

    for feature in features:
        fdata = df[feature].tolist()
        # if isinstance(fdata[0], str):
        #     fdata = [eval(x) for x in fdata]
        feature_cols[feature] = fdata

    for feature in ["Network Type", "Competence Distribution", "Delegation Mechanism"]:
        le = preprocessing.LabelEncoder()
        le.fit(feature_cols[feature])
        print(f"Classes: {le.classes_}")
        feature_cols[feature] = le.transform(feature_cols[feature])

    x = np.asarray([list(val) for key, val in feature_cols.items()])
    x = np.transpose(x)

    # Get target variable data
    y_label = "Optimal Alpha"
    # y_label = "Group Accuracies"
    y = df[y_label].to_numpy()

    print(f"x shape: {x.shape}")
    print(f"y shape: {y.shape}")

    X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.33)

    rf = RandomForestRegressor()
    rf.fit(X_train, y_train)
    score = rf.score(X_test, y_test)
    print(score)

    feature_names = [key for key in feature_cols.keys()]

    return rf, feature_names


def plot_feature_importances(rf, feature_names):
    """

    :param rf: A trained RandomForestRegressor
    :return:
    """

    importances = rf.feature_importances_
    std = np.std([tree.feature_importances_ for tree in rf.estimators_], axis=0)

    forest_importances = pd.Series(importances, index=feature_names)

    print(f"Parameters: {rf.get_params()}")

    fig, ax = plt.subplots()
    forest_importances.plot.bar(yerr=std, ax=ax)
    ax.set_title("Feature importances using MDI")
    ax.set_ylabel("Mean decrease in impurity")
    fig.tight_layout()
    plt.show()


def predict_fake_samples(forest):
    """

    :param forest:
    :param data:
    :return:
    """
    df = pd.read_csv("paper_experiments/Fig-delegation_graph_metrics/aggregate_results_data.csv")
    features = [
        "Chain Length Gini",
        "Grofman Distance",
        "Guru Weight Gini",
        "Mean Competence",
        "Network Type",
        "Competence Distribution",
        "Delegation Mechanism",
    ]
    real_feature_cols = dict()
    low_comp_feature_cols = dict()
    high_comp_feature_cols = dict()

    for feature in features:
        fdata = df[feature].tolist()
        # if isinstance(fdata[0], str):
        #     fdata = [eval(x) for x in fdata]
        real_feature_cols[feature] = fdata
        low_comp_feature_cols[feature] = fdata
        high_comp_feature_cols[feature] = fdata
    low_comp_feature_cols["Mean Competence"] = [0 for _ in range(len(fdata))]
    high_comp_feature_cols["Mean Competence"] = [1 for _ in range(len(fdata))]

    # get real predictions
    for feature in ["Network Type", "Competence Distribution", "Delegation Mechanism"]:
        le = preprocessing.LabelEncoder()
        le.fit(real_feature_cols[feature])
        print(f"Classes: {le.classes_}")
        real_feature_cols[feature] = le.transform(real_feature_cols[feature])

    x = np.asarray([list(val) for key, val in real_feature_cols.items()])
    x = np.transpose(x)
    # Get target variable data
    y_label = "Optimal Alpha"
    y = df[y_label].to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.33)
    real_preds = rf.predict(X_test)

    # get low competence predictions
    for feature in ["Network Type", "Competence Distribution", "Delegation Mechanism"]:
        le = preprocessing.LabelEncoder()
        le.fit(low_comp_feature_cols[feature])
        print(f"Classes: {le.classes_}")
        low_comp_feature_cols[feature] = le.transform(low_comp_feature_cols[feature])

    x = np.asarray([list(val) for key, val in low_comp_feature_cols.items()])
    x = np.transpose(x)
    # Get target variable data
    y_label = "Optimal Alpha"
    y = df[y_label].to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.33)
    low_preds = rf.predict(X_test)

    # get high competence predictions
    for feature in ["Network Type", "Competence Distribution", "Delegation Mechanism"]:
        le = preprocessing.LabelEncoder()
        le.fit(high_comp_feature_cols[feature])
        print(f"Classes: {le.classes_}")
        high_comp_feature_cols[feature] = le.transform(high_comp_feature_cols[feature])

    x = np.asarray([list(val) for key, val in high_comp_feature_cols.items()])
    x = np.transpose(x)
    # Get target variable data
    y_label = "Optimal Alpha"
    y = df[y_label].to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.33)
    high_preds = rf.predict(X_test)

    print(f"Real mean: {np.mean(real_preds)}")
    print(f"low comp mean: {np.mean(low_preds)}")
    print(f"high comp mean: {np.mean(high_preds)}")


rf, feature_names = learn_optimal_alpha()
# predict_fake_samples(rf)
plot_feature_importances(rf, feature_names)
