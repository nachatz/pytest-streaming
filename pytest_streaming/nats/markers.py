from contextlib import contextmanager
from enum import StrEnum
from typing import Any
from typing import Generator
from typing import cast

from pytest_streaming.abstracts.markers import BaseMarker
from pytest_streaming.config import Configuration
from pytest_streaming.config import Defaults
from pytest_streaming.nats._models import StreamMeta
from pytest_streaming.nats.client import NATSClientWrapper


class NATSMarkerParams(StrEnum):
    """Shared parameters across all NATS markers."""

    STREAMS = "streams=list"
    SUBJECTS = "subjects=dict"
    DELETE_AFTER = "delete_after=bool"
    SERVERS = "servers=str"

    def root(self) -> str:
        return self.value.split("=")[0]


class NATSMarker(BaseMarker):
    """Primary NATS marker for working with JetStream streams.

    This marker allows you to create and delete JetStream streams for testing purposes.
    By default, streams are recreated if they already exist.

    Attributes:
        - marker_name (str): name of the marker
        - marker_description (str): description of the marker
        - streams (list[str]): A list of JetStream stream names to create.
        - subjects (dict[str, list[str]]): Subjects to bind, by stream name. (default: `<stream>.>` for each stream)
        - delete_after (bool): If True, the streams will be deleted after the test. (default: False)
        - servers (str): Comma separated NATS server URLs. (default: from pytest.ini or Defaults.NATS_SERVERS)

    Required Parameters:
        - streams (list[str])

    Optional Parameters:
        - subjects (dict[str, list[str]])
        - delete_after (bool)
        - servers (str)

    Example:
        ```python
        @pytest.mark.nats(streams=["events", "metrics"], subjects={"metrics": ["cpu.*", "memory.*"]})
        def test_nats_streams():
            # Your test code here
            pass
        ```
    """

    marker_name: str = "nats"
    marker_description: str = "Create specified NATS JetStream streams automatically for the test."
    marker_params: list[str] = [param.value for param in NATSMarkerParams]

    @property
    def streams(self) -> list[str]:
        streams = self._param(NATSMarkerParams.STREAMS)
        if not streams or not _is_str_list(streams):
            raise ValueError("No streams specified or invalid specification (list[str]) for the nats marker")
        return cast(list[str], streams)

    @property
    def subjects(self) -> dict[str, list[str]]:
        subjects = self._param(NATSMarkerParams.SUBJECTS, default={})
        if not isinstance(subjects, dict) or not all(_is_str_list(value) for value in subjects.values()):
            raise ValueError("Invalid specification for subjects (dict[str, list[str]])")
        if unknown := set(subjects) - set(self.streams):
            raise ValueError(f"Subjects specified for streams that are not on the nats marker: {unknown}")
        return subjects

    @property
    def delete_after(self) -> bool:
        delete_after = self._param(NATSMarkerParams.DELETE_AFTER, default=Defaults.NATS_AUTO_DELETE.value)
        if not isinstance(delete_after, bool):
            raise ValueError("Invalid specification for delete_after (bool)")
        return delete_after

    @property
    def servers(self) -> str:
        servers = self._param(NATSMarkerParams.SERVERS) or self.config.getini(Configuration.NATS_SERVERS)
        if not isinstance(servers, str):
            raise ValueError("Invalid specification for servers (str)")
        return servers

    @property
    def _stream_meta(self) -> list[StreamMeta]:
        subjects = self.subjects
        return [StreamMeta(name=stream, subjects=subjects.get(stream)) for stream in self.streams]

    def _param(self, param: NATSMarkerParams, default: Any = None) -> Any:
        if not self.marker:
            raise ValueError("Marker (nats) is not set")
        return self.marker.kwargs.get(param.root(), default)

    @contextmanager
    def impl(self) -> Generator[None, None, None]:
        if not self.marker:
            yield
            return

        client = NATSClientWrapper(servers=self.servers)
        streams = self._stream_meta
        delete_after = self.delete_after

        client.setup_testing_streams(streams=streams)

        yield

        if delete_after:
            client.delete_testing_streams(streams=streams)


def _is_str_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)
