import re


class TopicMeta:
    def __init__(self, topic_name: str, tenant: str, namespace: str):
        self.topic_name = topic_name
        self.tenant = tenant
        self.namespace = namespace

    @property
    def path(self) -> str:
        return f"persistent/{self.tenant}/{self.namespace}/{self.topic_name}"

    @property
    def long(self) -> str:
        return f"persistent://{self.tenant}/{self.namespace}/{self.topic_name}"

    @property
    def short(self) -> str:
        return self.topic_name

    def matches(self, found_topic: str) -> bool:
        """Whether a full topic name from the admin API is this topic or one of its partitions."""
        return re.fullmatch(rf"{re.escape(self.long)}(-partition-\d+)?", found_topic) is not None
