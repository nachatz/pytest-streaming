import pytest
from pytest import Pytester

from pytest_streaming.config import Configuration
from pytest_streaming.nats.client import NATSClientWrapper
from tests.nats.enums import NATSStreamName


@pytest.mark.usefixtures("clean_streams")
class TestNATSPlugin:
    def test_global_create_streams(self, pytester: Pytester, nats_client: NATSClientWrapper) -> None:
        pytester.makeini(f"""
        [pytest]
        {Configuration.NATS_GLOBAL_STREAMS} =
            {NATSStreamName.GLOBAL_STREAM_CREATE_ONE}
            {NATSStreamName.GLOBAL_STREAM_CREATE_TWO}
        """)
        pytester.copy_example("test_nats_plugin.py")
        result = pytester.runpytest("-k", "test_nats_global_create_streams")
        result.assert_outcomes(passed=1)

        # no auto delete by default
        streams = nats_client.list_streams()
        assert NATSStreamName.GLOBAL_STREAM_CREATE_ONE in streams
        assert NATSStreamName.GLOBAL_STREAM_CREATE_TWO in streams

    def test_global_delete_streams(self, pytester: Pytester, nats_client: NATSClientWrapper) -> None:
        pytester.makeini(f"""
        [pytest]
        {Configuration.NATS_GLOBAL_STREAMS} =
            {NATSStreamName.GLOBAL_STREAM_DELETE_ONE}
            {NATSStreamName.GLOBAL_STREAM_DELETE_TWO}

        {Configuration.NATS_GLOBAL_DELETE} = True
        """)
        pytester.copy_example("test_nats_plugin.py")
        result = pytester.runpytest("-k", "test_nats_global_delete_streams")
        result.assert_outcomes(passed=1)

        streams = nats_client.list_streams()
        assert NATSStreamName.GLOBAL_STREAM_DELETE_ONE not in streams
        assert NATSStreamName.GLOBAL_STREAM_DELETE_TWO not in streams
