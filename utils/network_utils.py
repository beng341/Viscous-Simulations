import networkx as nx
import os
import time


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

    # get file name for network
    network_name = f"{network.name}-{len(network.nodes)}-{int(time.time()*10000)}.txt"

    network_name = os.path.join(path, network_name)
    network_name = os.path.abspath(network_name)

    f1 = open(network_name, "w")
    f1.write(network_string)
    f1.close()



if __name__ == "__main__":
    all_n = [10, 10, 10, 100, 100, 100]
    all_args = [(0.2, ), (0.4, ), (0.6, ), (0.2, ), (0.4, ), (0.6, )]
    repetitions = 3

    networks = generate_many_networks(network_type="ER",
                                      all_n=all_n,
                                      all_args=all_args,
                                      networks_per_param_set=repetitions)

    for network in networks:
        filename = f"{network.name}-{len(network.nodes)}"

        save_network_to_file(path="data/generated", network=network)
    print(networks)