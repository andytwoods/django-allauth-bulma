import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_password_change_has_hidden_username_and_spaced_buttons(client):
    user = get_user_model().objects.create_user(
        username="andy", email="andy@example.org", password="pw12345678"
    )
    client.force_login(user)
    html = client.get(reverse("account_change_password")).content.decode()

    # Hidden username lets password managers associate + suggest a password.
    assert 'autocomplete="username"' in html
    assert 'value="andy@example.org"' in html
    # Action buttons sit in a Bulma .buttons wrapper so they get spacing.
    assert '<div class="buttons mt-4">' in html


def test_signup_has_no_hidden_username(client):
    # Signup collects email visibly; the hidden username field must not appear.
    html = client.get(reverse("account_signup")).content.decode()
    assert 'autocomplete="username" hidden' not in " ".join(html.split())
