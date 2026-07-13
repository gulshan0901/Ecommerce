from .base import review_with_agent


def review(files, house_rules=""):
    return review_with_agent("architecture", "dependency boundaries, layering, coupling, state ownership, and explicit house-rule violations", files, house_rules)

