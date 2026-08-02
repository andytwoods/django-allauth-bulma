import pytest
from allauth.mfa.models import Authenticator
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.template import Context, Template
from django.urls import reverse

pytestmark = pytest.mark.django_db


def render_banner(rf, user):
    request = rf.get("/")
    request.user = user
    template = Template("{% load allauth_bulma %}{% passkey_nudge %}")
    return template.render(Context({"request": request}))


def test_banner_shows_for_user_without_passkey(rf):
    user = get_user_model().objects.create_user(username="andy", password="pw12345678")
    html = render_banner(rf, user)
    assert "Add a passkey" in html
    assert reverse("mfa_add_webauthn") in html


def test_banner_hidden_with_passkey(rf):
    user = get_user_model().objects.create_user(username="key", password="pw12345678")
    Authenticator.objects.create(user=user, type=Authenticator.Type.WEBAUTHN, data={})
    assert "Add a passkey" not in render_banner(rf, user)


def test_banner_hidden_for_anonymous(rf):
    assert "Add a passkey" not in render_banner(rf, AnonymousUser())


def test_banner_hidden_when_passkey_login_disabled(rf, settings):
    settings.MFA_PASSKEY_LOGIN_ENABLED = False
    user = get_user_model().objects.create_user(username="off", password="pw12345678")
    assert "Add a passkey" not in render_banner(rf, user)
