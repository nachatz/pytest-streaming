from pytest import Config
from pytest import Parser
from pytest import Session

from pytest_streaming.config import Configuration
from pytest_streaming.config import Defaults
from pytest_streaming.nats._models import StreamMeta
from pytest_streaming.nats.client import NATSClientWrapper


def nats_addoption(parser: Parser) -> None:
    """Adds NATS options to the pytest command line."""

    parser.addini(
        Configuration.NATS_GLOBAL_STREAMS,
        "Newline separated list of global NATS JetStream streams to create at session start",
        type="linelist",
        default=[],
    )

    parser.addini(
        Configuration.NATS_GLOBAL_DELETE,
        "Whether to delete global NATS JetStream streams after session finishes",
        type="bool",
        default=Defaults.NATS_AUTO_DELETE.value,
    )

    parser.addini(
        Configuration.NATS_SERVERS,
        "Comma separated list of NATS server URLs",
        type="string",
        default=Defaults.NATS_SERVERS.value,
    )


def nats_sessionstart(session: Session) -> None:
    """Creates global NATS JetStream streams if specified."""
    config: Config = session.config
    servers = config.getini(Configuration.NATS_SERVERS)
    global_streams = config.getini(Configuration.NATS_GLOBAL_STREAMS)

    if not global_streams:
        return

    client = NATSClientWrapper(servers=servers)
    client.setup_testing_streams(streams=[StreamMeta(name=stream) for stream in global_streams])


def nats_sessionfinish(session: Session) -> None:
    """Deletes global NATS JetStream streams if configured."""
    config: Config = session.config
    servers = config.getini(Configuration.NATS_SERVERS)
    global_streams = config.getini(Configuration.NATS_GLOBAL_STREAMS)
    cleanup_global = config.getini(Configuration.NATS_GLOBAL_DELETE)

    if not cleanup_global or not global_streams:
        return

    client = NATSClientWrapper(servers=servers)
    client.delete_testing_streams(streams=[StreamMeta(name=stream) for stream in global_streams])
