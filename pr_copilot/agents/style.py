from .base import review_with_agent


def review(files):
    return review_with_agent("style", "readability defects, misleading naming, needless complexity, and maintainability risks", files)

