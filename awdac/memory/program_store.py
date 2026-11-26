def entry(source, evaluation):
    if all(
        evaluation.get(key) is True for key in ("compile_ok", "run_ok", "output_ok")
    ):
        return ("program", {"source": source})
