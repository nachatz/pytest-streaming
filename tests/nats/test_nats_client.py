import asyncio
import time

import pytest
from nats.errors import NoServersError
from nats.js import JetStreamContext
from pytest_mock import MockerFixture

from pytest_streaming.nats._models import StreamMeta
from pytest_streaming.nats.client import NATSClientWrapper
from pytest_streaming.nats.client import connect
from pytest_streaming.nats.client import parse_servers
from tests.nats.enums import NATSStreamName
from tests.settings import NATSTestSettings

UNREACHABLE_SERVER = "nats://localhost:4999"


class TestStreamMeta:
    def test_default_subjects(self) -> None:
        assert StreamMeta(name="events").subjects == ["events.>"]

    def test_explicit_subjects(self) -> None:
        assert StreamMeta(name="events", subjects=["a.*", "b"]).subjects == ["a.*", "b"]


class TestParseServers:
    @pytest.mark.parametrize(
        ("servers", "expected"),
        [
            ("nats://a:4222", ["nats://a:4222"]),
            ("nats://a:4222,nats://b:4222", ["nats://a:4222", "nats://b:4222"]),
            (" nats://a:4222 , nats://b:4222, ", ["nats://a:4222", "nats://b:4222"]),
            ("", []),
        ],
    )
    def test_parse_servers(self, servers: str, expected: list[str]) -> None:
        assert parse_servers(servers) == expected


class TestConnect:
    async def test_connect(self, nats_settings: NATSTestSettings) -> None:
        client = await connect(nats_settings.servers)
        assert client.is_connected
        await client.close()

    async def test_connect_unreachable_server_fails_fast(self) -> None:
        start = time.monotonic()
        with pytest.raises(NoServersError):
            await connect(UNREACHABLE_SERVER)
        assert time.monotonic() - start < 10

    async def test_connect_tries_each_server(self, nats_settings: NATSTestSettings, mocker: MockerFixture) -> None:
        # nats-py shuffles the servers, so keep the unreachable one first
        mocker.patch("nats.aio.client.shuffle")
        client = await connect(f"{UNREACHABLE_SERVER}, {nats_settings.servers}")
        assert client.is_connected
        await client.close()


@pytest.mark.usefixtures("clean_streams")
class TestNATSClientWrapper:
    streams = [StreamMeta(name=NATSStreamName.CLIENT_STREAM_ONE), StreamMeta(name=NATSStreamName.CLIENT_STREAM_TWO)]

    def test_setup_and_delete_testing_streams(self, nats_client: NATSClientWrapper) -> None:
        names = {stream.name for stream in self.streams}
        assert names.isdisjoint(nats_client.list_streams())

        nats_client.setup_testing_streams(streams=self.streams)
        assert names.issubset(nats_client.list_streams())

        nats_client.delete_testing_streams(streams=self.streams)
        assert names.isdisjoint(nats_client.list_streams())

    def test_setup_testing_streams_removes_old_messages(self, nats_client: NATSClientWrapper) -> None:
        stream = self.streams[0]
        nats_client.setup_testing_streams(streams=[stream])

        async def _publish(js: JetStreamContext) -> int:
            await js.publish(f"{stream.name}.created", b"test")
            return await _count(js)

        async def _count(js: JetStreamContext) -> int:
            return (await js.stream_info(stream.name)).state.messages

        assert nats_client._run(_publish) == 1
        nats_client.setup_testing_streams(streams=[stream])
        assert nats_client._run(_count) == 0

    def test_setup_testing_streams_moves_subjects_between_streams(self, nats_client: NATSClientWrapper) -> None:
        one, two = self.streams
        nats_client.setup_testing_streams(streams=self.streams)
        nats_client.setup_testing_streams(
            streams=[StreamMeta(name=one.name, subjects=two.subjects), StreamMeta(name=two.name, subjects=one.subjects)]
        )
        assert {one.name, two.name}.issubset(nats_client.list_streams())

    def test_current_event_loop_is_kept(self, nats_client: NATSClientWrapper) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            nats_client.list_streams()
            assert asyncio.get_event_loop() is loop
        finally:
            asyncio.set_event_loop(None)
            loop.close()
