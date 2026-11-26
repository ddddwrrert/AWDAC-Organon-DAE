def report(identifier, agent, worker, packet, diagnostic, validation, budget):
    return {
        "id": identifier,
        "agent": agent,
        "worker": worker,
        "seed_evidence": packet,
        "diagnosis": diagnostic,
        "hypothesis": validation,
        "budget": budget,
    }
