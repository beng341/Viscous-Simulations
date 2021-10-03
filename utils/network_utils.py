#!/usr/bin/env python3

import networkx as nx
import os
import time
import numpy as np
import pandas as pd


def generate_single_network(network_type, num_nodes, args=()):
    """
    Generate a single network given the type and information needed to generate it.
    :param network_type:
    :param num_nodes: Number of nodes in the network. Required for all types.
    :param args: Tuple containing any additional arguments required to generate the network.
    :return:
    """
    network = None
    if network_type == "complete":
        args = (num_nodes,)
        network = nx.complete_graph(*args)
        network.name = "complete"
    elif network_type == "ER":
        args = (num_nodes,) + args
        network = nx.erdos_renyi_graph(*args)
        network.name = "ER"
    elif network_type == "BA":
        args = (num_nodes,) + args
        network = nx.barabasi_albert_graph(*args)
        network.name = "BA"

    return network


def generate_many_networks(network_type, all_n, all_args, networks_per_param_set):
    """
    Generate the specified number of networks for each list of parameters given. Give one num_nodes value for each args
    set.
    :param network_type:
    :param all_n:
    :param all_args:
    :param networks_per_param_set:
    :return:
    """
    networks = []
    for i in range(len(all_n)):
        n = all_n[i]
        args = all_args[i]

        for _ in range(networks_per_param_set):
            networks.append(generate_single_network(network_type=network_type,
                                                    num_nodes=n,
                                                    args=args))

    return networks


def sample_network(network, num_nodes, num_samples):
    """

    :param network:
    :param num_nodes:
    :param num_samples:
    :return:
    """
    from littleballoffur import MetropolisHastingsRandomWalkSampler

    sampler = MetropolisHastingsRandomWalkSampler(number_of_nodes=num_nodes)
    new_graphs = [sampler.sample(network) for _ in range(num_samples)]

    return new_graphs


def make_sampled_networks():
    """

    :return:
    """

    NUM_SAMPLES = 5
    NODES =10

    network_name = "athletes-100-nodes"
    input_network_path = "data/Larger-Networks/gemsec_facebook_dataset/athletes_edge.edges"
    output_path = "data/sampled/athletes-tiny-copy"
    edges = read_network_file(input_network_path)
    dg = nx.DiGraph()
    dg.add_edges_from(edges)

    print(f"# nodes originally: {len(dg.nodes)}")

    # convert the directed graph to undirected and ensure we are looking at only the largest connected component
    graph_to_sample = dg.to_undirected()
    Gcc = sorted(nx.connected_components(graph_to_sample), key=len, reverse=True)
    graph_to_sample = graph_to_sample.subgraph(Gcc[0])
    graph_to_sample = validate_network(graph_to_sample)

    print(f"# nodes in largest component: {len(dg.nodes)}")
    num_nodes = min(NODES, len(dg.nodes))

    sampled_networks = sample_network(graph_to_sample, num_nodes=num_nodes, num_samples=NUM_SAMPLES)
    # now we have undirected sampled networks
    # convert those to directed networks using the original digraph
    # sampled_digraphs = [dg.subgraph(list(sample.nodes)) for sample in sampled_networks]

    # for sample in sampled_digraphs:
    for idx, sample in enumerate(sampled_networks):
        sample = validate_network(sample)
        sample.name = f"sampled-{network_name}-{idx}"

        save_network_to_file(path=output_path, network=sample)

    # data_labels = ["network name", "neighbour_degree", "connectivity", "radius"]

    save_network_statistics(sampled_networks, output_path, network_name)


def save_network_statistics(networks, path, network_name):
    """
    Given
    :param networks:
    :param data_labels: List of strings corresponding to the computed network statistics
    :return:
    """

    column_labels = ["network_name"]

    all_results = []
    for idx, network in enumerate(networks):
        print(f"Computing stats for network {idx}")
        stats, labels = calculate_network_statistics(network)
        stats.insert(0, f"network-{idx}")
        all_results.append(stats)

    column_labels += labels

    df = pd.DataFrame(data=all_results, columns=column_labels)
    df.name = network_name
    df.to_csv(path + f"/{df.name}-sampled_network_statistics.csv", index=False, header=True)


def calculate_network_statistics(g):
    """
    Calculate various statistics for a given Graph. For now only focus on the undirected graph, not a directed version.
    :param g:
    :return: List containing the measures being calculated
    """
    neighbour_degrees = nx.average_neighbor_degree(g)
    neighbour_degrees = np.mean([item for key, item in neighbour_degrees.items()])

    mean_degree = np.mean([g.degree(n) for n in g.nodes])

    connectivity = nx.average_node_connectivity(g)

    cluster_coeff = np.mean([co for node, co in nx.clustering(g).items()]) 

    radius = nx.radius(g)

    diameter = nx.diameter(g)

    names = [
        "mean neighbour degree",
        "mean degree",
        "connectivity",
        "clustering coefficient",
        "radius",
        "diameter"
    ]

    return [neighbour_degrees, mean_degree, connectivity, cluster_coeff, radius, diameter], names


def validate_network(network):
    """
    Given a Graph with n nodes, relabel the nodes so that they have consecutive labels from 0:n-1.
    This may not be the case if generating networks with low attachment probability. e.g. If we are loading the edges of
    a network with 10 nodes where node 2 doesn't have any edges it will not be in the network and the network will have
    only 9 nodes which causes issues with other functions..
    :param network:
    :return:
    """
    nodes = list(network.nodes)
    nodes.sort()

    new_labels = dict()
    for i in range(len(nodes)):
        new_labels[nodes[i]] = i

    return nx.relabel_nodes(network, mapping=new_labels, copy=True)


def save_network_to_file(path, network):
    """
    Save the edge data for the given network to a file at the given directory.
    Save txt file where each line contains two integers corresponding to nodes with an edge between them.
    :param path:
    :param network:
    :return:
    """
    # network to string
    network_string = ""
    for e1, e2 in list(network.edges):
        network_string += f"{e1} {e2}\n"

        if not isinstance(network, nx.DiGraph):
            network_string += f"{e2} {e1}\n"

    # get file name for network
    network_name = f"{network.name}-{len(network.nodes)}-{int(time.time()*10000)}.edges"

    network_name = os.path.join(path, network_name)
    network_name = os.path.abspath(network_name)

    path = os.path.join(os.getcwd(), f"{path}")
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)

    f1 = open(network_name, "w")
    f1.write(network_string)
    f1.close()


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
        line = line.replace("\t", " ").rstrip()
        nodes = line.split(" ")
        edges.append(tuple([int(node) for node in nodes]))

    return edges



if __name__ == "__main__":

    make_sampled_networks()

    # all_n = [20, 50]
    # all_args = [(0.1, ), (0.1, )]
    # repetitions = 3
    #
    # networks = generate_many_networks(network_type="ER",
    #                                   all_n=all_n,
    #                                   all_args=all_args,
    #                                   networks_per_param_set=repetitions)
    #
    # for network in networks:
    #     filename = f"{network.name}-{len(network.nodes)}"
    #
    #     save_network_to_file(path="data/generated", network=network)
    # print(networks)
