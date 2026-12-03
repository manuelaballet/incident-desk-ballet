"""Single place that defines who is an administrator in the application."""


def is_administrator(user):
    """Administrator = active account with Staff status (set in /admin/)."""
    return bool(user.is_authenticated and user.is_active and user.is_staff)