class SportNotImplementedError(Exception):
    def __init__(self, message):
        super().__init__(message)


# Error message per il token bwin
class TokenNotFoundError(Exception):
    def __init__(self, message):
        super().__init__(message)
