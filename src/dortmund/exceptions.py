"""Exceptions for Dortmund."""


class DortmundError(Exception):
    """Generic Dortmund exception."""


class DortmundConnectionError(DortmundError):
    """Dortmund connection exception."""
