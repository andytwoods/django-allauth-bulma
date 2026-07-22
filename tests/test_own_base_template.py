"""Shadowing `allauth_bulma/base.html` should fold allauth into a host project's chrome.

This is the documented integration path, and it is easy to get subtly wrong:
if the bridge names its wrapper block `content` instead of `allauth_bulma_main`,
Django renders the page body twice. These tests pin that down.
"""

import copy
from pathlib import Path

import pytest
from django.test import override_settings
from django.urls import reverse

from tests.settings import TEMPLATES

PROJECT_TEMPLATES = copy.deepcopy(TEMPLATES)
PROJECT_TEMPLATES[0]["DIRS"] = [str(Path(__file__).parent / "project_templates")]

with_project_base = override_settings(TEMPLATES=PROJECT_TEMPLATES)


@pytest.mark.django_db
@with_project_base
def test_allauth_pages_inherit_project_chrome():
    from django.test import Client

    html = Client().get(reverse("account_login")).content.decode()

    assert "PROJECT NAV" in html
    # The package's own standalone shell must not also be emitted.
    assert html.count("<!DOCTYPE html>") == 1
    assert "cdn.jsdelivr.net" not in html


@pytest.mark.django_db
@with_project_base
def test_layout_wrapper_survives_the_bridge():
    from django.test import Client

    html = Client().get(reverse("account_login")).content.decode()

    assert 'class="columns is-centered"' in html


@pytest.mark.django_db
@with_project_base
def test_page_body_is_not_rendered_twice():
    """The block-name trap: `content` nested inside `allauth_bulma_main`."""
    from django.test import Client

    html = Client().get(reverse("account_login")).content.decode()

    assert html.count('id="passkey_login"') == 1
    assert html.count("Or sign in with your email address") == 1


@pytest.mark.django_db
@with_project_base
def test_head_title_reaches_the_project_title_block():
    from django.test import Client

    html = Client().get(reverse("account_login")).content.decode()

    assert "Sign In" in html.split("</title>")[0]


@pytest.mark.django_db
@with_project_base
def test_extra_body_reaches_the_project_script_block():
    from django.test import Client

    html = Client().get(reverse("account_login")).content.decode()

    # The passkey scripts live in `extra_body`; the bridge routes that into
    # the project's `inline_javascript` block, which sits after <main>.
    assert "isConditionalMediationAvailable" in html
    assert html.index("</main>") < html.index("isConditionalMediationAvailable")
