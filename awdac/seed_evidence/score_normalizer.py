from statistics import mean, pstdev


def standardizer(reference):
    values = tuple(reference)
    if not values:
        return lambda value: None
    center, scale = mean(values), pstdev(values)
    return lambda value: (value - center) / scale if scale else None
