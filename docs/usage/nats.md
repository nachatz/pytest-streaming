# NATS Usage

This section describes how to use the NATS JetStream integration in `pytest-streaming` for managing streams in your tests. The plugin supports both global and per-test stream management using either `pytest.ini` configuration or test markers.

View the specification for verbose details on all usable interfaces of this [library](./../specification/nats.md)

&#160;

## NATS Marker Usage

The `@pytest.mark.nats` marker creates JetStream streams for a test and optionally deletes them afterwards.

Streams are always deleted and recreated before the test, so each test starts with empty streams. This removes any existing stream with the same name, so make sure you are targeting a test server.

### Marker Parameters

The following parameters are supported by the `nats` marker:

- `streams` (list[str], required): List of JetStream stream names to create for the test.
- `subjects` (dict, optional): List of subjects to bind to each stream, keyed by stream name. Streams without an entry use `<stream>.>`.
- `delete_after` (bool, optional): If `True`, streams are deleted after the test. Default is `False`.
- `servers` (str, optional): NATS server URL, or a comma-separated list of URLs. Defaults to the value in `pytest.ini` or the plugin default of `nats://localhost:4222`.

**Examples:**

```python
import pytest


@pytest.mark.nats(streams=["orders", "payments"])
class TestNATS:
    def test_stream_creation(self):
        # Test logic using the created streams
        pass
```

```python
import pytest


@pytest.mark.nats(
    streams=["orders", "payments"],
    subjects={"orders": ["orders.created", "orders.cancelled"]},
    delete_after=True,
    servers="nats://localhost:4222",
)
class TestNATS:
    def test_stream_creation(self):
        # "orders" has two subjects, "payments" uses the default "payments.>"
        pass
```

### PyTest.ini Options (Marker Defaults)

You can set the default server in your `pytest.ini` file. This will be used if the marker does not override it.

```ini
[pytest]
pytest_streaming_nats_servers = nats://localhost:4222
```

&#160;

## NATS Fixtures

- `streaming_nats_marker`: The `NATSMarker` for the current test, with its `streams`, `subjects`, `delete_after` and `servers`.
- `streaming_nats_client`: A NATS client connected to the marker's servers. The connection is closed after the test.
- `streaming_nats_jetstream`: The JetStream context of `streaming_nats_client`.

These fixtures only work in tests that have the `nats` marker. The client and JetStream fixtures are async, so use them in async tests with [pytest-asyncio](https://pytest-asyncio.readthedocs.io/).

**Example:**

```python
import pytest
from nats.js import JetStreamContext


@pytest.mark.asyncio
@pytest.mark.nats(streams=["orders"])
async def test_publish_and_read(streaming_nats_jetstream: JetStreamContext):
    await streaming_nats_jetstream.publish("orders.created", b"hello")

    subscription = await streaming_nats_jetstream.subscribe("orders.created")
    message = await subscription.next_msg(timeout=5)
    assert message.data == b"hello"
```

&#160;

## NATS Global Usage

You can configure global streams to be created at the start of the test session and optionally deleted at the end. This is useful for integration tests that share streams across multiple tests.

### PyTest.ini Options

Add the following options to your `pytest.ini` to manage global streams. These must use the exact keys as defined by the plugin:

- `pytest_streaming_nats_global_streams` (linelist): New-line separated list of streams to create globally. Each one uses the default subject `<stream>.>`.
- `pytest_streaming_nats_global_delete` (bool): If `True`, global streams are deleted after the session. Default is `False`.
- `pytest_streaming_nats_servers` (str): NATS server URL, or a comma-separated list of URLs. Default is `nats://localhost:4222`.

**Example:**

```ini
[pytest]
pytest_streaming_nats_global_streams =
    orders
    payments

pytest_streaming_nats_global_delete = true
pytest_streaming_nats_servers = nats://localhost:4222
```

Existing streams with these names are deleted and recreated at session start. The global delete only affects the global streams listed above.

&#160;

## Setting up NATS

### Setting up NATS locally

If you have [Docker](https://www.docker.com/) installed, you can leverage a docker compose file to bootstrap the resources needed to run this locally and in CI/CD.

Create a file called `docker-compose.yml` and paste the following within it. The `-js` flag enables JetStream, which the plugin requires.

```yaml
services:
  nats:
    image: nats:2.15
    ports: ['4222:4222']
    command: ['-js']
```

### Setting up NATS in CI/CD

The example provided is for GitHub actions, but if you are using other platforms (Jenkins, for example) the setup is mostly the same. Simply need to enable and start **NATS with JetStream** in your network.

Doing this with a GitHub action is as simple as leveraging the `docker-compose.yml` file setup in the previous step.

```yaml

name: test check
on:
  push:
    branches: [main]

  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - name: Checkout
      uses: actions/checkout

    - name: run docker-compose
      run: |
        docker compose up -d
        sleep 10s

    - name: run test
      run: |-
        # your test command
```
