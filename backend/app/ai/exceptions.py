class AIProviderError(Exception):
    """
    Base AI exception.
    """


class ModelNotSupported(AIProviderError):
    """
    Requested model is unsupported.
    """


class ProviderUnavailable(AIProviderError):
    """
    Provider unavailable.
    """