import ast
from .dependency_analyzer import dependencies


def extract(tree):
    if tree is None:
        return []
    return [
        {
            "name": node.name,
            "line": node.lineno,
            "calls": dependencies(node),
            "loops": sum(
                isinstance(item, (ast.For, ast.While, ast.AsyncFor, ast.comprehension))
                for item in ast.walk(node)
            ),
        }
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
