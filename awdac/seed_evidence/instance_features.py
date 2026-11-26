def features(metadata, expected):
    return {
        "values": {
            key: metadata[key] for key in expected if metadata.get(key) is not None
        },
        "missing": [key for key in expected if metadata.get(key) is None],
    }
