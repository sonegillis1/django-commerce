from django.utils.translation import gettext_lazy as _

class ErrorDetail:
    def __init__(self, message, code):
        self.message = _(message)
        self.code = code

    def __str__(self):
        return str(self.message)

    def __repr__(self):
        return f"ErrorDetail(message={self.message!r}, code={self.code!r})"