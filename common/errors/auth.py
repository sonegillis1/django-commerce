from .base import ErrorDetail

class AuthErrors:
    invalid_credentials = ErrorDetail("Invalid username/email or password.", 1000)
    username_or_email_required = ErrorDetail("Username or email required.", 1001)
