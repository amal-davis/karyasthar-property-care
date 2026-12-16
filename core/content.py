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

# Hero carousel. The first slide's image is preloaded in home.html; the others
# load after the page has finished loading. Images: static/images/hero/<image>-960|1920.webp
HERO_SLIDES = [
    {
        'key': 'brand',
        'indicator': 'Home care',
        'label': 'Property Care & Home Maintenance · Thiruvananthapuram',
        'title_lines': ['Are you abroad?', 'Your home is safe with us.'],
        'text': 'Wherever life takes you, we ensure your home receives the care and attention it deserves.',
        'image': 'images/hero/hero-villa',
        'alt': 'A contemporary two-storey home at dusk, its lights on, set in a green lawn beneath a large tree',
        'position': '62% 50%',
        'primary': {'label': 'Request a Service', 'href': '#enquiry'},
        'secondary': {'label': 'Explore Our Services', 'href': '#services'},
    },
    {
        'key': 'maintenance',
        'indicator': 'Maintenance',
        'label': 'Plumbing · Electrical · Cleaning · Repairs',
        'title_lines': ['നിങ്ങൾ വിദേശത്താണോ?', 'നിങ്ങളുടെ ഭവനം ഞങ്ങളുടെ കയ്യിൽ സുരക്ഷിതം'],
        'title_lang': 'ml',  # Malayalam: rendered in Noto Sans Malayalam
        'text': "From plumbing and electrical repairs to cleaning and regular maintenance, we've got your property covered.",
        'image': 'images/hero/hero-interior',
        'alt': 'A bright, well-kept contemporary living room with a timber feature wall and open kitchen',
        'position': '70% 55%',
        'primary': {'label': 'Discover Our Services', 'href': '#services'},
        'secondary': {'label': 'Contact Us', 'href': '#contact'},
    },
    {
        'key': 'nri',
        'indicator': 'NRI homeowners',
        'label': 'For Homeowners Living Abroad',
        'title_lines': ['Karyasthar', 'The ultimate word in services'],
        'text': 'Reliable local property care for homeowners living abroad. Your home stays in good hands.',
        'image': 'images/hero/hero-roof-care',
        'alt': 'A maintenance professional wearing a safety harness carrying out roof upkeep on a family home',
        'position': '72% 40%',
        'primary': {'label': 'Talk to Our Team', 'href': '#contact'},
        'secondary': {'label': 'Learn More', 'href': '#about'},
    },
]

SERVICES = [
    {
        'slug': 'plumbing',
        'title': 'Plumbing Services',
        'short': 'Plumbing',
        'icon': 'droplet',
        'image': 'images/services/plumbing',
        'alt': 'Close-up of a chrome kitchen tap and basin',
        'description': 'Leaks, blocked drains, taps, tanks and pump checks. The small issues that grow quietly in a closed house.',
        'includes': ['Leak detection and repair', 'Taps, fittings and drains', 'Water tank and pump checks', 'Bathroom and kitchen plumbing'],
    },
    {
        'slug': 'electrical',
        'title': 'Electrical Services',
        'short': 'Electrical',
        'icon': 'zap',
        'image': 'images/services/electrical',
        'alt': 'Electrician in a safety helmet working on an electrical panel',
        'description': 'Safe checks and repairs for wiring, switchboards, lighting and fixtures, carried out by skilled electricians.',
        'includes': ['Switch, socket and light repairs', 'Fan and fixture installation', 'Wiring and distribution board checks', 'Inverter and appliance points'],
    },
    {
        'slug': 'cleaning',
        'title': 'Home Cleaning',
        'short': 'Cleaning',
        'icon': 'sparkle',
        'image': 'images/services/cleaning',
        'alt': 'Cleaner wiping down window shutters with gloved hands',
        'description': 'Routine and deep cleaning to keep an occupied or unoccupied home fresh, dust-free and ready to live in.',
        'includes': ['Regular home cleaning', 'Deep cleaning before a visit', 'Kitchen and bathroom cleaning', 'Dusting and airing closed rooms'],
    },
    {
        'slug': 'repairs',
        'title': 'General Repairs',
        'short': 'Repairs',
        'icon': 'hammer',
        'image': 'images/services/repairs',
        'alt': 'Cordless drill resting on a workshop floor',
        'description': 'Carpentry, doors, windows, fittings and minor civil work, coordinated by one point of contact.',
        'includes': ['Carpentry and furniture repair', 'Doors, windows and locks', 'Minor masonry and tiling', 'Painting and touch-ups'],
    },
    {
        'slug': 'garden',
        'title': 'Garden Maintenance',
        'short': 'Garden',
        'icon': 'leaf',
        'image': 'images/services/garden',
        'alt': 'Gardener pruning a green shrub with hand shears',
        'description': 'Lawns, hedges, plants and compound clearing, so the garden stays tidy in every monsoon.',
        'includes': ['Lawn and hedge trimming', 'Weeding and compound clearing', 'Plant care and watering', 'Seasonal garden clean-up'],
    },
    {
        'slug': 'property-maintenance',
        'title': 'Property Maintenance',
        'short': 'Property care',
        'icon': 'home',
        'image': 'images/services/property',
        'alt': 'Two-storey house with a sloping roof, lawn and palm trees',
        'description': 'Planned upkeep for your whole property. We coordinate the work you need, one-time or on a regular basis.',
        'includes': ['Periodic property visits', 'Upkeep of unoccupied homes', 'Coordinating multiple services', 'Updates shared with you'],
    },
]

STEPS = [
    {'number': '01', 'title': 'Submit Your Enquiry', 'text': 'Tell us about your property and the services you require.'},
    {'number': '02', 'title': 'Discuss Your Requirements', 'text': 'Our team contacts you and understands your maintenance needs.'},
    {'number': '03', 'title': 'Get a Service Proposal', 'text': 'We discuss the work, scope and estimated cost.'},
    {'number': '04', 'title': 'We Take Care of Your Home', 'text': 'Our team coordinates the approved maintenance work.'},
]

REASONS = [
    {'icon': 'map-pin', 'title': 'Local Property Care Team', 'text': 'A team based in Thiruvananthapuram that knows the city, the climate and the homes here.'},
    {'icon': 'globe', 'title': 'Convenient Support for NRI Homeowners', 'text': 'Arrange work from anywhere by phone, WhatsApp or email, across time zones.'},
    {'icon': 'layers', 'title': 'Multiple Maintenance Services', 'text': 'Plumbing, electrical, cleaning, repairs and garden care from a single contact.'},
    {'icon': 'clipboard', 'title': 'Transparent Service Coordination', 'text': 'Scope and estimated cost are agreed with you before any work begins.'},
    {'icon': 'sliders', 'title': 'Flexible Maintenance Requirements', 'text': 'One-time jobs, regular upkeep or a custom schedule, planned around your needs.'},
    {'icon': 'heart', 'title': 'Customer-Focused Approach', 'text': 'We look after your home the way you would want it looked after.'},
]

# PLACEHOLDER: proposed coverage only; confirm with the business before launch.
# x / y place each pin on the illustrative map (viewBox 520 x 440), roughly
# following each locality's real position. Not to scale.
SERVICE_AREAS = [
    {'name': 'Kazhakkoottam', 'x': 112, 'y': 78},
    {'name': 'Sreekaryam', 'x': 250, 'y': 142},
    {'name': 'Pattom', 'x': 318, 'y': 226},
    {'name': 'Kowdiar', 'x': 400, 'y': 204},
    {'name': 'Vazhuthacaud', 'x': 376, 'y': 300},
]

# PLACEHOLDER: sample testimonials only. They are labelled as samples on the page.
# Replace them with real, consented client reviews, then set `is_sample` to False.
TESTIMONIALS = [
    {
        'is_sample': True,
        'quote': 'Sample review: a short, genuine quote from a client about the care their home received will appear here.',
        'author': 'Client name',
        'detail': 'Homeowner living abroad',
    },
    {
        'is_sample': True,
        'quote': 'Sample review: real feedback about service quality, communication and coordination will be shown in this space.',
        'author': 'Client name',
        'detail': 'Property owner, Thiruvananthapuram',
    },
    {
        'is_sample': True,
        'quote': 'Sample review: this card is a layout placeholder and does not describe an actual customer experience.',
        'author': 'Client name',
        'detail': 'NRI homeowner',
    },
    {
        'is_sample': True,
        'quote': 'Sample review: a verified comment about how a closed house was looked after will be added here.',
        'author': 'Client name',
        'detail': 'Homeowner, Gulf region',
    },
    {
        'is_sample': True,
        'quote': 'Sample review: placeholder text for feedback on a repair or maintenance job. Not a real customer review.',
        'author': 'Client name',
        'detail': 'Property owner, Kerala',
    },
    {
        'is_sample': True,
        'quote': 'Sample review: space for a genuine, consented testimonial once clients have used the service.',
        'author': 'Client name',
        'detail': 'NRI homeowner',
    },
]

FAQS = [
    {
        'question': 'Can I request home maintenance services while living abroad?',
        'answer': 'Yes. Karyasthar is designed for homeowners who live outside Kerala. Send an enquiry from anywhere and we will contact you by phone, WhatsApp or email to discuss what your home needs.',
    },
    {
        'question': 'Do you maintain houses that remain unoccupied?',
        'answer': 'Yes. Unoccupied homes benefit from regular cleaning, airing and inspection. We can arrange periodic upkeep so small problems are spotted and handled early.',
    },
    {
        'question': 'Can I request a one-time service?',
        'answer': 'Of course. Whether it is a deep clean before a family visit or a single repair, you can request a one-time service.',
    },
    {
        'question': 'Do you provide regular maintenance services?',
        'answer': 'Yes. We can coordinate weekly, monthly or custom maintenance schedules based on your property and requirements.',
    },
    {
        'question': 'Can I request multiple services together?',
        'answer': 'Yes. You can select several services in a single enquiry, such as cleaning, plumbing checks and garden maintenance, and we will coordinate them together.',
    },
    {
        'question': 'Which areas in Thiruvananthapuram do you cover?',
        'answer': 'We are based in Thiruvananthapuram and are confirming our coverage areas. If your property is in or around the city, send an enquiry and we will let you know.',
    },
]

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
CONTACT_FAQS = [
    {
        'question': 'Can I enquire about home maintenance services while living abroad?',
        'answer': 'Yes. Karyasthar is designed for homeowners who live outside Kerala or abroad. Send an enquiry from anywhere and we will discuss your requirements by phone, WhatsApp or email.',
    },
    {
        'question': 'Do you accept one-time maintenance requests?',
        'answer': 'Yes. You can request a one-time job, such as a repair or a deep clean before a family visit, as well as regular maintenance. Choose the option that suits you in the form.',
    },
    {
        'question': 'Can I request multiple services together?',
        'answer': 'Yes. Select every service you need in the enquiry form. We will look at your requirements together and help coordinate the work.',
    },
    {
        'question': 'How will your team contact me after submitting an enquiry?',
        'answer': 'We will reach you through the contact method you choose in the form: a phone call, WhatsApp or email. Please include your country code so we can contact you abroad.',
    },
    {
        'question': 'Which areas in Thiruvananthapuram do you cover?',
        'answer': 'We are based in Thiruvananthapuram and our service areas are being finalised. Share your property location in the form and we will confirm whether we can help.',
    },
    {
        'question': 'Can I discuss my property requirements through WhatsApp?',
        'answer': 'Yes. You can message us on WhatsApp to ask questions or describe what your property needs before sending a formal enquiry.',
    },
]


# ---------------------------------------------------------------------------
# Our Services page (/services/)
# ---------------------------------------------------------------------------
# PROPOSED CONTENT: the activities below are examples, not confirmed contractual
# services. Remove or edit any line the business does not provide; the page
# updates automatically. Do not add qualifications, warranties or guarantees
# unless they are confirmed.
# `enquiry_value` must match a value in Enquiry.SERVICES (core/models.py): it
# preselects that service on the Contact page form.
SERVICE_CATALOGUE = [
    {
        'slug': 'plumbing',
        'title': 'Plumbing Services',
        'icon': 'droplet',
        'enquiry_value': 'plumbing',
        'summary': "From everyday plumbing repairs to essential water system maintenance, we help keep your home's plumbing systems in proper working condition.",
        'card_image': 'images/services/plumbing',
        'card_alt': 'Close-up of a chrome kitchen tap and basin',
        'detail_image': 'images/services-page/detail-plumbing',
        'detail_alt': 'Water pipes, valves and a meter mounted on a brick wall',
        'intro': 'Leaks and blocked drains tend to grow quietly, especially in a home that stays closed for long periods. We help you arrange plumbing repairs and routine attention, so small issues are looked at before they become bigger ones.',
        'activities': [
            'Tap and faucet repairs',
            'Pipe leakage repairs',
            'Drainage maintenance',
            'Bathroom plumbing',
            'Water supply system maintenance',
        ],
    },
    {
        'slug': 'electrical',
        'title': 'Electrical Maintenance',
        'icon': 'zap',
        'enquiry_value': 'electrical',
        'summary': 'Get support for common residential electrical maintenance requirements, including lighting, switches, wiring and electrical repairs.',
        'card_image': 'images/services/electrical',
        'card_alt': 'Electrician in a safety helmet working on an electrical panel',
        'detail_image': 'images/services-page/detail-electrical',
        'detail_alt': 'A residential distribution board with rows of circuit breakers',
        'intro': 'Lighting, switches and wiring all need attention from time to time. We help you arrange common residential electrical repairs and maintenance, and the work is discussed with you before anything begins.',
        'activities': [
            'Switch and socket repairs',
            'Lighting installation and repairs',
            'Electrical wiring maintenance',
            'Electrical fault inspection',
            'General residential electrical maintenance',
        ],
    },
    {
        'slug': 'cleaning',
        'title': 'Home Cleaning',
        'icon': 'sparkle',
        'enquiry_value': 'home-cleaning',
        'summary': 'Keep your property fresh, clean and comfortable with regular home cleaning and deep cleaning services.',
        'card_image': 'images/services/cleaning',
        'card_alt': 'Cleaner wiping down window shutters with gloved hands',
        'detail_image': 'images/services-page/detail-cleaning',
        'detail_alt': 'A gloved hand spraying cleaning solution onto a wooden surface',
        'intro': 'Whether your home is lived in every day or waiting for your next visit, we help keep it clean, fresh and ready, with regular cleaning or a thorough deep clean.',
        'activities': [
            'Regular home cleaning',
            'Deep cleaning',
            'Kitchen cleaning',
            'Bathroom cleaning',
            'Cleaning for unoccupied properties',
        ],
    },
    {
        'slug': 'repairs',
        'title': 'General Repairs',
        'icon': 'hammer',
        'enquiry_value': 'general-repairs',
        'summary': 'Take care of everyday household repair requirements, including carpentry, doors, windows, painting and other minor maintenance work.',
        'card_image': 'images/services/repairs',
        'card_alt': 'Cordless drill resting on a workshop floor',
        'detail_image': 'images/services-page/detail-repairs',
        'detail_alt': 'A paint roller applying a fresh coat of light blue paint to a wall',
        'intro': "A sticking door, a loose fitting, a wall that needs fresh paint. We help take care of the everyday repairs every home needs, so the small jobs don't pile up.",
        'activities': [
            'Door and window repairs',
            'Carpentry work',
            'Minor household repairs',
            'Painting and touch-ups',
            'General fixture maintenance',
        ],
    },
    {
        'slug': 'garden',
        'title': 'Garden Maintenance',
        'icon': 'leaf',
        'enquiry_value': 'garden',
        'summary': 'Maintain the beauty and condition of your outdoor spaces through garden cleaning, lawn upkeep, trimming and plant care.',
        'card_image': 'images/services/garden',
        'card_alt': 'Gardener pruning a green shrub with hand shears',
        'detail_image': 'images/services-page/detail-garden',
        'detail_alt': 'A garden trowel, potting soil and a young plant ready for planting',
        'intro': "Kerala's climate keeps gardens growing fast. We help look after lawns, plants and outdoor areas, so your compound stays neat and cared for through every season.",
        'activities': [
            'Lawn maintenance',
            'Plant care',
            'Trimming and pruning',
            'Garden cleaning',
            'Outdoor property upkeep',
        ],
    },
    {
        'slug': 'property-maintenance',
        'title': 'General Property Maintenance',
        'icon': 'home',
        'enquiry_value': 'property-maintenance',
        'summary': "Support your property's overall upkeep through general maintenance, condition checks and coordination of essential repair requirements.",
        'card_image': 'images/services/property',
        'card_alt': 'Two-storey house with a sloping roof, lawn and palm trees',
        'detail_image': 'images/services-page/detail-property',
        'detail_alt': 'House keys resting beside a small model of a home',
        'intro': 'For homeowners who want one point of contact for the whole property, we help with general upkeep, condition checks and coordinating the repairs your home needs.',
        'activities': [
            'General property condition checks',
            'Preventive maintenance',
            'General upkeep',
            'Minor maintenance coordination',
            'General property care',
        ],
    },
]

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

# Set to True only once the business has confirmed the areas in SERVICE_AREAS.
# Until then the Services page does not present them as confirmed coverage.
SERVICE_AREAS_CONFIRMED = False

SERVICE_FAQS = [
    {'question': 'Can I request multiple maintenance services together?',
     'answer': 'Yes. You can select as many services as you need in a single enquiry, and our team will discuss them with you together.'},
    {'question': 'Do you provide one-time maintenance services?',
     'answer': 'Yes. You can request a one-time service, such as a single repair or a deep clean, with no ongoing commitment.'},
    {'question': 'Can I request regular home maintenance?',
     'answer': 'Yes. Let us know if you would like weekly, monthly or custom maintenance, and our team will discuss a suitable arrangement with you. There are no online subscriptions; everything is agreed directly with our team.'},
    {'question': 'Do you maintain unoccupied properties?',
     'answer': 'Yes. Our services are designed with unoccupied homes in mind. Cleaning, garden upkeep and general maintenance can be arranged while you are away.'},
    {'question': 'Can I enquire about services while living abroad?',
     'answer': 'Yes. You can send an enquiry from anywhere and choose to be contacted by phone, WhatsApp or email. The work itself is coordinated locally in Thiruvananthapuram.'},
    {'question': 'How can I request a quotation?',
     'answer': 'Send an enquiry with your property details and the services you need. Our team will contact you to understand the work and discuss the scope and estimated cost before anything proceeds.'},
    {'question': 'Which areas do you currently cover?',
     'answer': "We are based in Thiruvananthapuram and serve homes within our operational service areas. Mention your property's location in your enquiry and our team will confirm whether we can help."},
]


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

WHY_FAQS = [
    {'question': 'Why should I choose Karyasthar for my property maintenance?',
     'answer': 'Karyasthar brings essential home maintenance services together through one local point of contact in Thiruvananthapuram. Your requirements, the work scope and the estimated cost are discussed with you before anything proceeds.'},
    {'question': 'Can I request services while living abroad?',
     'answer': 'Yes. You can send an enquiry from anywhere and choose to be contacted by phone, WhatsApp or email. The work itself is coordinated locally in Thiruvananthapuram.'},
    {'question': 'Do you offer one-time and recurring maintenance?',
     'answer': 'Yes. You can request a single job or discuss weekly, monthly or custom maintenance. Arrangements are agreed directly with our team; there are no online subscriptions or automatic bookings.'},
    {'question': 'Can I request multiple home maintenance services?',
     'answer': 'Yes. You can select several services in one enquiry, such as cleaning, plumbing and garden upkeep, and our team will discuss them with you together.'},
    {'question': 'How are service requirements and quotations discussed?',
     'answer': 'After you send an enquiry, our team contacts you to understand the property and the work required. The proposed scope and estimated cost are discussed with you, and work only goes ahead once you agree.'},
    {'question': 'Which areas in Thiruvananthapuram do you cover?',
     'answer': "We are based in Thiruvananthapuram and serve homes within our operational service areas. Mention your property's location in your enquiry and our team will confirm whether we can help."},
]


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

ENQUIRY_DETAILS = ['Contact information', 'Property location', 'Property type', 'Required services',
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

HOW_FAQS = [
    {'question': 'How do I get started with Karyasthar?',
     'answer': 'Send an enquiry through our Contact page with your property details and the services you need. You can also reach our team by phone or WhatsApp.'},
    {'question': 'Can I submit an enquiry while living abroad?',
     'answer': 'Yes. The enquiry form works from anywhere, and you can choose to be contacted by phone, WhatsApp or email.'},
    {'question': 'What happens after submitting the enquiry?',
     'answer': 'Our team contacts you through your preferred method to understand the property and the work required, then discusses the proposed scope and estimated cost with you.'},
    {'question': 'Will I receive an estimate before the work begins?',
     'answer': 'Yes. The proposed work and its estimated cost are discussed with you before anything begins, and work only proceeds once you approve it.'},
    {'question': 'Can I approve the work remotely?',
     'answer': 'Yes. You can review and confirm the proposed work by phone, WhatsApp or email, without needing to be in Kerala.'},
    {'question': 'Can I request multiple maintenance services?',
     'answer': 'Yes. You can select several services in a single enquiry, and our team will discuss them with you together.'},
    {'question': 'Do I need to be present at the property during maintenance?',
     'answer': 'Not always, but it depends on the work. Access to the property, such as keys or a trusted local contact, is discussed and agreed with you along with the service requirements before the work is arranged.'},
    {'question': 'Can I request one-time or recurring maintenance?',
     'answer': 'Yes. You can request a single job or discuss regular maintenance. These are enquiry preferences agreed with our team; there are no online subscriptions, automatic bookings or online payments.'},
]

WORK_UPDATES_POINT = {'icon': 'layers', 'title': 'Work Updates',
                      'text': 'Photographs of completed work can be shared with you after maintenance visits.'}
