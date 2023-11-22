import configparser
import ast


def parse_config_file(filename):
    """
    Load a config file formatted according to Python's confiparser standard. Return it as a dictionary.
    Not the most elegant solution, new values in the config file must be mapped to a type in the data dict.
    :param filename:
    :return:
    """
    config = configparser.ConfigParser()
    config.read(filename)

    all_params = dict()

    # organize param values by section of config file
    all_params["experiment"] = _experiment_config(config)
    all_params["output"] = _output_config(config)
    all_params["election"] = _election_config(config)
    all_params["delegation"] = _delegation_config(config)
    all_params["viscosity"] = _viscosity_config(config)

    return all_params, config


def _experiment_config(config):
    """
    Parse the "experiment" section of the given config file data.
    :param config: Result of reading from a ConfigParser
    :return:
    """
    results = dict()
    section_key = "experiment"
    results["experiment_name"] = ast.literal_eval(config.get(section_key, "experiment_name", fallback="unnamed"))
    results["trials"] = ast.literal_eval(config.get(section_key, "trials", fallback="10"))
    results["calculate_direct_prob"] = config.getboolean(section_key, "calculate_direct_prob", fallback=False)
    results["calculate_liquid_prob"] = config.getboolean(section_key, "calculate_liquid_prob", fallback=False)

    return results


def _output_config(config):
    """

    :param config:
    :return:
    """
    results = dict()
    section_key = "output"
    results["output_path"] = ast.literal_eval(config.get(section_key, "output_path", fallback="results"))
    results["cpu_time_ms"] = ast.literal_eval(config.get(section_key, "cpu_time_ms", fallback="False"))
    results["chain_length"] = ast.literal_eval(config.get("output", "chain_length", fallback="False"))
    results["grofman_distance"] = ast.literal_eval(config.get("output", "grofman_distance", fallback="False"))
    results["guru_weight_gini_index"] = ast.literal_eval(config.get("output", "guru_weight_gini_index", fallback="False"))
    results["guru_weight_banzhaf_index"] = ast.literal_eval(config.get("output", "guru_weight_banzhaf_index", fallback="False"))
    results["chain_length_gini_index"] = ast.literal_eval(config.get("output", "chain_length_gini_index", fallback="False"))
    results["individual_details"] = ast.literal_eval(config.get("output", "individual_details", fallback="True"))

    return results


def _election_config(config):
    """
    Parse the "election" section of the given config file data.
    :param config: Result of reading from a ConfigParser
    :param config:
    :return:
    """
    results = dict()
    section_key = "election"
    results["num_voters"] = ast.literal_eval(config.get(section_key, "num_voters", fallback="100"))
    results["voter_network_type"] = ast.literal_eval(config.get(section_key, "voter_network_type"))
    results["voter_network_args"] = ast.literal_eval(config.get(section_key, "voter_network_args", fallback="[]"))
    results["voter_network_path"] = ast.literal_eval(config.get(section_key, "voter_network_path", fallback="None"))
    results["num_samples"] = ast.literal_eval(config.get(section_key, "num_samples", fallback="10000"))
    results["competencies_dist"] = ast.literal_eval(config.get(section_key, "competencies_dist", fallback="uniform"))
    results["competencies_args"] = ast.literal_eval(config.get(section_key, "competencies_args", fallback="[0.5, 1]"))

    return results


def _delegation_config(config):
    """

    :param config:
    :return:
    """
    results = dict()
    section_key = "delegation"
    results["delegation_mech"] = ast.literal_eval(config.get(section_key, "delegation_mech", fallback="random"))
    results["delegation_args"] = ast.literal_eval(config.get(section_key, "delegation_args", fallback="[]"))
    results["guru_chance"] = ast.literal_eval(config.get(section_key, "guru_chance", fallback="0.5"))
    return results


def _viscosity_config(config):
    """

    :param config:
    :return:
    """
    results = dict()
    section_key = "viscosity"
    results["skip_delegation"] = ast.literal_eval(config.get(section_key, "skip_delegation", fallback="True"))
    results["find_optimal_alpha"] = ast.literal_eval(config.get(section_key, "find_optimal_alpha", fallback="True"))
    results["num_alphas_to_test"] = ast.literal_eval(config.get(section_key, "num_alphas_to_test", fallback="101"))
    results["optimal_alpha_search_trials"] = ast.literal_eval(config.get(section_key, "optimal_alpha_search_trials", fallback="10"))
    results["alpha"] = ast.literal_eval(config.get(section_key, "alpha", fallback="1"))
    results["delegation_graph_type"] = ast.literal_eval(config.get(section_key, "delegation_graph_type", fallback="stars_and_chains"))
    results["delegation_graph_args"] = ast.literal_eval(config.get(section_key, "delegation_graph_args", fallback="[]"))
    results["competence_placement_method"] = ast.literal_eval(config.get(section_key, "competence_placement_method", fallback="random"))
    return results


def all_experiment_params_from_config_data(config_data):
    """

    :param config_data: Single dict containing data required to initialize all experiments specified by the config file
    that was read.
    :return: List with each element containing complete configuration data for a single experiment
    """

    # each element of param_dict should be a dict corresponding to the values in a single section of the config file
    # first "flatten" that dict, then get all combinations of values, then "unflatten" each result_accuracy dict

    # identify all the parameters that are lists and will therefore lead to multiple experiments
    multi_value_params, single_value_params = _flatten_multiparam_dict(config_data)

    # create new dict with all single_value_params and each combination of single values from multi_value_params
    if len(multi_value_params) > 0:
        import itertools
        keys, values = zip(*multi_value_params.items())
        values = [sorted(v) for v in values]
        all_combos = [dict(zip(keys, v)) for v in itertools.product(*values)]
    else:
        # if each param has only a single value
        all_combos = [single_value_params]

    # want list of changed variables: [trials, num_voters] and pairs of values: [(2, 10), (3, 10), (2, 100), (3, 100)]

    complete_param_dicts = []
    for single_param_combo in all_combos:
        all_params_combo = {**single_value_params, **single_param_combo}

        unflat = dict()
        # unflatten the dict to preserve the original section structure
        for (sect_key, param_key), value in all_params_combo.items():
            if sect_key not in unflat:
                unflat[sect_key] = dict()
            unflat[sect_key][param_key] = value

        complete_param_dicts.append(unflat)

    return complete_param_dicts


def _flatten_multiparam_dict(config_data):
    """
    Convert a dict read from a config file into two flattened dicts, one containing all params taking single values
    and the other containing all params containing multiple values along with all values being used.
    :param config_data:
    :return:
    """
    multi_value_params = dict()
    single_value_params = dict()
    for sect_key, sect_dict in config_data.items():
        for param_key, value in sect_dict.items():
            if isinstance(value, list):
                multi_value_params[(sect_key, param_key)] = value
            else:
                single_value_params[(sect_key, param_key)] = value
    return multi_value_params, single_value_params
