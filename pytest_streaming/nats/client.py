import asyncio
from collections.abc import Awaitable
from collections.abc import Callable
from typing import TypeVar

from nats.aio.client import Client as NATSClient
from nats.js import JetStreamContext
from nats.js.errors import NotFoundError

from pytest_streaming.nats._models import StreamMeta

T = TypeVar("T")

CONNECTION_TIMEOUT_SECONDS: int = 2

# Every server is tried once more than this. Zero and below make nats-py retry forever.
MAX_RECONNECT_ATTEMPTS: int = 1


def parse_servers(servers: str) -> list[str]:
    """Split a comma separated string of NATS server URLs."""
    return [server.strip() for server in servers.split(",") if server.strip()]


async def connect(servers: str) -> NATSClient:
    """Connect to the first available server, failing within seconds if there is none.

    Args:
        servers: comma separated NATS server URLs
    """
    client = NATSClient()
    await client.connect(
        servers=parse_servers(servers),
        connect_timeout=CONNECTION_TIMEOUT_SECONDS,
        max_reconnect_attempts=MAX_RECONNECT_ATTEMPTS,
        reconnect_time_wait=0,
    )
    return client


class NATSClientWrapper:
    """Synchronous JetStream client for managing the streams used in tests.

    Each call opens its own connection and event loop, so nothing is left running
    while a test executes.
    """

    def __init__(self, servers: str) -> None:
        self.servers = servers

    def list_streams(self) -> list[str]:
        async def _list(js: JetStreamContext) -> list[str]:
            return [info.config.name for info in await js.streams_info() if info.config.name]

        return self._run(_list)

    def setup_testing_streams(self, streams: list[StreamMeta]) -> None:
        async def _setup(js: JetStreamContext) -> None:
            # Delete everything first, as a stale stream may hold the subjects of another one
            await self._delete_streams(js, streams)
            for stream in streams:
                await js.add_stream(name=stream.name, subjects=stream.subjects)

        self._run(_setup)

    def delete_testing_streams(self, streams: list[StreamMeta]) -> None:
        async def _delete(js: JetStreamContext) -> None:
            await self._delete_streams(js, streams)

        self._run(_delete)

    @staticmethod
    async def _delete_streams(js: JetStreamContext, streams: list[StreamMeta]) -> None:
        for stream in streams:
            try:
                await js.delete_stream(stream.name)
            except NotFoundError:
                pass

    def _run(self, operation: Callable[[JetStreamContext], Awaitable[T]]) -> T:
        async def _connected() -> T:
            client = await connect(self.servers)
            try:
                return await operation(client.jetstream())
            finally:
                await client.close()

        # Unlike asyncio.run, a runner with its own loop factory leaves the current event loop untouched
        with asyncio.Runner(loop_factory=asyncio.new_event_loop) as runner:
            return runner.run(_connected())
