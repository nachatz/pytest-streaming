from enum import StrEnum


class NATSStreamName(StrEnum):
    """Streams used across example and source testing."""

    CLIENT_STREAM_ONE = "pytest-streaming-nats-client-stream-1"
    CLIENT_STREAM_TWO = "pytest-streaming-nats-client-stream-2"
