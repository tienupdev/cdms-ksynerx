"""Exceptions related to inventory change conflicts"""


class MissingBaselineException(Exception):
    pass


class StaleException(Exception):
    pass


class UnchangedException(Exception):
    pass


class DuplicateException(Exception):
    pass
