"""Binance Futures testnet client factory."""

import os
import logging

from binance.client import Client
from dotenv import load_dotenv

log = logging.getLogger(__name__)

_TESTNET_FUTURES_URL = "https://testnet.binancefuture.com/fapi"


class MissingCredentialsError(EnvironmentError):
    """Raised when API credentials are absent from the environment."""


def _load_credentials() -> tuple[str, str]:
    load_dotenv()
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")

    if not api_key or not api_secret:
        raise MissingCredentialsError(
            "API_KEY and API_SECRET must be set in .env or the environment"
        )
    return api_key, api_secret


def create_futures_client() -> Client:
    """Return a configured Binance testnet futures client.

    Loads credentials from .env on first call and points the
    client at the futures testnet endpoint.
    """
    api_key, api_secret = _load_credentials()

    client = Client(api_key, api_secret)
    client.FUTURES_URL = _TESTNET_FUTURES_URL

    log.info("Futures testnet client initialised")
    return client