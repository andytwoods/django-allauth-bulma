import pytest
from allauth.account.models import EmailAddress
from allauth.mfa.models import Authenticator
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.contrib.messages.middleware import MessageMiddleware
from django.contrib.sessions.middleware import SessionMiddleware
from django.urls import reverse

from allauth_bulma.adapters import PasskeyNudgeAccountAdapter

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"


def make_user(email):
    user = get_user_model().objects.create_user(username=email, email=email, password=PASSWORD)
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=True)
    return user


def test_password_login_without_passkey_nudges(client, settings):
    settings.ACCOUNT_ADAPTER = "allauth_bulma.adapters.PasskeyNudgeAccountAdapter"
    make_user("nokey@example.org")

    response = client.post(
        reverse("account_login"), {"login": "nokey@example.org", "password": PASSWORD}, follow=True
    )

    msgs = [str(m) for m in get_messages(response.wsgi_request)]
    nudges = [m for m in msgs if "Add a passkey" in m]
    assert nudges and reverse("mfa_add_webauthn") in nudges[0]


def _adapter_request(rf, user):
    request = rf.get("/")
    SessionMiddleware(lambda r: None).process_request(request)
    MessageMiddleware(lambda r: None).process_request(request)
    request.user = user
    return request


def _post_login(request, user):
    PasskeyNudgeAccountAdapter(request).post_login(
        request,
        user,
        email_verification="optional",
        signal_kwargs=None,
        email=None,
        signup=False,
        redirect_url=None,
    )


def test_login_with_passkey_does_not_nudge(rf):
    # The full password-login flow can't be exercised here: a WebAuthn
    # authenticator diverts login to a 2FA challenge that parses the (fake)
    # credential. Call the adapter hook directly instead.
    user = make_user("haskey@example.org")
    Authenticator.objects.create(user=user, type=Authenticator.Type.WEBAUTHN, data={})

    request = _adapter_request(rf, user)
    _post_login(request, user)

    # allauth's own "signed in" message is fine; just no nudge.
    assert not any("passkey" in str(m) for m in get_messages(request))


def test_no_nudge_when_passkey_login_disabled(rf, settings):
    settings.MFA_PASSKEY_LOGIN_ENABLED = False
    user = make_user("nokey2@example.org")

    request = _adapter_request(rf, user)
    _post_login(request, user)

    assert not any("passkey" in str(m) for m in get_messages(request))
