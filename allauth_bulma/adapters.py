"""Post-login nudge towards passkey (passwordless) sign-in.

Users who sign in with a password get a one-off message pointing at allauth's
"add passkey" page. Users who already registered a WebAuthn credential are
left alone.

Use directly:

    ACCOUNT_ADAPTER = "allauth_bulma.adapters.PasskeyNudgeAccountAdapter"

or mix into your own adapter:

    class AccountAdapter(PasskeyNudgeMixin, DefaultAccountAdapter): ...
"""

from django.apps import apps
from django.contrib import messages
from django.urls import reverse
from django.utils.html import format_html

from allauth.account.adapter import DefaultAccountAdapter


class PasskeyNudgeMixin:
    # An {url} placeholder is filled with the mfa_add_webauthn URL; override
    # this attribute (or nudge_passkey_message()) to change the copy.
    passkey_nudge_message = (
        "Make signing in easier: set up passwordless login with a passkey "
        "(fingerprint, face or device PIN) and skip your password next time. "
        '<a href="{url}">Add a passkey</a>.'
    )

    def post_login(self, request, user, **kwargs):
        response = super().post_login(request, user, **kwargs)
        if self.should_nudge_passkey(request, user):
            messages.info(request, self.nudge_passkey_message())
        return response

    def should_nudge_passkey(self, request, user) -> bool:
        if not apps.is_installed("allauth.mfa"):
            return False
        from allauth.mfa import app_settings as mfa_settings
        from allauth.mfa.models import Authenticator

        if not mfa_settings.PASSKEY_LOGIN_ENABLED:
            return False
        return not Authenticator.objects.filter(
            user=user, type=Authenticator.Type.WEBAUTHN
        ).exists()

    def nudge_passkey_message(self):
        return format_html(self.passkey_nudge_message, url=reverse("mfa_add_webauthn"))


class PasskeyNudgeAccountAdapter(PasskeyNudgeMixin, DefaultAccountAdapter):
    pass
