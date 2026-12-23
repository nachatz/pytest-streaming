class StreamMeta:
    """JetStream stream used for testing.

    A stream is the JetStream analog of a topic. It persists every message published
    on the subjects bound to it, which default to `<name>.>`.
    """

    def __init__(self, name: str, subjects: list[str] | None = None) -> None:
        self.name = name
        self.subjects = subjects if subjects is not None else [f"{name}.>"]
