"""
Editable homepage content for Karyasthar Property Care.

Everything that repeats on the page lives here so it can be edited in one
place and later moved into database models (MySQL, phase 2) without touching
the templates. Items marked PLACEHOLDER need real business details before launch.
"""

# ---------------------------------------------------------------------------
# Contact details. PLACEHOLDER: replace with the real ones.
# While `is_placeholder` is True the templates show these as plain text rather
# than live tel:, mailto: or WhatsApp links, so visitors never hit a dead link.
# ---------------------------------------------------------------------------
CONTACT = {
    'is_placeholder': True,
    'phone_display': '+91 XXXXX XXXXX',
    'phone_href': '',              # e.g. 'tel:+919800000000'
    'whatsapp_display': '+91 XXXXX XXXXX',
    'whatsapp_href': '',           # e.g. 'https://wa.me/919800000000'
    'email': 'info@example.com',
    'address_lines': ['Thiruvananthapuram', 'Kerala, India'],
    'hours': 'Office hours to be confirmed',
    # Contact page (/contact/). Leave empty until confirmed; the page then shows
    # a clearly marked placeholder instead of a link.
    'whatsapp_number': '',         # digits with country code, no + or spaces, e.g. '919800000000'
    'office_address': '',          # full street address of the office, once confirmed
    # Google Maps. Every map and map link on the site is built from `map_query`.
    # It shows Thiruvananthapuram for now; once the office address is confirmed,
    # put the full address here (e.g. 'Karyasthar Property Care, <street>, Pattom,
    # Thiruvananthapuram, Kerala 695004') and the maps will point to the office.
    'map_query': 'Thiruvananthapuram, Kerala, India',
    'map_zoom': 12,                # 12 shows the city; use about 16 for an exact office address
    'maps_url': '',                # optional: your Google Business Profile / shared Maps link (overrides map_query)
    'map_embed_url': '',           # optional: src from Google Maps "Share > Embed a map" (overrides map_query)
}

# Prefilled text for the WhatsApp chat button on the Contact page.
WHATSAPP_MESSAGE = ('Hello Karyasthar Property Care, I would like to enquire about home maintenance '
                    'services for my property in Kerala.')

# PLACEHOLDER: add each profile URL once the accounts exist. Empty URLs show as
# muted "coming soon" icons rather than broken links.
SOCIAL_LINKS = [
    {'name': 'Facebook', 'icon': 'facebook', 'url': ''},
    {'name': 'Instagram', 'icon': 'instagram', 'url': ''},
    {'name': 'LinkedIn', 'icon': 'linkedin', 'url': ''},
    {'name': 'YouTube', 'icon': 'youtube', 'url': ''},
]

# Hero slides are no longer here: they live in the database (core.models.HeroSlide) and are managed in the
# admin under Website content > Hero slides. static/images/hero/ keeps the original photos (copied in by
# migration 0007, and still the default social sharing image in base.html).

# Services are no longer here: they live in the database (core.models.Service) and are managed in the admin
# under Website content > Services: home page cards, footer, Services page cards and detail sections, the
# Service Areas page and the enquiry form options. Copied in by migration 0009, photos included.

# Homepage "How We Work" (templates/sections/how_it_works.html). 'icon' is an id from
# templates/partials/icons.html without the "i-" prefix; each step can have one or more paragraphs.
STEPS = [
    {'number': '01', 'icon': 'search', 'title': 'Registration & Property Inspection',
     'paragraphs': ['Once a customer registers with us, our team of expert inspectors will thoroughly inspect their home '
                    'and surrounding areas to identify existing issues and maintenance requirements.']},
    {'number': '02', 'icon': 'video', 'title': 'Detailed Inspection Report',
     'paragraphs': ['After the inspection, we provide the customer with a comprehensive report that includes video '
                    'documentation, allowing them to understand the property\'s condition and identified issues.']},
    {'number': '03', 'icon': 'receipt', 'title': 'Discussion, Estimation & Work Execution',
     'paragraphs': ['We discuss the inspection findings with the customer and understand their specific requirements.',
                    'Based on the discussion, we address the identified issues, prepare a detailed cost estimate and '
                    'proceed with executing the approved work.']},
    {'number': '04', 'icon': 'clipboard', 'title': 'Final Inspection & Report',
     'paragraphs': ['After completing the work, our team conducts another inspection and provides the customer with a '
                    'final report documenting the completed work.']},
]

LONG_TERM_CARE = {
    'title': 'Monthly Inspection & Long-Term Maintenance',
    'paragraphs': ['If customers entrust us with the long-term maintenance of their property, we provide regular monthly '
                   'inspections to monitor the condition of their home and surroundings.',
                   'Our goal is to ensure that the property remains well-maintained and that potential issues are '
                   'identified early.'],
}

REASONS = [
    {'icon': 'map-pin', 'title': 'Local Property Care Team', 'text': 'A team based in Thiruvananthapuram that knows the city, the climate and the homes here.'},
    {'icon': 'globe', 'title': 'Convenient Support for NRI Homeowners', 'text': 'Arrange work from anywhere by phone, WhatsApp or email, across time zones.'},
    {'icon': 'layers', 'title': 'Multiple Maintenance Services', 'text': 'Plumbing, electrical, cleaning, repairs and garden care from a single contact.'},
    {'icon': 'clipboard', 'title': 'Transparent Service Coordination', 'text': 'Scope and estimated cost are agreed with you before any work begins.'},
    {'icon': 'sliders', 'title': 'Flexible Maintenance Requirements', 'text': 'One-time jobs, regular upkeep or a custom schedule, planned around your needs.'},
    {'icon': 'heart', 'title': 'Customer-Focused Approach', 'text': 'We look after your home the way you would want it looked after.'},
]

# ---------------------------------------------------------------------------
# Service areas: the ONE list of locations for the whole site.
# PLACEHOLDER: proposed coverage only; confirm with the business before launch.
#
# 'confirmed': set to True only once the business confirms it serves that
#   location. The Service Areas page (/service-areas/) shows a location card and
#   map marker ONLY for confirmed entries, and the Services and Why Choose Us
#   pages list only confirmed entries as current coverage. Unconfirmed entries
#   stay hidden there. (The homepage and Contact page show this list as
#   "proposed coverage areas, to be confirmed".)
# To add a location, copy an entry and fill in every field. To remove one,
#   delete its entry.
# 'lat' / 'lng': real coordinates; they place the marker on the Kerala map.
# 'x' / 'y': pin position on the illustrated Thiruvananthapuram map
#   (viewBox 520 x 440), roughly following the real position. Not to scale.
#   Locations outside the city: leave x / y as None (Kerala map only).
# 'description': PLACEHOLDER copy; keep it factual, with no response times or
#   guarantees.
# 'image': a photo from static/images/ without the '-640.webp' / '-1200.webp'
#   suffix. PLACEHOLDER: replace with a real photo of the area if available.
# ---------------------------------------------------------------------------
SERVICE_AREAS = [
    {'slug': 'kazhakkoottam', 'name': 'Kazhakkoottam', 'district': 'Thiruvananthapuram', 'confirmed': False,
     'lat': 8.5672, 'lng': 76.8735, 'x': 112, 'y': 78,
     'description': 'Maintenance support for homes and apartments in and around Kazhakkoottam.',
     'image': 'images/sections/intro-house', 'alt': 'A heritage two-storey Kerala house with a tiled roof and a wide lawn'},
    {'slug': 'sreekaryam', 'name': 'Sreekaryam', 'district': 'Thiruvananthapuram', 'confirmed': False,
     'lat': 8.5480, 'lng': 76.9170, 'x': 250, 'y': 142,
     'description': 'Maintenance support for homes and apartments in and around Sreekaryam.',
     'image': 'images/services/property', 'alt': 'The tiled verandah and courtyard of a traditional Kerala home'},
    {'slug': 'pattom', 'name': 'Pattom', 'district': 'Thiruvananthapuram', 'confirmed': False,
     'lat': 8.5222, 'lng': 76.9420, 'x': 318, 'y': 226,
     'description': 'Maintenance support for homes and apartments in and around Pattom.',
     'image': 'images/about/vision', 'alt': 'A tiled-roof Kerala home behind a garden path lined with potted plants'},
    {'slug': 'kowdiar', 'name': 'Kowdiar', 'district': 'Thiruvananthapuram', 'confirmed': False,
     'lat': 8.5212, 'lng': 76.9600, 'x': 400, 'y': 204,
     'description': 'Maintenance support for homes and apartments in and around Kowdiar.',
     'image': 'images/about/who-we-are', 'alt': 'An older two-storey Kerala house with a tiled roof among coconut palms'},
    {'slug': 'vazhuthacaud', 'name': 'Vazhuthacaud', 'district': 'Thiruvananthapuram', 'confirmed': False,
     'lat': 8.4975, 'lng': 76.9620, 'x': 376, 'y': 300,
     'description': 'Maintenance support for homes and apartments in and around Vazhuthacaud.',
     'image': 'images/sections/cta-villa', 'alt': 'A two-storey Kerala home with a stone-paved drive and a leafy garden'},
]

# Where the business is based (from CONTACT). Shown on the Service Areas page as
# "Our base", which is not the same thing as confirmed service coverage.
SERVICE_BASE = {'name': 'Thiruvananthapuram', 'lat': 8.5241, 'lng': 76.9366}

# Testimonials are no longer here: they live in the database (core.models.Testimonial) and are managed in the
# admin under Website content > Testimonials.

# FAQS is no longer here: FAQs live in the database (core.models.FAQ) and are managed in the admin under
# Website content > FAQs (copied in by migration 0011).

PROPERTY_TYPES = ['Independent house / villa', 'Apartment / flat', 'Row house / gated villa', 'Plot with building', 'Other']
FREQUENCIES = ['One-time', 'Weekly', 'Monthly', 'Custom']


# ---------------------------------------------------------------------------
# About Us page (/about/)
# Only business information supplied by Karyasthar. No founding year, team size,
# experience figures, certifications, guarantees or customer counts.
# ---------------------------------------------------------------------------
ABOUT_CHALLENGES = [
    {
        'title': 'Unoccupied Properties',
        'text': 'Houses remaining closed for extended periods can develop maintenance and cleanliness issues.',
    },
    {
        'title': 'Delayed Maintenance',
        'text': 'Minor plumbing, electrical and household problems can become bigger concerns when left unattended.',
    },
    {
        'title': 'Lack of Local Assistance',
        'text': 'Homeowners living abroad often struggle to find reliable people to coordinate their property maintenance.',
    },
]

ABOUT_APPROACH = [
    {'title': 'Understand Your Requirements', 'text': "We understand your property's needs and the services you require."},
    {'title': 'Coordinate the Services', 'text': 'We help coordinate the appropriate maintenance services.'},
    {'title': 'Focus on Quality', 'text': 'We aim to ensure that the agreed work is properly carried out.'},
    {'title': 'Keep You Informed', 'text': 'We communicate with homeowners regarding the maintenance work and its progress.'},
]

ABOUT_VALUES = [
    {'icon': 'map-pin', 'title': 'Local Expertise',
     'text': 'Based in Thiruvananthapuram, with a practical understanding of local homes, weather and maintenance needs.'},
    {'icon': 'globe', 'title': 'Convenient Property Care',
     'text': 'Arrange the care your home needs by phone, WhatsApp or email, wherever you live.'},
    {'icon': 'layers', 'title': 'Multiple Maintenance Services',
     'text': 'Plumbing, electrical work, cleaning, repairs and garden care, brought together under one roof.'},
    {'icon': 'sliders', 'title': 'Flexible Service Requirements',
     'text': 'One-time jobs or regular upkeep, planned around what your property actually needs.'},
    {'icon': 'clipboard', 'title': 'Transparent Coordination',
     'text': 'The work is discussed with you before it begins, and you are kept informed as it progresses.'},
    {'icon': 'heart', 'title': 'Customer-Focused Approach',
     'text': 'Your priorities guide how the care of your home is planned and carried out.'},
]


# ---------------------------------------------------------------------------
# Contact page (/contact/)
# ---------------------------------------------------------------------------
# CONTACT_FAQS: see core.models.FAQ (admin: Website content > FAQs).


# ---------------------------------------------------------------------------
# Our Services page (/services/)
# ---------------------------------------------------------------------------
# Services (cards and detail sections): see core.models.Service. Their "examples of what we can help with"
# lists are PROPOSED CONTENT, not confirmed contractual services: edit them in the admin, and add no
# qualifications, warranties or guarantees unless they are confirmed.

MAINTENANCE_REASONS = [
    {'icon': 'clipboard', 'title': 'Minor issues are noticed early',
     'text': 'Regular attention helps identify small problems, such as a slow leak or a faulty switch, while they are still simple to address.'},
    {'icon': 'sparkle', 'title': 'Living spaces stay clean',
     'text': 'Routine cleaning keeps dust and damp in check, so rooms stay fresh and ready whenever you return.'},
    {'icon': 'zap', 'title': 'Plumbing and electrical systems keep working',
     'text': 'Periodic checks on taps, drains, switches and lighting help keep essential systems in working order.'},
    {'icon': 'leaf', 'title': 'Outdoor spaces stay cared for',
     'text': 'Regular garden upkeep keeps compounds from becoming overgrown, especially through the monsoon.'},
    {'icon': 'home', 'title': 'Avoidable deterioration is less likely',
     'text': 'Consistent care reduces the likelihood of avoidable wear, particularly in homes that stay unoccupied.'},
]

SERVICE_STEPS = [
    {'number': '01', 'title': 'Tell Us What You Need', 'text': 'Share your property details and the services you are looking for.'},
    {'number': '02', 'title': 'Discuss Your Requirements', 'text': 'Our team contacts you to understand the maintenance requirements.'},
    {'number': '03', 'title': 'Review the Proposal', 'text': 'Discuss the work scope and estimated cost before proceeding.'},
    {'number': '04', 'title': 'Get Your Property Maintained', 'text': 'Our team coordinates the approved maintenance work.'},
]

# True as soon as any entry in SERVICE_AREAS has 'confirmed': True. Do not set by
# hand: confirm locations one by one in SERVICE_AREAS instead.
SERVICE_AREAS_CONFIRMED = any(area['confirmed'] for area in SERVICE_AREAS)

# SERVICE_FAQS: see core.models.FAQ (admin: Website content > FAQs).


# ---------------------------------------------------------------------------
# Why Choose Us page (/why-choose-us/)
# ---------------------------------------------------------------------------
# Keep every statement here true to how the business works. Do not add customer
# counts, years of experience, awards, certifications, insurance, guarantees,
# response times or 24/7 claims unless they are confirmed.
WHY_REASONS = [
    {'icon': 'map-pin', 'title': 'Local Property Care',
     'text': 'Based in Thiruvananthapuram, we provide local property maintenance support within our operational service areas, helping homeowners coordinate essential home care.'},
    {'icon': 'globe', 'title': 'Convenience for NRIs',
     'text': 'Living abroad should not make property maintenance unnecessarily difficult. Our service enquiry process allows homeowners to communicate their requirements from wherever they are.'},
    {'icon': 'layers', 'title': 'Multiple Services Under One Roof',
     'text': 'From plumbing and electrical maintenance to cleaning, repairs and garden upkeep, we bring different home maintenance requirements together.'},
    {'icon': 'sliders', 'title': 'Flexible Service Requirements',
     'text': 'Whether you need a one-time repair or recurring maintenance, you can discuss your requirements with our team and explore suitable arrangements.'},
    {'icon': 'clipboard', 'title': 'Transparent Coordination',
     'text': 'We believe in clear communication about service requirements, proposed work and estimated costs before maintenance begins.'},
    {'icon': 'heart', 'title': 'Customer-Focused Approach',
     'text': "Every property has different maintenance needs. We aim to understand each homeowner's requirements and coordinate services accordingly."},
]

NRI_BLOCKS = [
    {'icon': 'globe', 'title': 'Convenient Enquiry From Anywhere',
     'text': 'Share your requirements online and choose to be contacted by phone, WhatsApp or email, from whichever country you call home today.'},
    {'icon': 'map-pin', 'title': 'Local Maintenance Coordination',
     'text': 'Our team in Thiruvananthapuram coordinates the agreed work locally, giving you one point of contact for your property.'},
    {'icon': 'sliders', 'title': 'Flexible Property Care Requirements',
     'text': 'Arrange a one-time job before a visit home, or discuss regular upkeep while the house stays unoccupied.'},
]

PHILOSOPHY = [
    {'number': '01', 'title': 'Understand', 'text': "We first understand your property's requirements and maintenance needs."},
    {'number': '02', 'title': 'Coordinate', 'text': 'We coordinate the appropriate services based on the agreed scope.'},
    {'number': '03', 'title': 'Maintain', 'text': 'We focus on completing the approved maintenance work appropriately.'},
    {'number': '04', 'title': 'Communicate', 'text': 'We keep communication clear throughout the service coordination process.'},
]

TRANSPARENCY_POINTS = [
    {'icon': 'clipboard', 'title': 'Clear Service Discussions',
     'text': 'We talk through what your property needs before any work is suggested.'},
    {'icon': 'check', 'title': 'Agreed Work Scope',
     'text': 'The proposed work, estimated cost and arrangements are agreed with you before anything proceeds.'},
    {'icon': 'phone', 'title': 'Customer Communication',
     'text': 'You are kept informed through your preferred contact method while the work is coordinated.'},
]

# Set to True ONLY once the business confirms it shares photographs or videos
# after maintenance visits. It adds a "Work Updates" highlight to the page.
WORK_REPORTS_CONFIRMED = False
WORK_REPORTS_POINT = {'icon': 'layers', 'title': 'Work Updates',
                      'text': 'Photographs of completed work can be shared with you after maintenance visits.'}

# WHY_FAQS: see core.models.FAQ (admin: Website content > FAQs).


# ---------------------------------------------------------------------------
# How It Works page (/how-it-works/)
# ---------------------------------------------------------------------------
# Describes the enquiry-based process only. Do not add response times, live
# tracking, automatic scheduling or photo/video reports unless confirmed
# (see WORK_REPORTS_CONFIRMED above, shared with the Why Choose Us page).
HOW_STEPS = [
    {'number': '01', 'title': 'Submit Your Enquiry', 'image': 'images/how/step-enquiry',
     'alt': 'A person filling in an online form on a laptop while holding a smartphone',
     'text': 'Tell us about your property, where it is located and the maintenance services you require. You can contact us through our website enquiry form or WhatsApp.'},
    {'number': '02', 'title': 'Discuss Your Requirements', 'image': 'images/how/step-discuss',
     'alt': 'Two people in conversation, discussing details shown on a tablet',
     'text': 'Our team gets in touch to understand your property, discuss the required services and learn more about your maintenance expectations.'},
    {'number': '03', 'title': 'Review and Approve the Proposal', 'image': 'images/how/step-proposal',
     'alt': 'Printed documents, a calculator and a pen laid out for reviewing an estimate',
     'text': 'We discuss the proposed work, service requirements and estimated costs. You can review the details and approve the work before we proceed.'},
    {'number': '04', 'title': 'Get Your Property Maintained', 'image': 'images/how/step-maintain',
     'alt': 'A technician in protective glasses carrying out maintenance work with a power tool',
     'text': 'Once the work is approved, our team coordinates the required maintenance services and communicates with you according to the agreed arrangements.'},
]

ENQUIRY_DETAILS = ['Contact information', 'Property location and local body details', 'Property type',
                   'A local contact person (optional)', 'Required services',
                   'Maintenance frequency preference', 'Additional requirements']

HOW_DETAILS = [
    {'number': '01', 'title': 'Tell Us About Your Property',
     'text': 'Everything starts with a short enquiry. The more we know about your home, the better we can understand what it needs. In the enquiry form you can share:',
     'list': ENQUIRY_DETAILS},
    {'number': '02', 'title': 'Speak With Our Team',
     'text': 'A member of our team contacts you by your preferred method, whether phone, WhatsApp or email. Together we talk through your property, the work you have in mind and anything specific to the home, so the scope of maintenance is clear before anything is proposed.'},
    {'number': '03', 'title': 'Understand the Proposed Work',
     'text': 'We then explain the services we propose and the estimated cost. You have time to review the details, ask questions and ask for changes. Nothing proceeds until you approve it.'},
    {'number': '04', 'title': 'Arrange the Maintenance',
     'text': 'Once you approve the work, our team coordinates it according to the arrangements agreed with you, including timing and access to the property, and keeps you informed through your preferred contact method.'},
]

ABROAD_POINTS = [
    {'number': '01', 'title': 'Enquire From Anywhere', 'text': 'Submit your property maintenance enquiry online or contact the team remotely.'},
    {'number': '02', 'title': 'Discuss Requirements Remotely', 'text': 'Explain your property needs through phone or WhatsApp.'},
    {'number': '03', 'title': 'Approve Before Work Begins', 'text': 'Review the proposed service scope and estimated costs before confirming the work.'},
]

COORDINATION_POINTS = [
    {'icon': 'clipboard', 'title': 'Understand the Requirements',
     'text': 'We listen first, so we understand your property and what you expect from the work.'},
    {'icon': 'check', 'title': 'Agree on the Work Scope',
     'text': 'The proposed work and estimated cost are explained and agreed with you before anything begins.'},
    {'icon': 'layers', 'title': 'Coordinate the Approved Services',
     'text': 'The approved work is coordinated as agreed, with communication through your preferred method.'},
]

FLEX_OPTIONS = [
    {'icon': 'hammer', 'title': 'One-Time Maintenance',
     'text': 'A specific repair or a single job, such as fixing a leak or a deep clean before you visit.',
     'example': 'A repair, a clean-up or a pre-visit check'},
    {'icon': 'sliders', 'title': 'Regular Maintenance',
     'text': 'Discuss weekly, monthly or custom upkeep for a home that is lived in or left unoccupied.',
     'example': 'Ongoing cleaning, garden or general upkeep'},
    {'icon': 'layers', 'title': 'Multiple Service Requirements',
     'text': 'Combine several services, such as plumbing, cleaning and garden care, in one enquiry.',
     'example': 'Several jobs discussed together'},
]

# HOW_FAQS: see core.models.FAQ (admin: Website content > FAQs).

WORK_UPDATES_POINT = {'icon': 'layers', 'title': 'Work Updates',
                      'text': 'Photographs of completed work can be shared with you after maintenance visits.'}


# ---------------------------------------------------------------------------
# Service Areas page (/service-areas/)
# ---------------------------------------------------------------------------
# Locations come from SERVICE_AREAS above; only confirmed ones are shown.
# Do not claim coverage, response times, 24/7 availability, real-time
# monitoring or automated property reports unless the business confirms them.
AREA_NRI_POINTS = [
    {'icon': 'globe', 'title': 'Easy communication from abroad',
     'text': 'Send an enquiry from any country and choose to be contacted by phone, WhatsApp or email.'},
    {'icon': 'clipboard', 'title': 'Enquiry-based coordination',
     'text': 'Every request starts with an enquiry, so the work is planned around your property and your requirements.'},
    {'icon': 'phone', 'title': 'Requirements discussed first',
     'text': 'Our team talks through what your home needs, including access to the property, before anything is arranged.'},
    {'icon': 'check', 'title': 'You approve the scope and estimate',
     'text': 'The proposed work and its estimated cost are shared with you, and nothing proceeds until you approve it.'},
]

# The first answer is replaced automatically with the confirmed locations once
# any entry in SERVICE_AREAS is confirmed (see core/views.py).
# AREA_FAQS: see core.models.FAQ (admin: Website content > FAQs).


# ---------------------------------------------------------------------------
# Legal pages: Privacy Policy (/privacy-policy/) and Terms & Conditions (/terms-and-conditions/)
#
# DRAFT CONTENT, NOT LEGALLY APPROVED. The wording lives in templates/sections/legal/ and must be reviewed by
# the client and an Indian legal professional before publication. See docs/legal-review-checklist.md.
#
# Every value below that is None is UNCONFIRMED. While it is None the pages use neutral wording that stays
# true either way (e.g. "agreed with you before work begins"); placeholder text is never shown to visitors.
# `python manage.py check --deploy` lists every value that is still None (core/checks.py).
# ---------------------------------------------------------------------------
LEGAL = {
    # "Last updated" dates (datetime.date). Hidden until set: do not invent them.
    'privacy_last_updated': None,
    'terms_last_updated': None,
    # Registered legal entity, e.g. 'Karyasthar Property Care Private Limited' or the proprietor's trading name.
    # Until confirmed, the pages use the trading name "Karyasthar Property Care".
    'legal_entity_name': None,
    # Privacy / grievance contact. Until set, the pages fall back to CONTACT (once it is no longer a placeholder)
    # and otherwise point visitors to the Contact page.
    'privacy_contact_name': None,      # person or role who answers privacy questions, e.g. 'Grievance Officer'
    'privacy_email': None,             # e.g. 'privacy@<domain>'; falls back to CONTACT['email']
    'business_address': None,          # registered or business address; falls back to CONTACT['office_address']
    # Where the website and enquiry records are hosted, e.g. 'India' or 'Singapore'. Shown only once confirmed.
    'hosting_location': None,
    # How long enquiry records are kept, as a sentence, e.g. 'We keep enquiries that do not lead to work for
    # 12 months.' Until confirmed the policy describes the purposes that decide retention, with no fixed period.
    'retention_policy': None,
    # Commercial terms, each as one or two sentences. Until confirmed: "as agreed with you before work begins".
    'payment_terms': None,             # methods, timing, advances, taxes
    'cancellation_policy': None,       # notice, charges, rescheduling
    'bill_payment_terms': None,        # Bill Payments: how bills are funded (advance or reimbursement), receipts, any service charge
    # Who carries out the work: own staff, independent professionals, or both. Until confirmed the terms say
    # "members of our team or skilled workers and service providers we coordinate".
    'service_provider_model': None,
    # e.g. 'the laws of India'. Courts/jurisdiction only once confirmed with legal counsel.
    'governing_law': None,
    'jurisdiction': None,              # e.g. 'the courts at Thiruvananthapuram, Kerala'
}

# Table of contents for each page: (anchor id, heading). The headings in the section templates must match
# (core/tests.py checks this).
PRIVACY_SECTIONS = [
    ('introduction', 'Introduction'),
    ('information-we-collect', 'Information We Collect'),
    ('enquiry-forms', 'Information from Our Enquiry Form'),
    ('how-we-use-information', 'How We Use Your Information'),
    ('communication-channels', 'Phone, Email and WhatsApp'),
    ('cookies', 'Cookies and Third-Party Content'),
    ('sharing', 'Sharing Your Information'),
    ('international-transfers', 'International Data Transfers'),
    ('storage-and-retention', 'Storage and Retention'),
    ('security', 'Information Security'),
    ('your-rights', 'Your Privacy Rights'),
    ('children', "Children's Privacy"),
    ('third-party-websites', 'Third-Party Websites'),
    ('policy-updates', 'Changes to This Policy'),
    ('contact', 'Contact Us'),
]

TERMS_SECTIONS = [
    ('acceptance', 'Introduction and Acceptance'),
    ('about-us', 'About Karyasthar Property Care'),
    ('website-use', 'Using Our Website'),
    ('enquiries', 'Enquiries and Service Requests'),
    ('service-areas', 'Service Availability and Coverage'),
    ('proposals', 'Quotations and Service Proposals'),
    ('scope-of-work', 'Approval and Scope of Work'),
    ('pricing-and-payments', 'Pricing and Payments'),
    ('scheduling-and-access', 'Scheduling and Property Access'),
    ('customer-responsibilities', 'Your Responsibilities'),
    ('cancellation', 'Cancellation and Rescheduling'),
    ('service-providers', 'Who Carries Out the Work'),
    ('liability', 'Property Damage and Liability'),
    ('website-information', 'Information on This Website'),
    ('intellectual-property', 'Intellectual Property'),
    ('privacy', 'Privacy'),
    ('changes', 'Changes to These Terms'),
    ('governing-law', 'Governing Law and Disputes'),
    ('contact', 'Contact Us'),
]
