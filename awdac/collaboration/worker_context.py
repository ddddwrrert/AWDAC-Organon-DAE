from copy import deepcopy


def context(task, parent, capabilities, counterexamples):
    return deepcopy(
        {
            "task": task,
            "parent": parent,
            "capabilities": capabilities,
            "counterexamples": counterexamples,
        }
    )
