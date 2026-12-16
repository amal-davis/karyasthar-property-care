# Karyasthar Property Care: Website

Phase 1: premium homepage (lead generation only, with no payments, accounts or subscriptions).


## Configuration

- `DJANGO_SECRET_KEY`: set this environment variable for any real deployment. Without it, a development-only
  key is used, which must never be used in production.
- `db.sqlite3` (the local database, which holds enquiries) is not stored in Git. Run `python manage.py migrate`
  after cloning to create it.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Structure

```
config/                  Django project settings and root URLs
core/
  content.py             ALL editable homepage content (services, steps, FAQs, areas,
                         testimonials, contact details), ready to move into models in phase 2
  context_processors.py  Shares contact, social and service data with every template
  views.py / urls.py     home and privacy_policy views
templates/
  base.html              Layout: SEO and Open Graph meta, fonts, CSS/JS, header, footer
  home.html              Assembles the homepage sections
  privacy_policy.html    Placeholder page (extends base.html)
  partials/              header, footer, icons (SVG sprite), service_card, contact_list
  sections/              One file per homepage section
static/
  css/style.css          Design system and components
  css/responsive.css     Breakpoint overrides (1199 / 991 / 767 / 575)
  js/main.js             Navigation, scroll reveal, accordion, service details, form validation
  images/logo|hero|services|sections   Optimised WebP images (two sizes each)
  vendor/bootstrap/      Bootstrap 5.3.3 reboot and grid only
```

## Brand

Colours are taken from the official logo (`Karyasthar-Property-Care-Logo.png`):
navy `#0B2F5E` (logo `#052D5A`) and leaf green `#177A2E` (logo `#137323`), on warm ivory `#F7F5EF`.
Headings use Manrope; body text uses DM Sans.
The logo files in `static/images/logo/` are the original file, a version with the transparent
padding trimmed, and favicons cropped from the logo's emblem. The logo has not been redrawn.

## Placeholders to replace before launch

All of these are in `core/content.py` unless noted:

- **CONTACT**: phone, WhatsApp and email. Set `is_placeholder: False` and fill in the `*_href` values to turn them into live links.
- **SOCIAL_LINKS**: add the profile URLs.
- **SERVICE_AREAS**: proposed coverage only, so confirm it with the business.
- **TESTIMONIALS**: these are sample placeholders. Replace them with real, consented reviews and set `is_sample: False`.
- **Privacy policy**: `templates/privacy_policy.html`.
- **Photography**: replace the stock images with real company and project photos. Keep the file names, or update the paths in `content.py` and the section templates.
- **SECRET_KEY / DEBUG / ALLOWED_HOSTS / MySQL**: in `config/settings.py`, before deployment.

## Hero carousel

- Slides (text, buttons, images, focal point) are in `HERO_SLIDES` in `core/content.py`; markup in `templates/sections/hero.html`.
- Behaviour is `initHeroSlider()` in `static/js/main.js`: crossfade, 6 s autoplay (`data-interval` on the slider), prev/next,
  indicators with a progress bar, a pause/play button, arrow keys, and mouse drag / touch swipe that scrubs the crossfade; pauses on mouse hover, keyboard focus,
  hidden tab or when scrolled away. With "reduce motion" turned on there is no autoplay and no zoom.
- Slide 1's image is preloaded; slides 2 and 3 load after the page has finished loading.
- New hero images: export `name-960.webp` and `name-1920.webp` into `static/images/hero/`.

## Social media icons

The footer and contact lists use the official brand marks for Facebook, Instagram, LinkedIn, YouTube and WhatsApp,
in brand colours. The SVG paths come from [Simple Icons](https://simpleicons.org) (CC0) and are kept in `templates/partials/icons.html`
as `#b-<name>`. The logos remain trademarks of their owners and are used here only to link to the company's own profiles.
Add each profile URL in `SOCIAL_LINKS` (`core/content.py`); until then the icons are shown but not linked.

## Cache busting

After changing CSS or JS, bump `asset_version` in `core/context_processors.py` so visitors' browsers fetch the new files.

## Enquiry form (phase 2)

The form has full client-side validation but is **not connected to a backend**.
`data-backend="pending"` on the form makes it show an honest "not sent" notice, never a false confirmation.
To connect it: create an `Enquiry` model and form, handle the POST in a view, then set
`data-backend="connected"` in `templates/sections/enquiry.html`.

## How It Works page (`/how-it-works/`)

- Template `templates/how_it_works.html`, sections in `templates/sections/how_page/`, styles in `static/css/pages/how.css`.
- Content in `core/content.py`: `HOW_STEPS` (the four-step timeline and its photos), `HOW_DETAILS`, `ENQUIRY_DETAILS`,
  `ABROAD_POINTS`, `COORDINATION_POINTS`, `FLEX_OPTIONS`, `HOW_FAQS`.
- The timeline animation needs no extra JavaScript: it uses the existing `data-reveal` observer (horizontal line on
  desktop, vertical on tablet and phone; shown instantly with reduced motion).
- `WORK_REPORTS_CONFIRMED` (shared with Why Choose Us) adds a "Work Updates" point to the coordination section.
- Photos (Unsplash): hero 1600585154340-be6161a56a0c, intro 1556228453-efd6c1ff04f6, steps 1563986768609-322da13575f3,
  1556740758-90de374c12ad, 1554224155-6726b3ff858f, 1558618666-fcd25c85cd64, abroad 1600573472550-8090b5e0745e,
  closer look 1613545325278-f24b0cae1224, CTA 1600047509358-9dc75507daeb.

## Why Choose Us page (`/why-choose-us/`)

- Template `templates/why_choose_us.html`, sections in `templates/sections/why_page/`, styles in `static/css/pages/why.css`.
- Content in `core/content.py`: `WHY_REASONS`, `NRI_BLOCKS`, `PHILOSOPHY`, `TRANSPARENCY_POINTS`, `WHY_FAQS`.
- `WORK_REPORTS_CONFIRMED = False`: set to `True` only if the business confirms it shares photos/videos after
  maintenance visits; this adds a "Work Updates" highlight to the transparency section.
- The service-area FAQ lists the areas automatically once `SERVICE_AREAS_CONFIRMED` is `True`.
- Photos (Unsplash): hero 1564013799919-ab600027ffc6, difference 1613977257363-707ba9348227, Kerala backwater
  1602216056096-3b40cc0c9944, video call 1588196749597-9ff075ee6b5b, commitment 1512917774080-9991f1c4c750,
  CTA 1580587771525-78b9dba3b914.

## Our Services page (`/services/`)

- Template `templates/services.html`, sections in `templates/sections/services_page/`, styles in `static/css/pages/services.css`.
- Content lives in `core/content.py`: `SERVICE_CATALOGUE` (six services, their descriptions, photos and example
  activities), `MAINTENANCE_REASONS`, `SERVICE_STEPS` and `SERVICE_FAQS`.
- **The example activities are proposed content, not confirmed services.** Delete or edit any line the business does
  not provide; the page updates automatically.
- Every "Request This Service" button opens the Contact page form with that service already ticked
  (e.g. `/contact/?service=plumbing#enquiry-form`). `enquiry_value` must match a value in `Enquiry.SERVICES`.
- Service areas: `SERVICE_AREAS_CONFIRMED = False` shows "Coverage areas are being finalised". Set it to `True` once the
  areas in `SERVICE_AREAS` are confirmed, and the page lists them as current coverage.
- Photos (Unsplash): hero 1599809275671-b5942cabc7a2, intro 1570129477492-45c003edd2be, why-maintenance
  1620626011761-996317b8d101, CTA 1600585154526-990dced4db0d, plumbing 1607472586893-edb57bdc0e39, electrical
  1544724569-5f546fd6f2b5, cleaning 1628177142898-93e36e4e3a50, repairs 1562259949-e8e7689d7828, garden
  1416879595882-3373a0480b5b, property 1560518883-ce09059eeffa.

## Google Maps

- All maps and map links are built from `CONTACT['map_query']` in `core/content.py` (no API key needed).
  It currently shows **Thiruvananthapuram, Kerala, India** at city zoom (`map_zoom: 12`).
- Once the office address is confirmed, put the full address in `map_query` and set `map_zoom` to about 16.
  Or paste your own links: `maps_url` (e.g. your Google Business Profile link) and `map_embed_url`
  (the `src` from Google Maps, Share, Embed a map). These override `map_query`.
- Where maps appear: the embedded map on the Contact page (location section); "View on Google Maps" links on the
  Contact page's Visit Us card and office card, under the homepage's illustrated service-area map, and on the
  location line in the footer (every page).

## Testimonials slider (homepage)

- Cards come from `TESTIMONIALS` in `core/content.py` (currently six clearly labelled samples). Replace them with real,
  consented reviews and set `is_sample` to `False`; the slider adapts to any number of cards.
- Cards per view are set in CSS with `--per-view`: 3 on desktop (style.css), 2 on tablets and 1 on phones (responsive.css).
- Behaviour (`initCardSlider` in `static/js/main.js`): Prev/Next buttons, mouse drag, native touch swipe with snapping,
  keyboard arrows when the cards have focus, and a progress bar with a "1–3 / 6" counter.

## About Us page (`/about/`)

- Template: `templates/about.html` (extends `base.html`, so it uses the shared header and footer).
- Sections: `templates/sections/about/` (hero, who_we_are, problem, approach, mission_vision, why_choose, commitment, cta).
- Editable lists: `ABOUT_CHALLENGES`, `ABOUT_APPROACH`, `ABOUT_VALUES` in `core/content.py`.
- Styles: `static/css/pages/about.css`, loaded only on this page and built on the shared tokens in `style.css`.
- No founding year, team size, experience figures, certifications or guarantees are stated. Add them only once confirmed.

## Contact page (`/contact/`) and enquiries

- Template: `templates/contact.html` with sections in `templates/sections/contact/`. Styles: `static/css/pages/contact.css`. Form script: `static/js/contact.js`.
- **Enquiries are saved** to the `Enquiry` model (`core/models.py`) and listed in Django admin at `/admin/` under *Enquiries*,
  where each can be marked New / Contacted / Closed. Create an admin login once with `python manage.py createsuperuser`.
  Nobody is notified automatically yet: check the admin, or add an email notification in a later phase.
- Server-side validation lives in `core/forms.py`. Spam protection: a hidden honeypot field plus a minimum fill time
  (silently discarded), CSRF protection, and a duplicate guard (same email and phone within 10 minutes is saved once).
- The homepage form (`templates/sections/enquiry.html`) is still not connected. It can later post to the same view.
- **Before launch**, fill in `CONTACT` in `core/content.py`: `phone_href`, `whatsapp_number` (digits, e.g. `919800000000`),
  `email` (then set `is_placeholder` to `False`), `office_address`, `maps_url` and `map_embed_url`.
  The Contact page switches from placeholders to live links automatically; the WhatsApp button uses `WHATSAPP_MESSAGE`.
- Tests: `python manage.py test core`.

## Image credits

All photos are from [Unsplash](https://unsplash.com) under the Unsplash License (free for commercial use).
Source IDs (`https://images.unsplash.com/photo-<id>`):

| File | Unsplash photo ID |
|---|---|
| hero/hero-villa (slide 1) | 1600585154340-be6161a56a0c |
| hero/hero-interior (slide 2) | 1600607687939-ce8a6c25118c |
| hero/hero-roof-care (slide 3) | 1635424710928-0544e8512eae |
| sections/intro-house | 1564013799919-ab600027ffc6 |
| services/plumbing | 1585704032915-c3400ca199e7 |
| services/electrical | 1621905251189-08b45d6a269e |
| services/cleaning | 1581578731548-c64695cc6952 |
| services/repairs | 1504148455328-c376907d081c |
| services/garden | 1617576683096-00fc8eecb3af |
| services/property | 1583608205776-bfd35f0d9f83 |
| sections/story-living | 1600210492486-724fe5c67fb0 |
| sections/story-garden | 1585320806297-9794b3e4eeae |
| sections/story-interior | 1618221195710-dd6b41faaea6 (spare, not currently used) |
| sections/kerala-backwaters | 1602216056096-3b40cc0c9944 |
| sections/cta-villa | 1613977257363-707ba9348227 |
| about/about-hero | 1613490493576-7fde63acd811 |
| about/who-we-are | 1512917774080-9991f1c4c750 |
| about/approach | 1586023492125-27b2c045efd7 |
| about/mission | 1560448204-e02f11c3d0e2 |
| about/vision | 1580587771525-78b9dba3b914 |
| about/commitment | 1505691938895-1758d7feb511 |
| about/about-cta | 1568605114967-8130f3a36994 |
| contact/contact-hero | 1600047509807-ba8f99d2cdde |
| contact/contact-cta | 1600596542815-ffad4c1539a9 |
