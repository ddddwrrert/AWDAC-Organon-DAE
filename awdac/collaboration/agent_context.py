from copy import deepcopy


def context(task, population, experiments):
    return deepcopy(
        {"task": task, "population": population, "experiments": experiments}
    )
