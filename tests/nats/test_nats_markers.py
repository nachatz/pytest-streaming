from typing import Any

import pytest
from pytest import Config
from pytest import FixtureRequest
from pytest import Pytester

from pytest_streaming.config import Configuration
from pytest_streaming.nats.client import NATSClientWrapper
from pytest_streaming.nats.markers import NATSMarker
from tests.nats.enums import NATSStreamName


@pytest.mark.usefixtures("clean_streams")
class TestNATSMarkers:
    def test_nats_marker_stream_creation_base(self, pytester: Pytester, nats_client: NATSClientWrapper) -> None:
        pytester.copy_example("test_nats_marker.py")
        result = pytester.runpytest("-k", "test_nats_marker_stream_creation_base")
        result.assert_outcomes(passed=1)

        # no auto delete by default
        streams = nats_client.list_streams()
        assert NATSStreamName.MARKER_STREAM_CREATE_ONE in streams
        assert NATSStreamName.MARKER_STREAM_CREATE_TWO in streams

    def test_nats_marker_stream_creation_autodelete(self, pytester: Pytester, nats_client: NATSClientWrapper) -> None:
        pytester.copy_example("test_nats_marker.py")
        result = pytester.runpytest("-k", "test_nats_marker_stream_creation_autodelete")
        result.assert_outcomes(passed=1)

        # ensure auto delete
        streams = nats_client.list_streams()
        assert NATSStreamName.MARKER_STREAM_DELETE_ONE not in streams
        assert NATSStreamName.MARKER_STREAM_DELETE_TWO not in streams

    def test_nats_marker_subjects(self, pytester: Pytester) -> None:
        pytester.copy_example("test_nats_marker.py")
        result = pytester.runpytest("-k", "test_nats_marker_subjects")
        result.assert_outcomes(passed=1)

    def test_nats_marker_no_streams(self, pytester: Pytester) -> None:
        pytester.copy_example("test_nats_marker.py")
        result = pytester.runpytest("-k", "test_nats_marker_no_streams")
        result.assert_outcomes(errors=1)
        result.stdout.fnmatch_lines(["*No streams specified*"])

    def test_nats_marker_servers_from_ini(self, pytester: Pytester) -> None:
        pytester.makeini(f"""
        [pytest]
        {Configuration.NATS_SERVERS} = nats://localhost:4999
        """)
        pytester.copy_example("test_nats_marker.py")
        result = pytester.runpytest("-k", "test_nats_marker_stream_creation_base")
        result.assert_outcomes(errors=1)
        result.stdout.fnmatch_lines(["*no servers available for connection*"])

    def test_nats_marker_keeps_event_loop_usable(self, pytester: Pytester) -> None:
        pytester.makepyfile(f"""
        import asyncio

        import pytest

        marker = pytest.mark.nats(streams=["{NATSStreamName.MARKER_STREAM_CREATE_ONE}"])

        @pytest.fixture(scope="module")
        def loop():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            yield loop
            asyncio.set_event_loop(None)
            loop.close()

        @pytest.mark.asyncio
        async def test_async_before():
            await asyncio.sleep(0)

        @marker
        def test_sync_marked():
            pass

        @marker
        @pytest.mark.asyncio
        async def test_async_marked():
            await asyncio.sleep(0)

        @pytest.mark.asyncio
        async def test_async_after():
            await asyncio.sleep(0)

        def test_sync_with_own_loop(loop):
            assert asyncio.get_event_loop() is loop

        @marker
        def test_sync_marked_with_own_loop(loop):
            assert asyncio.get_event_loop() is loop
        """)
        result = pytester.runpytest()
        result.assert_outcomes(passed=6)


class TestNATSMarkerParams:
    @pytest.fixture()
    def marker(self, request: FixtureRequest, pytestconfig: Config) -> NATSMarker:
        return NATSMarker(config=pytestconfig, request=request)

    def test_servers_override(self, marker: NATSMarker) -> None:
        marker.node.add_marker(pytest.mark.nats(servers="nats://a:4222,nats://b:4222"))
        assert marker.servers == "nats://a:4222,nats://b:4222"

    def test_marker_not_set(self, marker: NATSMarker) -> None:
        with pytest.raises(ValueError, match="not set"):
            marker.streams

    @pytest.mark.parametrize(
        ("param", "value"),
        [
            ("streams", None),
            ("streams", []),
            ("streams", "events"),
            ("streams", [1]),
            ("subjects", ["events.>"]),
            ("subjects", {"events": "events.>"}),
            ("subjects", {"unknown": ["unknown.>"]}),
            ("delete_after", "yes"),
            ("servers", ["nats://a:4222"]),
        ],
    )
    def test_invalid_param(self, marker: NATSMarker, param: str, value: Any) -> None:
        marker.node.add_marker(pytest.mark.nats(**{"streams": ["events"], param: value}))
        with pytest.raises(ValueError):
            getattr(marker, param)
