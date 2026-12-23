import pytest

from pytest_streaming.nats.client import NATSClientWrapper
from tests.nats.enums import NATSStreamName
from tests.settings import NATSTestSettings


class TestNATSPlugin:
    @pytest.fixture()
    def settings(self) -> NATSTestSettings:
        return NATSTestSettings()

    @pytest.fixture()
    def nats_client(self, settings: NATSTestSettings) -> NATSClientWrapper:
        return NATSClientWrapper(settings.servers)

    def test_nats_global_create_streams(self, nats_client: NATSClientWrapper) -> None:
        streams = nats_client.list_streams()
        assert NATSStreamName.GLOBAL_STREAM_CREATE_ONE in streams
        assert NATSStreamName.GLOBAL_STREAM_CREATE_TWO in streams

    def test_nats_global_delete_streams(self, nats_client: NATSClientWrapper) -> None:
        streams = nats_client.list_streams()
        assert NATSStreamName.GLOBAL_STREAM_DELETE_ONE in streams
        assert NATSStreamName.GLOBAL_STREAM_DELETE_TWO in streams
