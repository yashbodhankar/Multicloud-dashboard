class ScannerError(Exception):
    def __init__(self, message: str, scanner_name: str | None = None) -> None:
        self.scanner_name = scanner_name
        super().__init__(message)


class ScannerNotFoundError(ScannerError):
    pass


class ScannerValidationError(ScannerError):
    pass


class ScannerRetryableError(ScannerError):
    pass


class ScannerExecutionError(ScannerError):
    pass
