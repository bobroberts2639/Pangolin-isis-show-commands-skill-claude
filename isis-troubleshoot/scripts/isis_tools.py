"""
ISIS-specific pyATS API tools.

Ported directly from the user's original tools/pyats/pyats_isis_tools.py.
Each function makes a read-only REST call against a pyATS API server
(reachable via the PYATS_API_SERVER environment variable) using the
generated `pyats_client` OpenAPI client.

These functions are not meant to be imported and called from arbitrary
Python -- use scripts/pyats_cli.py as the entry point so device/interface
name normalization and JSON serialization are handled consistently.
"""

import os

from pyats_client import ApiClient, Configuration
from pyats_client.api.default_api import DefaultApi

PYATS_SERVER = os.environ.get("PYATS_API_SERVER")
configuration = Configuration(host=PYATS_SERVER)


def get_isis_interface_information(device_name: str):
    """
    Retrieves a list of ISIS interfaces for a given device and VRF.

    Args:
        device_name (str): The exact device name as known to the pyATS
            API server (e.g. "cat8000v-0"). There is currently no
            device-resolver tool -- use the name exactly as given by the
            user or as seen in prior tool output.

    Returns:
        list: A list of ISIS interfaces.
    """
    with ApiClient(configuration) as api_client:
        api_instance = DefaultApi(api_client)
        return api_instance.get_isis_interface_information(
            device_name=device_name
        )


def get_isis_neighbors(device_name: str):
    """
    Retrieves the ISIS neighbors for a given device. Neighbors that are
    down are not included in the result -- an empty/missing neighbor
    that you expected to see is itself a meaningful signal.

    Args:
        device_name (str): The exact device name as known to the pyATS
            API server.

    Returns:
        dict: A dictionary containing the ISIS neighbors information.
    """
    with ApiClient(configuration) as api_client:
        api_instance = DefaultApi(api_client)
        return api_instance.get_isis_neighbors(device_name=device_name)


def get_isis_interface_events(device_name: str):
    """
    Retrieves ISIS interface events for a given device.

    Args:
        device_name (str): The exact device name as known to the pyATS
            API server.

    Returns:
        dict: A dictionary containing the ISIS interface events.
    """
    with ApiClient(configuration) as api_client:
        api_instance = DefaultApi(api_client)
        return api_instance.get_isis_interface_events(device_name=device_name)
