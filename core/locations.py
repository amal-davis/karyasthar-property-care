"""Kerala location data for the enquiry form: districts, taluks, villages and local bodies.

This module is the single source of truth. The form validates against it, the Contact page template renders the
dropdown options from it, and static/js/contact.js only filters those options in the browser.

Names are kept exactly as the client supplied them (including spelling variants such as "Karipooru / Karippooru").
Some villages appear under more than one taluk (e.g. Mannoorkara, Perumkulam, Veeranakavu): each taluk keeps its
own entry, because the stored value is always read together with its taluk.

To add a district's data later, add its taluks to TALUKS and each taluk's villages to VILLAGES (keyed by
(district, taluk)), and its local bodies to LOCAL_BODIES. Nothing else needs to change.
"""

DISTRICTS = [
    'Thiruvananthapuram', 'Kollam', 'Pathanamthitta', 'Alappuzha', 'Kottayam', 'Idukki', 'Ernakulam',
    'Thrissur', 'Palakkad', 'Malappuram', 'Kozhikode', 'Wayanad', 'Kannur', 'Kasaragod',
]

# district -> taluks. Only districts with client-supplied data are listed.
TALUKS = {
    'Thiruvananthapuram': [
        'Thiruvananthapuram', 'Nedumangadu', 'Chirayinkeezhu', 'Kattakada', 'Neyyattinkara', 'Varkala',
    ],
}

# (district, taluk) -> villages
VILLAGES = {
    ('Thiruvananthapuram', 'Thiruvananthapuram'): [
        'Andoorkonam', 'Attipra', 'Ayiroopara', 'Cheruvakkal', 'Kadakampally', 'Kadinamkulam', 'Kalliyoor',
        'Kazhakoottam', 'Keezhthonakkal', 'Kowdiar', 'Kudappanakunnu', 'Manacaud', 'Melthonnakkal', 'Menamkulam',
        'Muttathara', 'Nemom', 'Pallipuram', 'Pangappara', 'Pattom', 'Peroorkada', 'Pettah', 'Sasthamangalam',
        'Thirumala', 'Thiruvallam', 'Thycaud', 'Uliyazhthura', 'Ulloor', 'Vanchiyoor', 'Vattiyoorkavu', 'Veiloor',
        'Venganoor',
    ],
    ('Thiruvananthapuram', 'Nedumangadu'): [
        'Anad', 'Aruvikkara', 'Aryanad', 'Kallara', 'Karakulam', 'Karipooru / Karippooru',
        'Koliyakkod / Koliyakode', 'Kuruppuzha / Kurupuzha', 'Manikkal', 'Mannoorkara', 'Nedumangad', 'Nellanad',
        'Palode', 'Panavoor', 'Pangode', 'Peringamala', 'Perumkulam', 'Pullampara', 'Thekkada / Theakada',
        'Thennoor', 'Tholikkode / Tholicode', 'Uzhamalakkal / Uzhamalackal', 'Vamanapuram',
        'Vattapara / Vattappara', 'Veeranakavu', 'Vellanad', 'Vembayam', 'Vithura',
    ],
    ('Thiruvananthapuram', 'Chirayinkeezhu'): [
        'Anjuthengu', 'Attingal – Avanavancheri', 'Azhoor', 'Edakodu', 'Elamba – Mudakkal', 'Kadakkavoor',
        'Karavaram', 'Keezhattingal', 'Kilimanoor', 'Kizhuvilam – Koonthalloor', 'Koduvazanoor', 'Nagaroor',
        'Pazhayakunnummel', 'Pulimathu', 'Sarkara – Chirayinkeezhu', 'Vakkom', 'Vellalloor',
    ],
    ('Thiruvananthapuram', 'Kattakada'): [
        'Amboori', 'Kallikad (Kallikkad)', 'Keezharoor', 'Kulathummal', 'Malayinkeezhu', 'Mannoorkara',
        'Maranalloor', 'Ottasekharamangalam', 'Perumkulam', 'Vazhichal', 'Veeranakavu', 'Vilappil',
        'Vilavoorkal (Vilavoorkkal)',
    ],
    ('Thiruvananthapuram', 'Neyyattinkara'): [
        'Anavoor', 'Athiyannoor (Athiyannur)', 'Balaramapuram', 'Chenkal', 'Kanjiramkulam', 'Karode', 'Karumkulam',
        'Kollayil', 'Kottukal', 'Kulathoor', 'Kunnathukal', 'Neyyattinkara', 'Pallichal', 'Parassala (Parasala)',
        'Parasuvaikkal (Parasuvakkal)', 'Perumkadavila', 'Perumpazhuthoor', 'Poovar', 'Thirupuram', 'Vellarada',
        'Vizhinjam',
    ],
    ('Thiruvananthapuram', 'Varkala'): [
        'Varkala (M)', 'Edava', 'Pallickal', 'Navaikulam', 'Chemmaruthy', 'Cherunniyoor - Vettoor', 'Kudavoor',
        'Manamboor', 'Ottoor', 'Madavoor', 'Ayiroor', 'Vettoor',
    ],
}

LOCAL_BODY_TYPES = [
    ('panchayat', 'Panchayat'),
    ('municipality', 'Municipality'),
    ('corporation', 'Corporation'),
]

# district -> local body type -> local body names
LOCAL_BODIES = {
    'Thiruvananthapuram': {
        'panchayat': [
            'ANJUTENGU', 'ANDOORKONAM', 'ATHIYANNUR', 'AMBOORI', 'ARUVIKKARA', 'AZHOOR', 'AANADU', 'ARYANCODE',
            'ARYANADU', 'EDAVA', 'ELAKAMON', 'UZHAMALAKKAL', 'OTTASEKHARAMANGALAM', 'OTTOOR', 'KADAKAVOOR',
            'KADINAMKULAM', 'KARIMKULAM', 'KARUVARAM', 'KARUMKULAM', 'KALLARA', 'KALLIYOOR', 'KALLIKADU',
            'KANJIRAMKULAM', 'KATTAKADA', 'KARODU', 'KILIMANOOR', 'KIZHUVILOM', 'KUNNATHUKAL', 'KUTTICHAL',
            'KULATHOOR', 'KOLLAYIL', 'KOTTUKAL', 'CHURAYINKEEZHU', 'CHENKAL', 'CHEMMARUTHY', 'CHERYNNIYOOR',
            'THIRUPURAM', 'THOLICODE', 'NAGAROOR', 'NANNIYODE', 'NAVAIKULAM', 'NELLANADU', 'PANAVOOR', 'PALLIKKAL',
            'PALLICHAL', 'PAZHAYAKUNNUMAL', 'PANGODE', 'PARASALA', 'PULLAMPARA', 'PULIMAATHU', 'POOVACHAL',
            'POOVAR', 'PERINGAMMALA', 'PERUMKADAVILA', 'POTHENCODE', 'BALARAMAPURAM', 'MANGALAPURAM', 'MADAVOOR',
            'MANAMBOOR', 'MALAYINKEEZHU', 'MANICKAL', 'MAARANALLOOR', 'MUDAKKAL', 'VAKKOM', 'VAMANAPURAM',
            'VITHURA', 'VILAPPIL', 'VILAVOORKAL', 'VENGANNOOR', 'VETTOOR', 'VEMBHAYAM', 'VELLANADU', 'VELLARADA',
        ],
        'municipality': ['Attingal', 'Nedumangadu', 'Neyyattinkara', 'Varkala'],
        'corporation': ['Thiruvananthapuram'],
    },
}


def taluks_for(district):
    return TALUKS.get(district, [])


def villages_for(district, taluk):
    return VILLAGES.get((district, taluk), [])


def local_bodies_for(district, body_type):
    return LOCAL_BODIES.get(district, {}).get(body_type, [])


def taluk_groups():
    """[(district, [taluks])] for the dropdown, in district order."""
    return [(d, TALUKS[d]) for d in DISTRICTS if d in TALUKS]


def village_groups():
    """[(district, taluk, [villages])] for the dropdown."""
    return [(d, t, villages_for(d, t)) for d, taluks in taluk_groups() for t in taluks if villages_for(d, t)]


def local_body_groups():
    """[(district, type key, type label, [names])] for the dropdown."""
    labels = dict(LOCAL_BODY_TYPES)
    return [(d, key, labels[key], names)
            for d in DISTRICTS for key, names in LOCAL_BODIES.get(d, {}).items() if names]
