import hashlib
import json


class EvaluationCache:
    def __init__(self):
        self._data = {}

    def get(self, key):
        value = self._data.get(key)
        return json.loads(value) if value is not None else None

    def put(self, key, evaluation):
        self._data[key] = json.dumps(evaluation, allow_nan=False)


def fingerprint(source, conditions):
    payload = json.dumps([source, conditions], sort_keys=True, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()
