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
