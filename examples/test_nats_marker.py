import pytest
from nats.aio.client import Client

from pytest_streaming.nats.client import NATSClientWrapper
from tests.nats.enums import NATSStreamName
from tests.settings import NATSTestSettings


class TestNATSMarker:
    @pytest.fixture()
    def settings(self) -> NATSTestSettings:
        return NATSTestSettings()

    @pytest.fixture()
    def nats_client(self, settings: NATSTestSettings) -> NATSClientWrapper:
        return NATSClientWrapper(settings.servers)

    @pytest.mark.nats(streams=[NATSStreamName.MARKER_STREAM_CREATE_ONE, NATSStreamName.MARKER_STREAM_CREATE_TWO])
    def test_nats_marker_stream_creation_base(self, nats_client: NATSClientWrapper) -> None:
        streams = nats_client.list_streams()
        assert NATSStreamName.MARKER_STREAM_CREATE_ONE in streams
        assert NATSStreamName.MARKER_STREAM_CREATE_TWO in streams

    @pytest.mark.nats(
        streams=[NATSStreamName.MARKER_STREAM_DELETE_ONE, NATSStreamName.MARKER_STREAM_DELETE_TWO], delete_after=True
    )
    def test_nats_marker_stream_creation_autodelete(self, nats_client: NATSClientWrapper) -> None:
        streams = nats_client.list_streams()
        assert NATSStreamName.MARKER_STREAM_DELETE_ONE in streams
        assert NATSStreamName.MARKER_STREAM_DELETE_TWO in streams

    @pytest.mark.asyncio
    @pytest.mark.nats(
        streams=[NATSStreamName.MARKER_STREAM_CREATE_ONE, NATSStreamName.MARKER_STREAM_CREATE_TWO],
        subjects={NATSStreamName.MARKER_STREAM_CREATE_TWO: ["cpu.*", "memory.*"]},
    )
    async def test_nats_marker_subjects(self, settings: NATSTestSettings) -> None:
        client = Client()
        await client.connect(settings.servers)
        try:
            js = client.jetstream()
            default = await js.publish(f"{NATSStreamName.MARKER_STREAM_CREATE_ONE}.created", b"test")
            custom = await js.publish("cpu.usage", b"test")
        finally:
            await client.close()

        # both streams are recreated for the test, so these are their first messages
        assert (default.stream, default.seq) == (NATSStreamName.MARKER_STREAM_CREATE_ONE, 1)
        assert (custom.stream, custom.seq) == (NATSStreamName.MARKER_STREAM_CREATE_TWO, 1)

    @pytest.mark.nats(delete_after=True)
    def test_nats_marker_no_streams(self) -> None:
        assert True
