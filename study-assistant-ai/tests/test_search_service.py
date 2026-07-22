import pytest

from app.services.search_service import _domain_of, _is_trusted


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://www.geeksforgeeks.org/binary-search-tree/", True),
        ("https://developer.mozilla.org/en-US/docs/Web/JavaScript", True),
        ("https://www.w3schools.com/python/", True),
        ("https://ocw.mit.edu/courses/6-006/", True),
        ("https://cs50.harvard.edu/x/2024/", True),
        ("https://www.udemy.com/course/free-python-basics/", True),
        ("https://www.udemy.com/pricing/", False),
        ("https://www.udemy.com/checkout/express/", False),
        ("https://random-blog.com/some-article", False),
        ("https://www.geeksforgeeks.org/premium/", False),
        ("https://learn.microsoft.com/en-us/training/", True),
        ("https://khanacademy.org/math", True),
    ],
)
def test_is_trusted(url, expected):
    assert _is_trusted(url) is expected


def test_domain_of_strips_www():
    assert _domain_of("https://www.example.com/path") == "example.com"
    assert _domain_of("https://example.com/path") == "example.com"
