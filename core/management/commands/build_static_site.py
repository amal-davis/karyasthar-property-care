"""Export the site as plain HTML for a static preview host such as GitHub Pages.

    python manage.py build_static_site --base-path /karyasthar-property-care/ --host amal-davis.github.io

Each page is rendered with Django's test client (no server needed) under the given base path, written to
<out>/<page>/index.html, the static folder is copied to <out>/static/ and uploaded media to <out>/media/. The preview is a showcase only:
pages carry a noindex tag and the Contact form explains that it cannot send enquiries (STATIC_PREVIEW).
"""
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.test import Client, override_settings
from django.urls import reverse, set_script_prefix

PAGES = ['home', 'about', 'services', 'how_it_works', 'why_choose_us', 'service_areas', 'contact',
         'privacy_policy', 'terms_conditions']


class Command(BaseCommand):
    help = 'Render every page to static HTML (for the GitHub Pages preview).'

    def add_arguments(self, parser):
        parser.add_argument('--out', default='_site', help='Output folder (deleted and rebuilt). Default: _site')
        parser.add_argument('--base-path', default='/',
                            help='URL path the site is served from, e.g. /karyasthar-property-care/ on GitHub Pages')
        parser.add_argument('--host', default='localhost', help='Host name used for canonical and social links')

    def handle(self, *args, **options):
        base = '/' + options['base_path'].strip('/') + '/'
        base = '/' if base == '//' else base
        host = options['host']
        out = Path(options['out']).resolve()
        project = Path(settings.BASE_DIR).resolve()
        if out == project or project not in out.parents:
            raise CommandError('--out must be a folder inside the project, for example _site')

        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)

        overrides = {
            'STATIC_PREVIEW': True,
            'DEBUG': False,
            'ALLOWED_HOSTS': [host],
            'FORCE_SCRIPT_NAME': base.rstrip('/') or None,
            'STATIC_URL': base + 'static/',
            'MEDIA_URL': base + 'media/',
        }
        with override_settings(**overrides):
            client = Client(HTTP_HOST=host)
            try:
                for name in PAGES:
                    # Plain page path for the request, then the base path as the URL prefix so every {% url %}
                    # inside the page points under it (the test client does not apply FORCE_SCRIPT_NAME itself).
                    set_script_prefix('/')
                    path = reverse(name)
                    set_script_prefix(base)
                    response = client.get(path, secure=True)
                    if response.status_code != 200:
                        raise CommandError(f'{name} returned HTTP {response.status_code}')
                    target = out / path.lstrip('/') / 'index.html'
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(response.content)
                    self.stdout.write(f'  {base}{path.lstrip("/")}')
            finally:
                set_script_prefix('/')

        for folder in settings.STATICFILES_DIRS:
            shutil.copytree(folder, out / 'static', dirs_exist_ok=True)
        # Photos uploaded in the admin (hero slides). Only files the pages use are needed, but the folder is small.
        if Path(settings.MEDIA_ROOT).is_dir():
            shutil.copytree(settings.MEDIA_ROOT, out / 'media', dirs_exist_ok=True)
        (out / '.nojekyll').write_text('')  # serve files as they are, without Jekyll processing
        (out / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
        self.stdout.write(self.style.SUCCESS(f'Built {len(PAGES)} pages into {out}'))
