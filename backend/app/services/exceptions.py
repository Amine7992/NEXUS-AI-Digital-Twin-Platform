"""Domain-level errors. Routes translate these to HTTP responses — services
stay free of any FastAPI/HTTP dependency so they're testable in isolation."""


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


class NotFound(Exception):
    pass


class InvalidOperation(Exception):
    pass
