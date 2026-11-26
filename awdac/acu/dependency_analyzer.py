import ast


def dependencies(node):
    return sorted(
        {
            ast.unparse(call.func)
            for call in ast.walk(node)
            if isinstance(call, ast.Call)
        }
    )
