"""Deploy checks: list the legal-page details that still need client or legal confirmation.

Run `python manage.py check --deploy` before publishing. Each unconfirmed value in content.LEGAL is reported,
together with the contact placeholders the legal pages depend on. See docs/legal-review-checklist.md.
"""
from django.core.checks import Tags, Warning, register

from . import content


@register(Tags.compatibility, deploy=True)
def legal_pages_confirmed(app_configs=None, **kwargs):
    warnings = [
        Warning(
            f'Legal pages: LEGAL["{key}"] is not confirmed yet.',
            hint='Confirm it with the client (and legal counsel), then set it in core/content.py. '
                 'See docs/legal-review-checklist.md.',
            id='core.W001',
        )
        for key, value in content.LEGAL.items() if value is None
    ]
    if content.CONTACT.get('is_placeholder'):
        warnings.append(Warning(
            'Legal pages: CONTACT details are placeholders, so the legal pages show no email or phone number.',
            hint='Set the confirmed details in CONTACT and is_placeholder=False in core/content.py.',
            id='core.W002',
        ))
    return warnings
