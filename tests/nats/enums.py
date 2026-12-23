from enum import StrEnum


class NATSStreamName(StrEnum):
    """Streams used across example and source testing."""

    GLOBAL_STREAM_CREATE_ONE = "pytest-streaming-nats-global-create-stream-1"
    GLOBAL_STREAM_CREATE_TWO = "pytest-streaming-nats-global-create-stream-2"
    GLOBAL_STREAM_DELETE_ONE = "pytest-streaming-nats-global-delete-stream-1"
    GLOBAL_STREAM_DELETE_TWO = "pytest-streaming-nats-global-delete-stream-2"

    CLIENT_STREAM_ONE = "pytest-streaming-nats-client-stream-1"
    CLIENT_STREAM_TWO = "pytest-streaming-nats-client-stream-2"

    MARKER_STREAM_CREATE_ONE = "pytest-streaming-nats-marker-create-stream-1"
    MARKER_STREAM_CREATE_TWO = "pytest-streaming-nats-marker-create-stream-2"
    MARKER_STREAM_DELETE_ONE = "pytest-streaming-nats-marker-delete-stream-1"
    MARKER_STREAM_DELETE_TWO = "pytest-streaming-nats-marker-delete-stream-2"

    FIXTURE_MARKER_STREAM_ONE = "pytest-streaming-nats-fixture-marker-stream-1"
    FIXTURE_MARKER_STREAM_TWO = "pytest-streaming-nats-fixture-marker-stream-2"
