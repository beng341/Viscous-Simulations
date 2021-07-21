import configparser
import ast

def read_network_file(filename):
    """
    Load a file that contains a list of edges describing a particular network.
    Assumes the file has one edge per line, formatted as two node indices; "0 1" is an edge from 0 to 1
    :param filename: path+name of the file
    :return: List of edges that can be used to construct an nx.DiGraph
    """
    file = open(filename, "r")
    edges = []
    for line in file.readlines():
        nodes = line.split(" ")
        edges.append(tuple([int(node) for node in nodes]))

    return edges


def read_config_file(filename):
    """
    Load a config file formatted according to Python's confiparser standard. Return it as a dictionary.
    Not the most elegant solution, new values in the config file must be mapped to a type in the data dict.
    :param filename:
    :return:
    """
    config = configparser.ConfigParser()
    config.read(filename)

    data = dict()
    data["network_type"] = str(config["ELECTION"]["network_type"])
    data["network_args"] = ast.literal_eval(config["ELECTION"]["network_args"])
    data["network_path"] = str(config["ELECTION"]["network_path"])
    data["competencies_dist"] = str(config["ELECTION"]["competencies_dist"])
    data["competencies_args"] = ast.literal_eval(config["ELECTION"]["competencies_args"])
    data["delegation_mech"] = str(config["ELECTION"]["delegation_mech"])
    data["delegation_args"] = ast.literal_eval(config["ELECTION"]["delegation_args"])
    data["num_samples"] = ast.literal_eval(config["ELECTION"]["num_samples"])

    data["trials"] = int(config["EXPERIMENT"]["trials"])
    data["num_voters"] = int(config["EXPERIMENT"]["num_voters"])
    data["calculate_direct_prob"] = ast.literal_eval(config["EXPERIMENT"]["calculate_direct_prob"])
    data["calculate_liquid_prob"] = ast.literal_eval(config["EXPERIMENT"]["calculate_liquid_prob"])
    data["calculate_sortition_prob"] = ast.literal_eval(config["EXPERIMENT"]["calculate_sortition_prob"])

    return data
