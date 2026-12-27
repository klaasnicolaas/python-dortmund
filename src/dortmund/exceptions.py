"""Exceptions for Dortmund."""


class ODPDortmundError(Exception):
    """Generic Dortmund exception."""


class ODPDortmundConnectionError(ODPDortmundError):
    """Dortmund connection exception."""
