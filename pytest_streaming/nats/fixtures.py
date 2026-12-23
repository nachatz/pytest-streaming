from typing import AsyncGenerator

import pytest
import pytest_asyncio
from nats.aio.client import Client as NATSClient
from nats.js import JetStreamContext
from pytest import Config
from pytest import FixtureRequest

from pytest_streaming.nats.client import connect
from pytest_streaming.nats.markers import NATSMarker


@pytest.fixture
def streaming_nats_marker(request: FixtureRequest, pytestconfig: Config) -> NATSMarker:
    """Usable NATSMarker object

    Yields the base nats marker object that gives you access to the designated
    configurations for the individual test. See NATSMarker specification.

    Example:
        ```python
            from pytest_streaming.nats.markers import NATSMarker

            @pytest.mark.nats(streams=["events", "metrics"])
            def test_nats_streams(streaming_nats_marker: NATSMarker):
                assert streaming_nats_marker.streams == ["events", "metrics"]
        ```

    Returns:
        NATSMarker: object with all of the defined user configurations
    """
    return NATSMarker(config=pytestconfig, request=request)


@pytest_asyncio.fixture
async def streaming_nats_client(streaming_nats_marker: NATSMarker) -> AsyncGenerator[NATSClient, None]:
    """Async nats client connected to the servers configured for the given test.

    Does all of the necessary cleanup for you after the test concludes.

    Example:
        ```python
            from nats.aio.client import Client

            @pytest.mark.nats(streams=["events"])
            async def test_nats_streams(streaming_nats_client: Client):
                await streaming_nats_client.publish("events.created", b"test")
        ```

    Returns:
        nats.aio.client.Client: connected client from the base nats library
    """
    client = await connect(streaming_nats_marker.servers)
    try:
        yield client
    finally:
        await client.close()


@pytest_asyncio.fixture
async def streaming_nats_jetstream(streaming_nats_client: NATSClient) -> JetStreamContext:
    """JetStream context of the client connected for the given test.

    Example:
        ```python
            from nats.js import JetStreamContext

            @pytest.mark.nats(streams=["events"])
            async def test_nats_streams(streaming_nats_jetstream: JetStreamContext):
                ack = await streaming_nats_jetstream.publish("events.created", b"test")
                assert ack.stream == "events"
        ```

    Returns:
        nats.js.JetStreamContext: jetstream context from the base nats library
    """
    return streaming_nats_client.jetstream()
