from pytest import Parser

from pytest_streaming.config import Configuration
from pytest_streaming.config import Defaults


def nats_addoption(parser: Parser) -> None:
    """Adds NATS options to the pytest command line."""

    parser.addini(
        Configuration.NATS_SERVERS,
        "Comma separated list of NATS server URLs",
        type="string",
        default=Defaults.NATS_SERVERS.value,
    )
