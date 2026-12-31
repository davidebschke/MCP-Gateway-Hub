from importlib import import_module, metadata


def test_installed_distribution_provides_package():
    distribution = metadata.distribution("mcp-gateway-hub")

    package = import_module("mcp_gateway_hub")

    assert distribution.version
    assert package.__file__ is not None
