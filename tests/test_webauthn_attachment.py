from django.template import Context, Template
from django.template.loader import get_template


def render_snippet():
    return Template(
        '{% include "allauth_bulma/webauthn_attachment.html" %}'
    ).render(Context())


def test_overridden_templates_win_template_lookup():
    for name in ("mfa/webauthn/add_form.html", "mfa/webauthn/signup_form.html"):
        origin = get_template(name).origin.name
        assert "allauth_bulma" in origin, origin
        assert "webauthn_attachment" in open(origin).read()


def test_defaults_to_cross_platform():
    html = render_snippet()
    assert 'authenticatorAttachment = "cross-platform"' in html


def test_setting_overrides_attachment(settings):
    settings.ALLAUTH_BULMA_WEBAUTHN_ATTACHMENT = "platform"
    assert 'authenticatorAttachment = "platform"' in render_snippet()


def test_none_disables_rewrite(settings):
    settings.ALLAUTH_BULMA_WEBAUTHN_ATTACHMENT = None
    assert "authenticatorAttachment" not in render_snippet()


def test_no_stray_text_before_extends():
    # A multi-line {# #} is NOT a Django comment and renders as literal text.
    for name in ("mfa/webauthn/add_form.html", "mfa/webauthn/signup_form.html"):
        source = open(get_template(name).origin.name).read()
        assert source.startswith("{% extends")
