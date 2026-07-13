from .base import review_with_agent


def review(files):
    return review_with_agent("test_coverage", "missing regression tests for changed behavior, boundary cases, failure paths, and security controls", files)

