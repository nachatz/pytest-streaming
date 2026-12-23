import pytest
from nats.aio.client import Client
from nats.js import JetStreamContext

from pytest_streaming.nats.markers import NATSMarker
from tests.nats.enums import NATSStreamName


class TestNATSFixture:
    @pytest.mark.nats(
        streams=[NATSStreamName.FIXTURE_MARKER_STREAM_ONE, NATSStreamName.FIXTURE_MARKER_STREAM_TWO], delete_after=True
    )
    def test_nats_marker_fixture(self, streaming_nats_marker: NATSMarker) -> None:
        assert streaming_nats_marker.streams == [
            NATSStreamName.FIXTURE_MARKER_STREAM_ONE,
            NATSStreamName.FIXTURE_MARKER_STREAM_TWO,
        ]
        assert streaming_nats_marker.delete_after

    @pytest.mark.asyncio
    @pytest.mark.nats(streams=[NATSStreamName.FIXTURE_MARKER_STREAM_ONE])
    async def test_nats_client_fixture(self, streaming_nats_client: Client) -> None:
        subject = f"{NATSStreamName.FIXTURE_MARKER_STREAM_ONE}.created"
        subscription = await streaming_nats_client.subscribe(subject)
        await streaming_nats_client.publish(subject, b"test")

        msg = await subscription.next_msg()
        assert isinstance(streaming_nats_client, Client)
        assert msg.data == b"test"

    @pytest.mark.asyncio
    @pytest.mark.nats(streams=[NATSStreamName.FIXTURE_MARKER_STREAM_ONE])
    async def test_nats_jetstream_fixture(self, streaming_nats_jetstream: JetStreamContext) -> None:
        subject = f"{NATSStreamName.FIXTURE_MARKER_STREAM_ONE}.created"
        ack = await streaming_nats_jetstream.publish(subject, b"test")
        subscription = await streaming_nats_jetstream.subscribe(subject)

        msg = await subscription.next_msg()
        assert isinstance(streaming_nats_jetstream, JetStreamContext)
        assert ack.stream == NATSStreamName.FIXTURE_MARKER_STREAM_ONE
        assert msg.data == b"test"
