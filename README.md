# django-allauth-bulma

> ⚠️ **This is a personal repo, built for my own projects.**
>
> It is shaped very specifically around how I happen to build Django apps, and
> it will most likely **not** be useful to anyone else. I make no promises about
> API stability, backwards compatibility, releases, issue responses, or the
> project existing at all next month. Fork it if you find something worth
> taking — but please don't depend on it.

Bulma-styled templates for [django-allauth](https://docs.allauth.org) — account,
MFA/passkey and social account flows — with no CSS framework guesswork and no
crispy-forms dependency.

allauth renders its pages through a small set of "elements" (`button`, `field`,
`form`, `panel`, …). This package overrides those elements with Bulma markup, so
**every** allauth page picks up Bulma automatically: login, signup, email
management, password change, TOTP setup, recovery codes, passkey management,
social connections, and anything allauth adds later.

MIT licensed.

## Install

```bash
pip install git+https://github.com/andytwoods/django-allauth-bulma.git
```

Then in `settings.py` — **`allauth_bulma` must come before `allauth`**, because
Django's app-directories template loader takes the first match wins:

```python
INSTALLED_APPS = [
    ...
    "allauth_bulma",   # ← before allauth
    "allauth",
    "allauth.account",
    "allauth.mfa",
    "allauth.socialaccount",
    ...
]
```

That is the whole setup. Nothing else to configure.

## What you get

| Path | Purpose |
| --- | --- |
| `allauth/elements/*.html` | Bulma versions of allauth's element primitives |
| `allauth/layouts/entrance.html` | Narrow centred column for login/signup |
| `allauth/layouts/manage.html` | Wider centred column for account management |
| `account/base_manage_password.html` | Password pages wrapped in a Bulma card |
| `allauth_bulma/base.html` | The page shell — **your override point** |

Elements overridden: `alert`, `badge`, `button`, `button_group`, `details`,
`field`, `fields`, `form`, `h1`, `h2`, `hr`, `p`, `panel`, `provider`,
`provider_list`, `table`.

## Using your own base template

Out of the box the package renders a standalone page and pulls Bulma from a CDN,
so it works with zero project setup. To fold allauth's pages into your own site
chrome, **shadow `allauth_bulma/base.html`** in your project's template
directory:

```django
{% extends "base.html" %}

{% block title %}{% block head_title %}{% endblock head_title %}{% endblock title %}
{% block main %}{% block allauth_bulma_main %}{% endblock allauth_bulma_main %}{% endblock main %}
{% block inline_javascript %}{% block extra_body %}{% endblock extra_body %}{% endblock inline_javascript %}
```

Rename `main` / `title` / `inline_javascript` to whatever your own base calls
them. Your base needs a block that *wraps* its content block — the bridge hooks
into the wrapper.

> **The one trap.** Bridge into `allauth_bulma_main`, never into `content`.
> The layouts declare `{% block content %}` *inside* `allauth_bulma_main` for
> allauth's own pages to fill in. If your bridge also calls its block `content`,
> Django resolves both to the page body and the centred-column wrapper is
> silently dropped. `tests/test_own_base_template.py` pins this down.

If you only want to swap the stylesheet and keep the standalone shell, override
`{% block allauth_bulma_css %}` instead.

## Optional: opinionated login & signup pages

allauth's stock `login.html` puts email/password first and passkeys second. If
you would rather lead with passkeys — with WebAuthn conditional UI wired up so
returning users get their passkey offered straight from the email autofill —
add the companion app:

```python
INSTALLED_APPS = [
    ...
    "allauth_bulma",
    "allauth_bulma.pages",   # ← also before allauth
    "allauth",
    ...
]
```

This ships `account/login.html` and `account/signup.html` with neutral copy.
They expose `{% block login_intro %}` and `{% block signup_intro %}` so you can
drop in your own strapline without copying the whole template:

```django
{# your-project/templates/account/login.html #}
{% extends "allauth_bulma/login.html" %}
{% block login_intro %}<p class="subtitle is-6">Built for research teams.</p>{% endblock %}
```

`allauth_bulma/login.html` and `allauth_bulma/signup.html` hold the actual
markup; the `pages` app just points `account/login.html` at them. So you can
extend them from your own override *without* enabling `allauth_bulma.pages` at
all — or leave both out and write your own pages, and everything else in the
package still applies.

The conditional-UI script is also available on its own:

```django
{% include "allauth_bulma/passkey_conditional_ui.html" with button_id="passkey_login" %}
```

It needs an input carrying `autocomplete="username webauthn"` and allauth's
`#mfa_login` form on the page.

## Optional: passkey nudges

Two flavours; both stay quiet when `allauth.mfa` isn't installed,
`MFA_PASSKEY_LOGIN_ENABLED` is off, or the user already has a WebAuthn
credential.

**Persistent banner** — renders on every page for a signed-in user until they
add a passkey. Put it in your base template, near your messages block:

```django
{% load allauth_bulma %}
{% passkey_nudge %}
```

**One-shot flash message** — an account adapter that, after any login, shows a
`messages.info` nudging users towards allauth's "add passkey" page. (Don't
combine with the banner, or users see both right after login.)

```python
ACCOUNT_ADAPTER = "allauth_bulma.adapters.PasskeyNudgeAccountAdapter"
```

Or mix into your own adapter — override `passkey_nudge_message` (an `{url}`
placeholder receives the `mfa_add_webauthn` URL) to change the copy:

```python
from allauth_bulma.adapters import PasskeyNudgeMixin

class AccountAdapter(PasskeyNudgeMixin, DefaultAccountAdapter):
    passkey_nudge_message = 'Go passwordless: <a href="{url}">add a passkey</a>.'
```

The message contains a link, so render messages with `{{ message }}` (it is
already marked safe via `format_html`).

## Passkeys are created on a phone by default

The package overrides allauth's passkey **registration** pages
(`mfa/webauthn/add_form.html` / `signup_form.html`) to force
`authenticatorSelection.authenticatorAttachment = "cross-platform"` — the
browser offers the phone/QR hybrid flow or a hardware key, never the local
platform authenticator (Touch ID etc.), so credentials aren't locked to one
machine. Configure with:

```python
ALLAUTH_BULMA_WEBAUTHN_ATTACHMENT = "cross-platform"  # default
# "platform" to force the local authenticator instead; None to not interfere.
```

Login is unaffected: the browser offers whatever credential exists (a
phone-held passkey triggers the phone flow automatically).

To also default the "Passwordless" checkbox to ticked on the add-key page:

```python
MFA_FORMS = {"add_webauthn": "allauth_bulma.forms.PasskeyFirstAddWebAuthnForm"}
```

## Forms

The `fields` element renders whole forms via a `{% bulma_field %}` template tag
rather than crispy-forms, so the package has no dependency beyond Django and
allauth. It handles text inputs, textareas, selects (Bulma wraps these rather
than classing them), checkboxes, radios and file inputs, and applies `is-danger`
to fields with errors. Widgets it does not recognise are rendered untouched.

If you already use crispy-forms with `crispy-bulma`, override
`allauth/elements/fields.html` in your project with `{{ attrs.form|crispy }}`.

## Compatibility

Django 5.2+ / 6.0, django-allauth 65+, Python 3.12+, Bulma 1.x.

## Development

```bash
pip install -e ".[test]" "django-allauth[mfa]"
pytest
```
