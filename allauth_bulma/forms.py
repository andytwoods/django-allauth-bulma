from allauth.mfa.webauthn.forms import AddWebAuthnForm


class PasskeyFirstAddWebAuthnForm(AddWebAuthnForm):
    """Add-security-key form with "Passwordless" ticked by default.

    Wire up with::

        MFA_FORMS = {"add_webauthn": "allauth_bulma.forms.PasskeyFirstAddWebAuthnForm"}
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "passwordless" in self.fields:
            self.fields["passwordless"].initial = True
