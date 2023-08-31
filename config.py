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
    all_params["liquid"] = _liquid_config(config)
    all_params["direct"] = _direct_config(config)
    all_params["sortition"] = _sortition_config(config)
    all_params["annealing"] = _annealing_config(config)

    return all_params, config


def _experiment_config(config):
    """
    Parse the "experiment" section of the given config file data.
    :param config: Result of reading from a ConfigParser
    :return:
    """
    results = dict()
    s = config.get("experiment", "experiment_name", fallback="unnamed")
    results["experiment_name"] = ast.literal_eval(config.get("experiment", "experiment_name", fallback="unnamed"))
    results["trials"] = ast.literal_eval(config.get("experiment", "trials", fallback="10"))
    results["num_voters"] = ast.literal_eval(config.get("experiment", "num_voters", fallback="100"))
    results["calculate_direct_prob"] = config.getboolean("experiment", "calculate_direct_prob", fallback=False)
    results["calculate_liquid_prob"] = config.getboolean("experiment", "calculate_liquid_prob", fallback=False)
    results["calculate_sortition_prob"] = config.getboolean("experiment", "calculate_sortition_prob", fallback=False)

    return results


def _output_config(config):
    """

    :param config:
    :return:
    """
    results = dict()
    results["output_path"] = ast.literal_eval(config.get("output", "output_path", fallback="results"))
    results["direct_acc"] = ast.literal_eval(config.get("output", "direct_acc", fallback="False"))
    results["liquid_acc"] = ast.literal_eval(config.get("output", "liquid_acc", fallback="False"))
    results["sortition_acc"] = ast.literal_eval(config.get("output", "sortition_acc", fallback="False"))
    results["annealing_acc"] = ast.literal_eval(config.get("output", "annealing_acc", fallback="False"))
    results["num_gurus"] = ast.literal_eval(config.get("output", "num_gurus", fallback="False"))
    results["competency_variance"] = ast.literal_eval(config.get("output", "competency_variance", fallback="False"))
    results["cpu_time_ms"] = ast.literal_eval(config.get("output", "cpu_time_ms", fallback="False"))
    results["chain_length"] = ast.literal_eval(config.get("output", "chain_length", fallback="False"))
    results["delegation_cost"] = ast.literal_eval(config.get("output", "delegation_cost", fallback="True"))
    results["max_guru_weight"] = ast.literal_eval(config.get("output", "max_guru_weight", fallback="True"))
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
    results["network_type"] = ast.literal_eval(config.get("election", "network_type"))
    results["network_args"] = ast.literal_eval(config.get("election", "network_args", fallback="[]"))
    results["network_path"] = ast.literal_eval(config.get("election", "network_path", fallback="None"))
    results["competencies_dist"] = ast.literal_eval(config.get("election", "competencies_dist", fallback="uniform"))
    results["competencies_args"] = ast.literal_eval(config.get("election", "competencies_args", fallback="[0.5, 1]"))
    results["direct_participation_chance"] = ast.literal_eval(config.get("election", "direct_participation_chance", fallback="None"))
    results["competence_placement"] = ast.literal_eval(config.get("election", "competence_placement", fallback="random"))

    return results


def _liquid_config(config):
    """

    :param config:
    :return:
    """
    results = dict()
    results["delegation_mech"] = ast.literal_eval(config.get("liquid", "delegation_mech", fallback="random"))
    results["delegation_args"] = ast.literal_eval(config.get("liquid", "delegation_args", fallback="[]"))
    results["guru_chance"] = ast.literal_eval(config.get("liquid", "guru_chance", fallback="0.5"))
    results["viscosity"] = ast.literal_eval(config.get("liquid", "viscosity", fallback="1"))
    return results


def _direct_config(config):
    """

    :param config:
    :return:
    """
    results = dict()
    results["num_samples"] = ast.literal_eval(config.get("direct", "num_samples", fallback="10000"))
    return results


def _sortition_config(config):
    """

    :param config:
    :return:
    """
    # Previously used "sortition_amount" rather than "sortition_args". Hopefully this will allow graceful fallback
    # when using a config file that still uses "sortition_amount"
    legacy_value = "123456"

    results = dict()
    results["sortition_args"] = ast.literal_eval(config.get("sortition", "sortition_args", fallback="(0.1, )"))
    results["sortition_amount"] = ast.literal_eval(config.get("sortition", "sortition_amount", fallback="0.1"))
    results["sortition_method"] = ast.literal_eval(config.get("sortition", "sortition_method", fallback="random"))
    return results


def _annealing_config(config):
    """

    :param config:
    :return:
    """
    results = dict()
    results["use_annealing"] = ast.literal_eval(config.get("annealing", "use_annealing", fallback="False"))
    results["iterations"] = ast.literal_eval(config.get("annealing", "annealing_iterations", fallback="1000"))
    results["strategy"] = ast.literal_eval(config.get("annealing", "annealing_strategy", fallback="cooling"))
    results["score_metric"] = ast.literal_eval(config.get("annealing", "score_metric", fallback="group accuracy"))
    results["allow_guru_changes"] = ast.literal_eval(config.get("annealing", "allow_guru_changes", fallback="False"))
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
