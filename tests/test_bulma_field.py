"""Unit checks for the {% bulma_field %} tag backing the `fields` element."""

import pytest
from django import forms
from django.template import Context, Template
from django.utils.safestring import mark_safe


class SampleForm(forms.Form):
    name = forms.CharField(help_text="Your full name.")
    bio = forms.CharField(widget=forms.Textarea, required=False)
    colour = forms.ChoiceField(choices=[("r", "Red"), ("b", "Blue")])
    agree = forms.BooleanField()
    secret = forms.CharField(widget=forms.HiddenInput, required=False)


def render(form, unlabeled=False):
    template = Template(
        "{% load allauth_bulma %}"
        "{% for field in form.visible_fields %}"
        "{% bulma_field field unlabeled=unlabeled %}"
        "{% endfor %}"
    )
    return template.render(Context({"form": form, "unlabeled": unlabeled}))


def test_text_input_gets_input_class():
    html = render(SampleForm())
    assert 'class="input"' in html
    assert '<div class="field">' in html
    assert '<div class="control">' in html


def test_textarea_gets_textarea_class():
    assert 'class="textarea"' in render(SampleForm())


def test_select_is_wrapped_not_classed():
    html = render(SampleForm())
    # Bulma styles the wrapper; the <select> itself stays bare.
    assert '<div class="select">' in html
    assert '<select name="colour"' in html


def test_checkbox_wrapped_in_label():
    assert 'class="checkbox"' in render(SampleForm())


def test_help_text_rendered():
    assert 'class="help"' in render(SampleForm())
    assert "Your full name." in render(SampleForm())


def test_help_text_container_can_hold_block_content():
    """Django renders password help_text as a <ul>, invalid inside a <p>."""

    class ListHelpForm(forms.Form):
        pw = forms.CharField(help_text=mark_safe("<ul><li>Rule</li></ul>"))  # noqa: S308

    html = render(ListHelpForm())
    assert '<div class="help"><ul><li>Rule</li></ul></div>' in html


def test_errors_add_is_danger():
    form = SampleForm(data={"name": "", "colour": "r", "agree": "on"})
    assert not form.is_valid()
    html = render(form)
    assert "is-danger" in html


def test_unlabeled_swaps_label_for_placeholder():
    html = render(SampleForm(), unlabeled=True)
    assert 'placeholder="Name"' in html
    assert 'class="label"' not in html


def test_unknown_widget_renders_bare():
    class Odd(forms.Widget):
        def render(self, name, value, attrs=None, renderer=None):
            return mark_safe("<custom-widget></custom-widget>")  # noqa: S308

    class OddForm(forms.Form):
        thing = forms.CharField(widget=Odd)

    html = render(OddForm())
    assert "<custom-widget></custom-widget>" in html


@pytest.mark.parametrize("unlabeled", [True, False])
def test_hidden_fields_are_not_visible_fields(unlabeled):
    html = render(SampleForm(), unlabeled=unlabeled)
    assert 'name="secret"' not in html
