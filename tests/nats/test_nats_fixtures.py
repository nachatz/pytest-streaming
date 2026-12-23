import pytest
from pytest import Pytester


@pytest.mark.usefixtures("clean_streams")
class TestNATSFixtures:
    def test_nats_marker_fixture(self, pytester: Pytester) -> None:
        pytester.copy_example("test_nats_fixtures.py")
        result = pytester.runpytest("-k", "test_nats_marker_fixture")
        result.assert_outcomes(passed=1)

    def test_nats_client_fixture(self, pytester: Pytester) -> None:
        pytester.copy_example("test_nats_fixtures.py")
        result = pytester.runpytest("-k", "test_nats_client_fixture")
        result.assert_outcomes(passed=1)

    def test_nats_jetstream_fixture(self, pytester: Pytester) -> None:
        pytester.copy_example("test_nats_fixtures.py")
        result = pytester.runpytest("-k", "test_nats_jetstream_fixture")
        result.assert_outcomes(passed=1)
