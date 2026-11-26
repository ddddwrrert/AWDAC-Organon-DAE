from dataclasses import asdict


def report(exchange, intent):
    return {
        "direction": exchange["worker_direction"],
        "intent": asdict(intent) if intent else None,
    }
