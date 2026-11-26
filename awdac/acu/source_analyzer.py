import ast


def analyze(source):
    try:
        return ast.parse(source), None
    except SyntaxError as error:
        return None, str(error)
