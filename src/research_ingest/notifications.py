class NotificationSink:
    def __init__(self):
        self.messages: list[str] = []

    def success(self, table_name: str, row_count: int) -> None:
        self.messages.append(f"SUCCESS {table_name}: {row_count} rows")

    def failure(self, table_name: str, error: Exception) -> None:
        self.messages.append(f"FAILURE {table_name}: {error}")
