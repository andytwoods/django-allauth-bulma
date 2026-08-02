"""Template tags backing the Bulma ``{% element fields %}`` override.

django-allauth renders whole forms through a single ``fields`` element. Bulma
needs different wrapper markup per widget family (``.select`` around selects,
``.checkbox`` labels wrapping their input, and so on), which is more than a
template can work out on its own — hence this tag.
"""

from django import forms, template

register = template.Library()

#: Widgets that take Bulma's ``.input`` class directly.
_INPUT_WIDGETS = (
    forms.TextInput,
    forms.NumberInput,
    forms.EmailInput,
    forms.URLInput,
    forms.PasswordInput,
    forms.DateInput,
    forms.DateTimeInput,
    forms.TimeInput,
)


def _kind(widget):
    """Classify a widget into one of the Bulma markup families."""
    if isinstance(widget, forms.Textarea):
        return "textarea"
    if isinstance(widget, forms.CheckboxInput):
        return "checkbox"
    if isinstance(widget, forms.RadioSelect):
        return "radio"
    if isinstance(widget, forms.CheckboxSelectMultiple):
        return "multi_checkbox"
    if isinstance(widget, forms.Select):
        return "select"
    if isinstance(widget, forms.ClearableFileInput | forms.FileInput):
        return "file"
    if isinstance(widget, _INPUT_WIDGETS):
        return "input"
    # Unknown widget (a third-party one, say) — render it bare rather than
    # forcing Bulma classes onto markup we do not understand.
    return "raw"


#: Bulma class applied to the widget itself, per family.
_WIDGET_CLASS = {
    "input": "input",
    "textarea": "textarea",
    "file": "file-input",
    "select": "",  # Bulma styles the wrapper, not the <select>.
}


def _merge_classes(*values):
    seen = []
    for value in values:
        for cls in (value or "").split():
            if cls not in seen:
                seen.append(cls)
    return " ".join(seen)


@register.inclusion_tag("allauth_bulma/field.html")
def bulma_field(field, unlabeled=False):
    """Render one bound field as Bulma-flavoured markup."""
    widget = field.field.widget
    kind = _kind(widget)

    attrs = {}
    if kind in _WIDGET_CLASS:
        # Only touch classes on widget families whose markup we understand —
        # a third-party widget may render something Bulma classes would break.
        bulma_class = _WIDGET_CLASS[kind]
        danger = "is-danger" if (field.errors and kind != "select") else ""
        merged = _merge_classes(widget.attrs.get("class"), bulma_class, danger)
        if merged:
            attrs["class"] = merged
    if unlabeled and kind in {"input", "textarea"} and not widget.attrs.get("placeholder"):
        attrs["placeholder"] = field.label

    return {
        "field": field,
        "kind": kind,
        "widget": field.as_widget(attrs=attrs) if attrs else field,
        "unlabeled": unlabeled,
        # A select shows its error state on the wrapper, not the <select>.
        "select_class": _merge_classes("select", "is-danger" if field.errors else ""),
    }


@register.inclusion_tag("allauth_bulma/passkey_nudge.html", takes_context=True)
def passkey_nudge(context):
    """Banner nudging a signed-in user with no passkey towards adding one.

    Renders nothing for anonymous users, when ``allauth.mfa`` isn't installed,
    when passkey login is disabled, or once the user has a WebAuthn credential.
    Include near the top of your base template: ``{% passkey_nudge %}``.
    """
    from django.apps import apps
    from django.urls import reverse

    request = context.get("request")
    if not (request and request.user.is_authenticated and apps.is_installed("allauth.mfa")):
        return {"show": False}

    from allauth.mfa import app_settings as mfa_settings
    from allauth.mfa.models import Authenticator

    if not mfa_settings.PASSKEY_LOGIN_ENABLED:
        return {"show": False}
    has_passkey = Authenticator.objects.filter(
        user=request.user, type=Authenticator.Type.WEBAUTHN
    ).exists()
    return {"show": not has_passkey, "add_url": reverse("mfa_add_webauthn")}


@register.simple_tag
def webauthn_attachment():
    """Authenticator attachment forced onto passkey *registration* options.

    Defaults to "cross-platform": passkeys are created on a phone (hybrid QR
    flow) or hardware key, never the local platform authenticator (Touch ID
    and the like) — so the credential isn't locked to one machine. Set
    ``ALLAUTH_BULMA_WEBAUTHN_ATTACHMENT`` to ``"platform"`` to invert, or to
    ``None``/``""`` to leave the browser's default behaviour alone.
    """
    from django.conf import settings

    return getattr(settings, "ALLAUTH_BULMA_WEBAUTHN_ATTACHMENT", "cross-platform") or ""
