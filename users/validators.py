import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

class EightLetterValidator:
    """
    Validator to ensure the password is at least 8 characters long and consists only of letters.
    """
    def validate(self, password, user=None):
        if len(password) < 8:
            raise ValidationError(
                _("Password must be at least 8 letters long."),
                code='password_too_short',
            )
        if not re.match(r'^[a-zA-Z]+$', password):
            raise ValidationError(
                _("Password must contain only letters."),
                code='password_not_only_letters',
            )

    def get_help_text(self):
        return _("Your password must be at least 8 characters long and consist of only letters.")
