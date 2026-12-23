from collections.abc import Generator

import pytest

from pytest_streaming.nats._models import StreamMeta
from pytest_streaming.nats.client import NATSClientWrapper
from tests.nats.enums import NATSStreamName


@pytest.fixture()
def clean_streams(nats_client: NATSClientWrapper) -> Generator[None, None, None]:
    """Removes every testing stream, so results never depend on an earlier run."""
    streams = [StreamMeta(name=stream) for stream in NATSStreamName]
    nats_client.delete_testing_streams(streams=streams)
    yield
    nats_client.delete_testing_streams(streams=streams)
