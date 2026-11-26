from ..collaboration.agent_context import context


def prepare(task, population, memory):
    return context(task, population, memory.recent(task, "experiment"))
