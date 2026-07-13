from .base import review_with_agent


def review(files):
    return review_with_agent("security", "injection, authentication, authorization, secrets, unsafe input, and data exposure", files)

