class PJeClientError(Exception):
    pass

class PJeAuthError(PJeClientError):
    pass

class PJeNotFound(PJeClientError):
    pass

class PJeRateLimited(PJeClientError):  # 429
    pass

class PJeUnavailable(PJeClientError):  # 5xx/Bad Gateway
    pass

