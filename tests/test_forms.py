import pytest
from django.contrib.auth import get_user_model

from allauth_bulma.forms import PasskeyFirstAddWebAuthnForm

pytestmark = pytest.mark.django_db


def test_passwordless_defaults_to_ticked():
    user = get_user_model().objects.create_user(username="andy", password="pw12345678")
    form = PasskeyFirstAddWebAuthnForm(user=user)
    assert form.fields["passwordless"].initial is True
    assert "checked" in str(form["passwordless"])
