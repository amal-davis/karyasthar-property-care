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
- **SERVICE_AREAS**: proposed coverage only. Set `'confirmed': True` on each location the business confirms (see Service Areas page below).
- **TESTIMONIALS**: these are sample placeholders. Replace them with real, consented reviews and set `is_sample: False`.
- **LEGAL** (Privacy Policy and Terms & Conditions): legal entity, contacts, dates, retention, payment, cancellation, governing law. See `docs/legal-review-checklist.md`; `python manage.py check --deploy` lists what is still unconfirmed.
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

## Smooth scrolling (Lenis)

- Same setup as the Softverses CPL site (cpl.softverses.com): [Lenis](https://github.com/darkroomengineering/lenis)
  1.3.30 (MIT) with `lerp: 0.1` and `autoRaf`. Vendored in `static/vendor/lenis/` (no npm/build step);
  `lenis.css` is linked in `base.html`, and `main.js` loads `lenis.min.js` itself (path from `data-lenis-src`).
- One instance for the whole site, started in `main.js` ("Smooth scrolling"), so every page that extends
  `base.html` gets it, including future ones.
- Only for a mouse or trackpad without a reduced-motion preference (`(any-pointer: fine) and
  (prefers-reduced-motion: no-preference)`). Phones, tablets and reduced-motion visitors keep native scrolling and
  never download the script. If it fails to load, native scrolling simply stays.
- Same-page `#` links glide to their section, update the URL and history, and move keyboard focus there. The
  header offset comes from the existing `scroll-padding-top` / `scroll-margin-top` CSS.
- The scroll is paused while the mobile menu is open. A textarea with its own scrollbar scrolls natively; add
  `data-lenis-prevent` to any other element that needs its own native scrolling (e.g. a scrollable modal).
- To change the feel: lower `lerp` (e.g. 0.08) for a slower glide, higher (0.12–0.15) for a snappier one.

## Privacy Policy and Terms & Conditions (`/privacy-policy/`, `/terms-and-conditions/`)

- **Draft wording, not legally approved.** It must be confirmed by the client and reviewed by an Indian legal
  professional before launch: **`docs/legal-review-checklist.md`**.
- Pages: `templates/privacy_policy.html`, `templates/terms_conditions.html`; wording in
  `templates/sections/legal/privacy_content.html` and `terms_content.html`; shared hero, contents, contact and
  closing links in `templates/sections/legal/`; styles in `static/css/pages/legal.css`.
- Configurable details: `LEGAL` in `core/content.py`. `None` means unconfirmed: the pages then use neutral wording
  and never show placeholder text. `python manage.py check --deploy` lists every unconfirmed value (`core/checks.py`).
- Contents: `PRIVACY_SECTIONS` / `TERMS_SECTIONS` in `core/content.py`. The headings in the templates must match
  (tested). Desktop: sticky list with the current section highlighted; under 992px: a collapsible "On this page" panel.
- The Privacy Policy describes what the site actually does (enquiry form fields, two Django cookies, Google Fonts,
  Google Maps on Home/Our Services/Contact, no analytics). Tests fail if those facts change, so update the policy
  with them.

## Client preview on GitHub Pages

GitHub Pages only hosts static files, so a preview copy of the site is exported to plain HTML and published by
`.github/workflows/pages.yml` on every push to `main` (or manually from the Actions tab).

- Preview URL: `https://<account>.github.io/<repository>/`, here https://amal-davis.github.io/karyasthar-property-care/.
  The account and repository names are read automatically, so the workflow keeps working if the repository moves.
- One-time setup: repository **Settings > Pages > Build and deployment > Source: GitHub Actions**. Pages on a private
  repository needs a paid GitHub plan; on a free plan the repository must be public.
- Build locally: `python manage.py build_static_site --base-path /karyasthar-property-care/ --host amal-davis.github.io`
  writes `_site/` (ignored by git). In Git Bash on Windows prefix it with `MSYS_NO_PATHCONV=1` so the base path is not
  turned into a Windows path.
- The preview is a showcase only (`STATIC_PREVIEW`): every page has `noindex`, `robots.txt` blocks crawlers, and the
  Contact form validates but explains that the preview does not send enquiries. `?service=` and `?location=` links are
  filled in by `static/js/contact.js` there, since there is no server. The Django site itself is unchanged.

## Enquiry form (phase 2)

The form has full client-side validation but is **not connected to a backend**.
`data-backend="pending"` on the form makes it show an honest "not sent" notice, never a false confirmation.
To connect it: create an `Enquiry` model and form, handle the POST in a view, then set
`data-backend="connected"` in `templates/sections/enquiry.html`.

## Service Areas page (`/service-areas/`)

- Template `templates/service_areas.html`, sections in `templates/sections/areas_page/`, styles in `static/css/pages/areas.css`.
- **Locations** come from `SERVICE_AREAS` in `core/content.py`, the one list for the whole site. Each entry has a
  `confirmed` flag. **Only confirmed locations are shown** on this page (location card, Kerala map marker, city map
  tab, FAQ answer); unconfirmed ones stay hidden. All five current entries are proposed placeholders (`confirmed: False`),
  so the page shows the Thiruvananthapuram base and a "coverage areas are being finalised" message instead.
  The Services and Why Choose Us pages also list only confirmed locations. `SERVICE_AREAS_CONFIRMED` is now worked out
  automatically.
- To add a location: copy an entry, fill in `slug`, `name`, `district`, `lat`/`lng` (Kerala map position), `x`/`y`
  (Thiruvananthapuram city map pin, or `None` outside the city), `description`, `image` and `alt`, then set `confirmed: True`.
- The Kerala map is an inline SVG (`sections/areas_page/kerala_map.html`): a simplified outline traced from real
  coordinates, not to scale, with no map API. Markers are placed by `kerala_point()` in `core/views.py`.
- "Enquire About This Location" links and the "Where is your property?" box open the existing Contact page form with the
  property location filled in (`/contact/?location=...#enquiry-form`). No new enquiry backend.
- `SERVICE_BASE` is where the business is based. The map shows it as "Our base", which is not presented as coverage.
- New photos (Unsplash): hero 1593693411515-c20261bcad6e, flight inset 1488085061387-422e29b40080,
  CTA 1590050752117-238cb0fb12b1. Reused: `sections/story-interior` (intro), `sections/intro-house` (NRI section).

## How It Works page (`/how-it-works/`)

- Template `templates/how_it_works.html`, sections in `templates/sections/how_page/`, styles in `static/css/pages/how.css`.
- Content in `core/content.py`: `HOW_STEPS` (the four-step timeline and its photos), `HOW_DETAILS`, `ENQUIRY_DETAILS`,
  `ABROAD_POINTS`, `COORDINATION_POINTS`, `FLEX_OPTIONS`, `HOW_FAQS`.
- The timeline animation needs no extra JavaScript: it uses the existing `data-reveal` observer (horizontal line on
  desktop, vertical on tablet and phone; shown instantly with reduced motion).
- `WORK_REPORTS_CONFIRMED` (shared with Why Choose Us) adds a "Work Updates" point to the coordination section.
- Photos (Unsplash): intro 1556228453-efd6c1ff04f6, steps 1563986768609-322da13575f3, 1556740758-90de374c12ad,
  1554224155-6726b3ff858f, 1558618666-fcd25c85cd64, abroad 1600573472550-8090b5e0745e. Hero, closer look and CTA are
  Kerala photos: see "Image credits".

## Why Choose Us page (`/why-choose-us/`)

- Template `templates/why_choose_us.html`, sections in `templates/sections/why_page/`, styles in `static/css/pages/why.css`.
- Content in `core/content.py`: `WHY_REASONS`, `NRI_BLOCKS`, `PHILOSOPHY`, `TRANSPARENCY_POINTS`, `WHY_FAQS`.
- `WORK_REPORTS_CONFIRMED = False`: set to `True` only if the business confirms it shares photos/videos after
  maintenance visits; this adds a "Work Updates" highlight to the transparency section.
- The service-area FAQ lists the areas automatically once `SERVICE_AREAS_CONFIRMED` is `True`.
- Photos: video call (Unsplash) 1588196749597-9ff075ee6b5b. Hero, difference, NRI home, commitment and CTA are Kerala
  photos: see "Image credits".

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
- Photos (Unsplash): why-maintenance 1620626011761-996317b8d101, plumbing 1607472586893-edb57bdc0e39, electrical
  1544724569-5f546fd6f2b5, cleaning 1628177142898-93e36e4e3a50, repairs 1562259949-e8e7689d7828, garden
  1416879595882-3373a0480b5b, property 1560518883-ce09059eeffa. Hero, intro and CTA are Kerala photos: see "Image credits".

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

Photos come from [Unsplash](https://unsplash.com/license) (Unsplash License) and [Pexels](https://www.pexels.com/license/)
(Pexels License). Both allow free commercial use and modification without attribution; neither allows selling the photos
unaltered or implying that the people or places shown endorse the business. Each file is stored locally as WebP (nothing
is hotlinked). Originals of the replaced images were not kept in the repository.

### Kerala photos (image audit, December 2026)

Foreign-looking homes were replaced with photos of real Kerala homes. The location comes from the photo's own page
(Unsplash location field, or the Pexels title, description, tags and photographer location); Pexels has no GPS field.

| File(s) | Source and page | Location on source page | Replaced |
|---|---|---|---|
| hero/hero-villa (slide 1) | Pexels [39730068](https://www.pexels.com/photo/39730068/) | Kerala (Kannur photographer) | US-style contemporary house at dusk |
| hero/hero-interior (slide 2) | Pexels [34946215](https://www.pexels.com/photo/34946215/) | Kerala | Western living room |
| hero/hero-roof-care (slide 3) | Pexels [33292971](https://www.pexels.com/photo/33292971/) | Munnar, Kerala | Asphalt-shingle roof repair |
| about/about-hero | Pexels [36394965](https://www.pexels.com/photo/36394965/) | Kochi | Modern home with pool |
| about/about-cta, why-us/why-cta | Unsplash [Q0oLHnQpoMw](https://unsplash.com/photos/Q0oLHnQpoMw) (photo-1672579738105-227fa89d0527) | Kochi, Kerala | Alpine chalet; US home |
| about/who-we-are | Pexels [29353316](https://www.pexels.com/photo/29353316/) | Kochi, Kerala | Contemporary home with pool |
| about/vision, why-us/commitment | Unsplash [z-oedQUuJms](https://unsplash.com/photos/z-oedQUuJms) (photo-1677559401235-fe6d5ba9a4df) | "Typical Kerala Home" | Modern home with pool |
| about/mission | Pexels [33452539](https://www.pexels.com/photo/33452539/) | Kochi, Kerala | Western living room |
| about/commitment | Pexels [33721710](https://www.pexels.com/photo/33721710/) | Kerala | Living room with fireplace |
| contact/contact-hero | Unsplash [W9NgQjRX7ZE](https://unsplash.com/photos/W9NgQjRX7ZE) (photo-1642667670006-6b3059ccf96d) | Fort Kochi, Kochi | Timber-clad modern home |
| contact/contact-cta | Pexels [39917502](https://www.pexels.com/photo/39917502/) | Kerala | Modern home |
| how/how-hero, services-page/services-cta | Unsplash [oXmub4igb6c](https://unsplash.com/photos/oXmub4igb6c) (photo-1685677260135-e3c8f193ba7b) | Chettipadi, Malappuram | Duplicate of old hero-villa; modern home |
| how/how-cta | Pexels [4117971](https://www.pexels.com/photo/4117971/) | Kochi, Kerala | Modern home |
| how/closer | Pexels [34946066](https://www.pexels.com/photo/34946066/) | Kerala | Living room with fireplace |
| sections/cta-villa | Pexels [38229395](https://www.pexels.com/photo/38229395/) | Kerala | Villa with pool |
| sections/intro-house (also Service Areas NRI section) | Unsplash [mMTt4rBFpNs](https://unsplash.com/photos/mMTt4rBFpNs) (photo-1595757200517-9a96d4c8bc2c) | Fort Kochi (heritage building now used as a café) | Queenslander-style house |
| services-page/services-hero | Pexels [30203378](https://www.pexels.com/photo/30203378/) | Kochi, Kerala | Modern home with pool |
| services-page/services-intro | Pexels [40335271](https://www.pexels.com/photo/40335271/) | Kerala | US colonial house |
| services/property | Pexels [36394963](https://www.pexels.com/photo/36394963/) | Kochi | US suburban house |
| why-us/why-hero | Pexels [37647010](https://www.pexels.com/photo/37647010/) | Alappuzha, Kerala | Duplicate of old intro-house |
| why-us/difference | Pexels [38244999](https://www.pexels.com/photo/38244999/) | Kochi, Kerala | Duplicate of old cta-villa |
| why-us/nri-kerala | Pexels [39917503](https://www.pexels.com/photo/39917503/) | Kochi, Kerala | Backwater houseboat (fewer backwater photos) |

### Other photos (Unsplash)

Source IDs (`https://images.unsplash.com/photo-<id>`). Rows for the files above are kept to record the previous source.

| File | Unsplash photo ID |
|---|---|
| hero/hero-villa (slide 1) | 1600585154340-be6161a56a0c (previous; replaced) |
| hero/hero-interior (slide 2) | 1600607687939-ce8a6c25118c (previous; replaced) |
| hero/hero-roof-care (slide 3) | 1635424710928-0544e8512eae (previous; replaced) |
| sections/intro-house | 1564013799919-ab600027ffc6 (previous; replaced) |
| services/plumbing | 1585704032915-c3400ca199e7 |
| services/electrical | 1621905251189-08b45d6a269e |
| services/cleaning | 1581578731548-c64695cc6952 |
| services/repairs | 1504148455328-c376907d081c |
| services/garden | 1617576683096-00fc8eecb3af |
| services/property | 1583608205776-bfd35f0d9f83 (previous; replaced) |
| sections/story-living | 1600210492486-724fe5c67fb0 |
| sections/story-garden | 1585320806297-9794b3e4eeae |
| sections/story-interior | 1618221195710-dd6b41faaea6 (spare, not currently used) |
| sections/kerala-backwaters | 1602216056096-3b40cc0c9944 |
| sections/cta-villa | 1613977257363-707ba9348227 (previous; replaced) |
| about/about-hero | 1613490493576-7fde63acd811 (previous; replaced) |
| about/who-we-are | 1512917774080-9991f1c4c750 (previous; replaced) |
| about/approach | 1586023492125-27b2c045efd7 |
| about/mission | 1560448204-e02f11c3d0e2 (previous; replaced) |
| about/vision | 1580587771525-78b9dba3b914 (previous; replaced) |
| about/commitment | 1505691938895-1758d7feb511 (previous; replaced) |
| about/about-cta | 1568605114967-8130f3a36994 (previous; replaced) |
| contact/contact-hero | 1600047509807-ba8f99d2cdde (previous; replaced) |
| contact/contact-cta | 1600596542815-ffad4c1539a9 (previous; replaced) |
