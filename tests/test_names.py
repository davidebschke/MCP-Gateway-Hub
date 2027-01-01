import pytest

from mcp_gateway_hub.names import InvalidNameError, validate_name


@pytest.mark.parametrize("name", ["a", "dev-tools", "42", "a" * 32])
def test_valid_name_is_accepted(name):
    validate_name(name)


@pytest.mark.parametrize(
    ("name", "reason"),
    [
        ("", "empty"),
        ("a" * 33, "32 characters"),
        ("My_Server", "lowercase"),
        ("dev tools", "lowercase"),
        ("büro", "lowercase"),
        ("dev/tools", "lowercase"),
        ("dev\n", "lowercase"),
        ("٣", "lowercase"),
    ],
)
def test_invalid_name_is_rejected_with_reason(name, reason):
    with pytest.raises(InvalidNameError, match=reason):
        validate_name(name)
