"""End-to-end checks: render allauth's real views and assert Bulma markup."""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse


@pytest.mark.django_db
def test_login_page_renders_bulma(client):
    response = client.get(reverse("account_login"))
    html = response.content.decode()

    assert response.status_code == 200
    # The entrance layout wrapper, from allauth/layouts/entrance.html.
    assert 'class="columns is-centered"' in html
    assert 'class="column is-5-tablet is-4-desktop"' in html
    # Bulma form controls, not allauth's bare <p>-wrapped inputs.
    assert 'class="input' in html
    assert "<p>\n" not in html.split("<form")[1][:200]


@pytest.mark.django_db
def test_signup_page_renders_bulma_fields(client):
    response = client.get(reverse("account_signup"))
    html = response.content.decode()

    assert response.status_code == 200
    assert 'class="field"' in html
    assert 'class="control"' in html
    assert 'class="button' in html


@pytest.mark.django_db
def test_passkey_login_button_present(client):
    """MFA_PASSKEY_LOGIN_ENABLED is on in test settings."""
    html = client.get(reverse("account_login")).content.decode()

    assert 'id="passkey_login"' in html
    # The conditional-UI snippet only makes sense alongside the webauthn hint.
    assert 'autocomplete="username webauthn"' in html
    assert "isConditionalMediationAvailable" in html


@pytest.mark.django_db
def test_form_errors_get_bulma_danger_class(client):
    response = client.post(reverse("account_signup"), {"email": "not-an-email"})
    html = response.content.decode()

    assert response.status_code == 200
    assert "is-danger" in html


@pytest.mark.django_db
def test_manage_layout_used_for_authenticated_pages(client):
    user = get_user_model().objects.create_user(
        username="ada", email="ada@example.com", password="pw-for-tests-only"
    )
    client.force_login(user)

    html = client.get(reverse("account_email")).content.decode()

    # manage.html's wider column, distinguishing it from the entrance layout.
    assert 'class="column is-8-tablet is-7-desktop"' in html


@pytest.mark.django_db
def test_change_password_uses_card_wrapper(client):
    user = get_user_model().objects.create_user(
        username="grace", email="grace@example.com", password="pw-for-tests-only"
    )
    client.force_login(user)

    html = client.get(reverse("account_change_password")).content.decode()

    assert 'class="card"' in html
    assert 'class="card-content"' in html
