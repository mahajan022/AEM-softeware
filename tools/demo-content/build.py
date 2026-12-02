#!/usr/bin/env python3
"""
Builds the FieldMaster demo pages (landing page + 3 tractor pages, nav, footer).

Writes two copies of every page:
  content/<path>.plain.html   -> used by the local dev server (aem up --html-folder content)
  content/da-upload/<path>.html -> full documents to drag into da.live

Images are "IMAGE: <name>" placeholders. See IMAGE-PROMPTS.md for what to generate.
Run:  python3 tools/demo-content/build.py
"""
import html
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'content')
DA_OUT = os.path.join(OUT, 'da-upload')

PROMPTS = []  # (image name, prompt) – collected while building pages

# Real images live in content/media/<name>.jpg. In pages they are written with a @@MEDIA@@ prefix:
# local preview -> /media/..., da.live upload -> https://content.da.live/<org>/<site>/media/...
MEDIA_DIR = os.path.join(OUT, 'media')
DA_MEDIA = 'https://content.da.live/mahajan022/aem-softeware/media'
MEDIA = {f.rsplit('.', 1)[0]: f for f in os.listdir(MEDIA_DIR)} if os.path.isdir(MEDIA_DIR) else {}
ALT = {
    'fm-450': 'FM 450 compact tractor', 'fm-455': 'FM 455 compact tractor', 'fm-460': 'FM 460 compact tractor',
    'fm-650': 'FM 650 utility tractor', 'fm-655': 'FM 655 utility tractor', 'fm-660': 'FM 660 utility tractor',
    'fm-850': 'FM 850 high-horsepower tractor', 'fm-855': 'FM 855 high-horsepower tractor',
    'fm-860': 'FM 860 high-horsepower tractor',
    'home-hero': 'Three FieldMaster tractors working a wheat field at sunset',
    'home-why-fuel': 'Farmer refuelling a FieldMaster tractor in the farmyard',
    'home-why-cab': 'Modern tractor cab with joystick and touchscreen',
}


def alt_for(key):
    if key in ALT:
        return ALT[key]
    hit = re.match(r'^(benefit|tech)-(\d+)$', key)
    if hit:
        items = BENEFITS if hit.group(1) == 'benefit' else [(t, d) for _, t, d in TECH]
        return items[int(hit.group(2)) - 1][0]
    return key


def media_for(name):
    """Which real image (if any) fills an image spot. One photo per tractor covers card, hero and models."""
    shared = [  # spots that reuse one shared photo across pages
        (r'^fm-\d{3}-benefit-(\d+)$', lambda g: f'benefit-{g}'),
        (r'^fm-\d{3}-tech-(\d+)$', lambda g: f'tech-{g}'),
        (r'^home-tech-(\d+)$', lambda g: f'tech-{int(g) + 4}'),  # home shows tech 5–10
    ]
    for pattern, to_key in shared:
        hit = re.match(pattern, name)
        if hit:
            key = to_key(hit.group(1))
            return key if key in MEDIA else None
    m = re.match(r'^(fm-(\d)\d\d)-(card|hero|studio)$', name)
    if not m:
        return name if name in MEDIA else None
    model, family = m.group(1), f'fm-{m.group(2)}50'
    if m.group(3) == 'studio' and model in MEDIA:
        return model  # each model has its own photo when one exists
    return family if family in MEDIA else None


# ---------- tiny HTML helpers ----------

def esc(text):
    return html.escape(text, quote=False)


def img(name, prompt):
    """Image placeholder; the prompt is recorded for IMAGE-PROMPTS.md."""
    if name not in [p[0] for p in PROMPTS]:
        PROMPTS.append((name, prompt))
    key = media_for(name)
    if key:
        return f'<p><img src="@@MEDIA@@/{MEDIA[key]}" alt="{esc(alt_for(key))}"></p>'
    return f'<p>IMAGE: {name}</p>'


def p(text):
    return f'<p>{text}</p>'


def eyebrow(text):
    return f'<p><em>{esc(text)}</em></p>'


def primary(label, href):
    return f'<p><strong><a href="{href}">{esc(label)}</a></strong></p>'


def secondary(label, href):
    return f'<p><em><a href="{href}">{esc(label)}</a></em></p>'


def link(label, href):
    return f'<p><a href="{href}">{esc(label)}</a></p>'


def icon(name):
    return f'<p><span class="icon icon-{name}"></span></p>'


def ul(items):
    return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'


def block(name, rows):
    body = ''.join('<div>' + ''.join(f'<div>{cell}</div>' for cell in row) + '</div>' for row in rows)
    return f'<div class="{name}">{body}</div>'


def section(*parts, **meta):
    content = ''.join(parts)
    if meta:
        rows = [[k.replace('_', ' ').title(), v] for k, v in meta.items()]
        content += block('section-metadata', rows)
    return f'<div>{content}</div>'


def write_page(path, sections, title, description):
    plain = '\n'.join(sections)
    os.makedirs(os.path.dirname(os.path.join(OUT, path)), exist_ok=True)
    with open(os.path.join(OUT, f'{path}.plain.html'), 'w') as f:
        local = re.sub(r'<p><img ([^>]*)></p>', r'<p><picture><img \1></picture></p>', plain)
        f.write(local.replace('@@MEDIA@@', '/media') + '\n')
    # da.live document: same sections + a Metadata block for title/description
    meta = block('metadata', [['Title', esc(title)], ['Description', esc(description)]])
    da_sections = sections[:-1] + [sections[-1][:-len('</div>')] + meta + '</div>'] if sections else []
    doc = ('<body><header></header><main>' + ''.join(da_sections)
           + '</main><footer></footer></body>')
    os.makedirs(os.path.dirname(os.path.join(DA_OUT, path)), exist_ok=True)
    with open(os.path.join(DA_OUT, f'{path}.html'), 'w') as f:
        f.write(doc.replace('@@MEDIA@@', DA_MEDIA) + '\n')


# ---------- the three tractors ----------

TRACTORS = [
    {
        'slug': 'fm-450', 'name': 'FM 450', 'series': 'Compact series',
        'hp': '75–110 hp', 'chips': ['75–110 hp', '4WD', 'Loader-ready'],
        'tagline': 'Nimble power for small farms, orchards and livestock yards',
        'short': 'A compact all-rounder that turns tight in the yard and works hard in the field.',
        'lead': 'The FM 450 Series is built for farmers who need one dependable tractor for everything – '
                'loader work in the morning, mowing after lunch and transport in the evening.',
        'body': 'A short wheelbase and tight turning circle make it easy to handle around buildings, '
                'while the efficient 3.4-litre engine keeps running costs low. The quiet, well-laid-out cab '
                'means long days feel shorter.',
        'scene': 'a compact amber-and-charcoal tractor with a front loader moving hay bales in a farmyard at sunrise',
        'models': [
            ('FM 450', '75 hp', 'The entry point to the range: simple, tough and easy to run on smaller holdings.',
             ['12×12 power-shuttle transmission', '2,500 kg rear lift', 'Open station or cab']),
            ('FM 455', '90 hp', 'More power for loader work and bigger implements, with extra hydraulic flow.',
             ['16×16 transmission with creeper', '3,000 kg rear lift', 'Factory-fit loader brackets']),
            ('FM 460', '110 hp', 'The top of the compact range, with comfort features from our bigger tractors.',
             ['24×24 power-shift transmission', '3,600 kg rear lift', 'Air-suspended seat and A/C cab']),
        ],
        'specs': [
            ('Rated power', '75 hp', '90 hp', '110 hp'),
            ('Max torque', '310 Nm', '360 Nm', '430 Nm'),
            ('Transmission', '12×12 shuttle', '16×16 creeper', '24×24 power-shift'),
            ('Hydraulic flow', '45 L/min', '58 L/min', '70 L/min'),
            ('Rear lift capacity', '2,500 kg', '3,000 kg', '3,600 kg'),
            ('Fuel tank', '75 L', '90 L', '110 L'),
            ('Cab with air conditioning', 'no', 'yes', 'yes'),
            ('Loader-ready brackets', 'no', 'yes', 'yes'),
            ('Auto-guidance ready', 'no', 'no', 'yes'),
        ],
    },
    {
        'slug': 'fm-650', 'name': 'FM 650', 'series': 'Utility series',
        'hp': '130–180 hp', 'chips': ['130–180 hp', 'CVT option', 'ISOBUS'],
        'tagline': 'The versatile workhorse for mixed and mid-size farms',
        'short': 'Strong enough for heavy cultivation, comfortable enough for long days on the road.',
        'lead': 'The FM 650 Series sits at the heart of the range – a true all-season tractor for mixed farms '
                'that need power, comfort and precision in one machine.',
        'body': 'A 4.9-litre engine with power boost, a choice of power-shift or stepless transmission and '
                'a spacious four-post cab make the FM 650 just as happy pulling a drill as hauling grain.',
        'scene': 'a mid-size amber-and-charcoal tractor pulling a seed drill across a large green field, golden hour',
        'models': [
            ('FM 650', '130 hp', 'Balanced power and weight for cultivation, drilling and livestock work.',
             ['24×24 power-shift transmission', '6,500 kg rear lift', 'Front axle suspension']),
            ('FM 655', '155 hp', 'Extra power for wider implements and heavier transport loads.',
             ['Stepless CVT option', '7,500 kg rear lift', 'ISOBUS implement control']),
            ('FM 660', '180 hp', 'The flagship of the utility range, ready for precision farming out of the box.',
             ['Stepless CVT as standard', '8,200 kg rear lift', 'Auto-guidance and section control']),
        ],
        'specs': [
            ('Rated power', '130 hp', '155 hp', '180 hp'),
            ('Max torque', '560 Nm', '660 Nm', '760 Nm'),
            ('Transmission', '24×24 power-shift', 'Power-shift or CVT', 'CVT'),
            ('Hydraulic flow', '110 L/min', '130 L/min', '150 L/min'),
            ('Rear lift capacity', '6,500 kg', '7,500 kg', '8,200 kg'),
            ('Fuel tank', '230 L', '260 L', '290 L'),
            ('Front axle suspension', 'yes', 'yes', 'yes'),
            ('ISOBUS implement control', 'no', 'yes', 'yes'),
            ('Auto-guidance ready', 'no', 'no', 'yes'),
        ],
    },
    {
        'slug': 'fm-850', 'name': 'FM 850', 'series': 'High-horsepower series',
        'hp': '220–300 hp', 'chips': ['220–300 hp', 'CVT', 'Auto-guidance'],
        'tagline': 'High horsepower and precision farming for large arable operations',
        'short': 'Our most powerful tractor, built to cover more hectares with less fuel.',
        'lead': 'The FM 850 Series is aimed at large farms and contractors who need serious horsepower, '
                'precision guidance and a cab you can live in through the busiest season.',
        'body': 'A 7.4-litre six-cylinder engine with power management, a stepless CVT and a premium cab '
                'with 360° visibility bring together power, efficiency and comfort in one flagship tractor.',
        'scene': 'a large high-horsepower amber-and-charcoal tractor with a wide cultivator working a vast field, aerial drone view',
        'models': [
            ('FM 850', '220 hp', 'Big power in a manageable size for large arable farms.',
             ['Stepless CVT', '10,000 kg rear lift', 'Premium cab with 360° visibility']),
            ('FM 855', '260 hp', 'More power and hydraulic flow for the widest drills and cultivators.',
             ['Engine power boost +25 hp', '11,000 kg rear lift', 'Full precision-farming package']),
            ('FM 860', '300 hp', 'The most powerful FieldMaster ever – built for contractors and big acreage.',
             ['Engine power boost +30 hp', '12,000 kg rear lift', 'Cab and front axle suspension']),
        ],
        'specs': [
            ('Rated power', '220 hp', '260 hp', '300 hp'),
            ('Max torque', '1,000 Nm', '1,150 Nm', '1,300 Nm'),
            ('Transmission', 'CVT', 'CVT', 'CVT'),
            ('Hydraulic flow', '160 L/min', '190 L/min', '220 L/min'),
            ('Rear lift capacity', '10,000 kg', '11,000 kg', '12,000 kg'),
            ('Fuel tank', '430 L', '480 L', '530 L'),
            ('Engine power boost', 'no', 'yes', 'yes'),
            ('Cab suspension', 'no', 'yes', 'yes'),
            ('Auto-guidance and section control', 'yes', 'yes', 'yes'),
        ],
    },
]

BENEFITS = [
    ('Efficient driveline boosts productivity',
     'Engine and transmission are matched to put power to the ground with minimal loss, so you get more done per litre.'),
    ('Low fuel use, lower running costs',
     'Eco mode drops engine speed on the road and in light work, cutting fuel use by up to 15%.'),
    ('Comfortable cab for long days',
     'A quiet cab, suspended seat and clear controls keep you fresh from first light to the last pass.'),
    ('Hydraulics that keep up',
     'Load-sensing hydraulics deliver flow only when it is needed, for fast and smooth implement control.'),
    ('Built to last',
     'Heavy-duty axles, a cast-iron frame and long service intervals mean more time working and less time in the shop.'),
    ('Ready for precision farming',
     'Factory-fit guidance and telematics let you farm straighter lines and track every hectare from your phone.'),
]

TECH = [
    ('Power', 'Six-cylinder engine', 'A proven, fuel-efficient engine designed for high torque at low revs, keeping fuel bills down.'),
    ('Power', 'Engine power boost', 'Up to 30 hp extra power and more torque kick in automatically for transport and PTO work.'),
    ('Transmission', 'Stepless CVT', 'Choose any speed from 0 to 50 km/h without steps – the tractor keeps the engine in its sweet spot.'),
    ('Transmission', 'Power shuttle', 'Change direction without the clutch for fast, smooth loader work and headland turns.'),
    ('Hydraulics', 'Load-sensing hydraulics', 'Closed-centre hydraulics deliver exactly the flow your implement needs, when it needs it.'),
    ('Hydraulics', 'Electronic linkage control', 'Precise depth and draft control from the armrest, with automatic headland lift.'),
    ('Comfort', 'Four-post cab', 'Wide doors, a flat floor and 72 dB(A) noise level make the cab a calm place to work.'),
    ('Comfort', 'Multi-function joystick', 'Speed, direction, linkage and hydraulics in one hand – the other stays on the wheel.'),
    ('Precision', 'Auto-guidance', 'Satellite steering holds the line to 2.5 cm, reducing overlaps and operator fatigue.'),
    ('Precision', 'Farm connect telematics', 'See fuel use, location and service alerts for every tractor in your fleet on your phone.'),
]

PLAN_FEATURES = [
    'Scheduled servicing by trained technicians',
    'Genuine parts and fluids',
    'Extended warranty cover',
    'Priority breakdown response',
    'Courtesy tractor while yours is in the shop',
    'Remote diagnostics and service alerts',
]

FAQS = [
    ('How do I get a price for this tractor?',
     'Use the "Get a quote" button and your nearest dealer will send you a tailored price, including finance options.'),
    ('Can I try the tractor on my own farm?',
     'Yes. Book a demo and a dealer will bring a tractor to your farm so you can test it with your own implements.'),
    ('What warranty is included?',
     'Every new FieldMaster tractor comes with a 2-year warranty as standard, extendable up to 5 years with a service plan.'),
    ('Is finance available?',
     'Our finance partner offers flexible plans, including seasonal payments that match your farm income.'),
    ('Where can I get parts and service?',
     'Over 1,200 dealers carry genuine parts and offer trained technicians, with mobile service vans in most regions.'),
]


def next_steps(name):
    article = 'an' if name.startswith('FM') else 'a'
    return section(
        eyebrow('Next steps'),
        f'<h2>Next steps to owning {article} {esc(name)}</h2>',
        block('cards steps', [
            [icon('document') + '<h3>Download brochure</h3>' + p('All features, options and specifications in one place.')
             + link('Download', '#')],
            [icon('tag') + '<h3>Get a quote</h3>' + p('Tell us what you need and your local dealer will price it up.')
             + link('Request a quote', '#')],
            [icon('tractor') + '<h3>Request a demo</h3>' + p('See the tractor at work on your own ground, with your own implements.')
             + link('Book a demo', '#')],
        ]),
        style='dark', id='next-steps')


def contact_section():
    return section(
        eyebrow('Contact'),
        '<h2>Get in touch</h2>',
        block('cards contact', [
            [icon('pin') + '<h3><a href="#">Find a dealer</a></h3>'
             + p('Locate your nearest dealer to see tractors, book a visit or ask a question.')],
            [icon('phone') + '<h3><a href="#">Talk to sales</a></h3>'
             + p('Call our team Monday to Saturday, 8am to 6pm, for advice on the right model.')],
            [icon('dollar') + '<h3><a href="#">Finance options</a></h3>'
             + p('Spread the cost with flexible plans, including seasonal payments.')],
        ]),
        id='contact')


def tractor_page(t):
    n, slug = t['name'], t['slug']
    sections = []

    # 1. product hero: light split banner – name, tagline, key specs, product picture
    spec = {row[0]: row for row in t['specs']}
    def span(label):
        row = spec[label]
        return row[1] if row[1] == row[-1] else f'{row[1].split()[0]}–{row[-1]}'
    key_specs = [
        f"<strong>{esc(t['hp'])}</strong> Power",
        f"<strong>{esc(span('Max torque'))}</strong> Max torque",
        f"<strong>{esc(span('Rear lift capacity'))}</strong> Rear lift",
        f"<strong>{esc(spec['Transmission'][-1])}</strong> Transmission",
    ]
    sections.append(section(block('hero product', [[
        p(f'<a href="/">Home</a> / <a href="/#range">Tractors</a> / {esc(n)}')
        + eyebrow(t['series'])
        + f'<h1>{esc(n)}</h1>'
        + p(esc(t['tagline']) + '.')
        + ul(key_specs)
        + primary('Get a quote', '#next-steps') + secondary('Download brochure', '#')
        + img(f'{slug}-hero', f"Studio product photo of the {n} {t['series'].lower()} tractor, amber body with "
              'charcoal details, three-quarter front view facing left, isolated on a plain very light warm-grey '
              'background, soft floor shadow, no text, 4:3')
    ]])))

    # 2. sticky in-page menu (links are built from the "Nav" labels below)
    sections.append(section(block('section-nav', [[esc(n)], [primary('Request a demo', '#next-steps')]])))

    # 3. overview
    sections.append(section(block('columns overview', [[
        eyebrow('Overview') + f'<h2>{esc(n)}</h2>' + p(esc(t['lead'])) + p(esc(t['body'])),
        '<h3>Ready to take the next step?</h3>' + ul([
            '<span class="icon icon-document"></span><a href="#">Download brochure</a> Features and options in one PDF',
            '<span class="icon icon-tag"></span><a href="#next-steps">Get a quote</a> Pricing from your local dealer',
            '<span class="icon icon-pin"></span><a href="#contact">Find a dealer</a> Sales, service and parts near you',
        ]),
    ]]), nav='Overview'))

    # 4. key benefits
    rows = []
    for i, (title, text) in enumerate(BENEFITS, 1):
        rows.append([img(f'{slug}-benefit-{i}', f'Close-up photo for "{title}" on a modern amber-and-charcoal '
                         f'{t["series"].lower()} tractor, realistic, natural light, 16:10'),
                     f'<h3>{esc(title)}</h3>' + p(esc(text))])
    sections.append(section(eyebrow(f'Why {n}'), '<h2>Key benefits</h2>', block('card-carousel', rows),
                            style='sand', nav='Key Benefits'))

    # 5. models
    rows = []
    for name, hp, text, bullets in t['models']:
        mslug = name.lower().replace(' ', '-')
        rows.append([
            img(f'{mslug}-studio', f'Studio product photo of the {name} ({hp}) tractor, amber body with charcoal '
                'details, three-quarter front view, plain light-grey background, soft shadow, 4:3'),
            eyebrow(hp) + f'<h3>{esc(name)}</h3>' + p(esc(text)) + ul([esc(b) for b in bullets])
            + primary(f'Get a quote for {name}', '#next-steps') + link('Watch video', '#'),
        ])
    sections.append(section(eyebrow('Models'), f'<h2>Choose your {esc(n)}</h2>', block('feature', rows),
                            nav='Models'))

    # 6. technology
    rows = []
    for i, (cat, title, text) in enumerate(TECH, 1):
        rows.append([img(f'{slug}-tech-{i}', f'Detail photo of "{title}" on a modern tractor, dramatic lighting, 4:3'),
                     p(esc(cat)) + f'<h3>{esc(title)}</h3>' + p(esc(text)) + link('Read more', '#')])
    sections.append(section(eyebrow('Inside the machine'), '<h2>Technology and innovation</h2>',
                            block('tabbed-cards', rows), style='dark', nav='Technology'))

    # 7. available models (comparison)
    head = [['Feature'] + [m[0] for m in t['models'][:-1]] + [p(t['models'][-1][0]) + p('Most powerful')]]
    sections.append(section(eyebrow('Compare'), '<h2>Available models</h2>',
                            block('compare', head + [list(r) for r in t['specs']]), nav='Available Models'))

    # 8. service plans
    def plan_list(count):
        return ul([esc(f) if i < count else f'<del>{esc(f)}</del>' for i, f in enumerate(PLAN_FEATURES)])
    sections.append(section(
        eyebrow('Service'), '<h2>Service plans that keep you working</h2>',
        p('Choose the level of cover that suits your farm. Every plan uses trained technicians and genuine parts.'),
        block('plans', [
            ['<h3>Essential</h3>', plan_list(2), secondary('Ask your dealer', '#contact')],
            ['<h3>Plus</h3>', plan_list(4), secondary('Ask your dealer', '#contact')],
            ['<h3>Total Care</h3>' + p('Recommended'), plan_list(6), primary('Ask your dealer', '#contact')],
        ]), nav='Service'))

    # 9. FAQ
    sections.append(section(eyebrow('Questions'), '<h2>Frequently asked questions</h2>',
                            block('accordion open', [[esc(q), p(esc(a))] for q, a in FAQS]),
                            style='sand', nav='FAQ'))

    # 10–11. next steps + contact
    sections.append(next_steps(n))
    sections.append(contact_section())

    write_page(f'tractors/{slug}', sections, f'{n} {t["series"]} | FieldMaster Tractors', t['short'])


def landing_page():
    sections = []
    sections.append(section(block('hero', [[
        img('home-hero', 'Wide cinematic photo of three amber-and-charcoal tractors of different sizes '
            'working side by side in golden wheat fields at sunset, tractors on the right, space for text on the left, 16:9')
        + eyebrow('FieldMaster Tractors')
        + '<h1>Built for the long day.</h1>'
        + p('Tractors from 75 to 300 hp, engineered for lower running costs, all-day comfort '
            'and precision farming – backed by over 1,200 local dealers.')
        + primary('Explore the range', '#range') + secondary('Find a dealer', '#contact')
    ]])))

    sections.append(section(block('columns stats', [[
        p('<strong>3</strong>') + p('tractor series'),
        p('<strong>75–300 hp</strong>') + p('power range'),
        p('<strong>1,200+</strong>') + p('local dealers'),
        p('<strong>5 years</strong>') + p('warranty available'),
    ]]), style='compact'))

    cards = []
    for t in TRACTORS:
        cards.append([
            img(f'{t["slug"]}-card', f'Studio product photo of the {t["name"]} {t["series"].lower()} tractor, amber body '
                'with charcoal details, side view, plain light-grey background, soft shadow, 16:10'),
            eyebrow(t['series']) + f'<h3>{esc(t["name"])}</h3>' + p(esc(t['short'])) + ul([esc(c) for c in t['chips']])
            + link(f'Explore {t["name"]}', f'/tractors/{t["slug"]}'),
        ])
    sections.append(section(
        eyebrow('Our range'), '<h2>Find the right tractor for your farm</h2>',
        p('Three series, one promise: dependable power that pays its way.'),
        secondary('Compare FM 850 models', '/tractors/fm-850#available-models'),
        block('cards product', cards), id='range', style='no-top'))

    sections.append(section(
        eyebrow('Why FieldMaster'), '<h2>Why farmers choose FieldMaster</h2>',
        block('feature', [
            [img('home-why-fuel', 'Photo of a farmer refuelling a modern amber tractor, looking satisfied, farmyard background, 4:3'),
             eyebrow('Lower running costs') + '<h3>Every litre goes further</h3>'
             + p('Our engines are tuned for high torque at low revs, and Eco mode cuts fuel use on the road. '
                 'Long service intervals mean fewer stops and lower bills.')
             + ul(['Up to 15% less fuel in Eco mode', '600-hour service intervals', '2-year warranty as standard'])],
            [img('home-why-cab', 'Interior photo of a modern tractor cab with joystick armrest and touchscreen, '
                 'field visible through large windows, morning light, 4:3'),
             eyebrow('All-day comfort') + '<h3>A cab you will want to work in</h3>'
             + p('Quiet, bright and easy to use. Every control falls to hand, and suspension keeps you comfortable '
                 'on rough ground.')
             + ul(['72 dB(A) quiet cab', 'Air-suspended seat', 'Joystick control of all main functions'])
             + link('See the technology', '#technology')],
        ]), style='sand'))

    rows = []
    for i, (cat, title, text) in enumerate(TECH[4:10], 1):
        rows.append([img(f'home-tech-{i}', f'Detail photo of "{title}" on a modern tractor, dramatic lighting, 4:3'),
                     p(esc(cat)) + f'<h3>{esc(title)}</h3>' + p(esc(text)) + link('Read more', '/tractors/fm-850#technology')])
    sections.append(section(eyebrow('Technology'), '<h2>Smart farming, built in</h2>',
                            block('tabbed-cards', rows), style='dark', id='technology'))

    sections.append(section(block('quote', [
        [p('We switched our whole fleet to FieldMaster three years ago. Fuel bills are down, '
           'the drivers love the cabs and our dealer is always there when we need him.')],
        [p('<strong>Rajesh Patel</strong>') + p('<em>Arable farmer, 640 hectares</em>')],
    ])))

    sections.append(next_steps('FieldMaster'))
    sections.append(contact_section())
    write_page('index', sections, 'FieldMaster Tractors | Built for the long day',
               'FieldMaster tractors from 75 to 300 hp: compact, utility and high-horsepower series.')


def nav_page():
    sections = [
        section(p('<a href="/"><span class="icon icon-logo"></span>FieldMaster</a>')),
        section(ul([
            'Tractors' + ul([f'<a href="/tractors/{t["slug"]}">{esc(t["name"])} – {esc(t["series"])}</a>' for t in TRACTORS]),
            '<a href="/#technology">Technology</a>',
            '<a href="/tractors/fm-850#service">Service</a>',
            '<a href="/#range">Compare</a>',
        ])),
        # Contact is the one highlighted (yellow) button on the right
        section(primary('Contact', '/#contact')),
    ]
    write_page('nav', sections, 'Navigation', 'Site navigation')


def footer_page():
    col = lambda title, items: p(f'<strong>{esc(title)}</strong>') + ul([f'<a href="#">{esc(i)}</a>' for i in items])
    sections = [
        section(block('newsletter', [[
            '<h2>Stay connected</h2>' + p('Get the latest news, product updates and farming tips.'),
            p('Enter your email address') + p('Subscribe'),
        ]])),
        section(block('columns', [[
            '<h3><span class="icon icon-logo"></span>FieldMaster</h3>'
            + p('Tractors built for the long day. Designed for farmers, backed by local dealers.')
            + p('<a href="#" aria-label="Facebook"><span class="icon icon-facebook"></span></a>'
                '<a href="#" aria-label="X"><span class="icon icon-x-social"></span></a>'
                '<a href="#" aria-label="YouTube"><span class="icon icon-youtube"></span></a>'
                '<a href="#" aria-label="LinkedIn"><span class="icon icon-linkedin"></span></a>'),
            p('<strong>Tractors</strong>') + ul([f'<a href="/tractors/{t["slug"]}">{esc(t["name"])} {esc(t["series"])}</a>'
                                                 for t in TRACTORS]),
            col('Support', ['Find a dealer', 'Service plans', 'Parts and accessories', 'Operator manuals']),
            col('Company', ['About us', 'Careers', 'News', 'Contact us']),
        ]])),
        section(p('© 2026 FieldMaster Tractors (demo brand). All rights reserved.')
                + ul(['<a href="#">Privacy policy</a>', '<a href="#">Terms of use</a>', '<a href="#">Cookie settings</a>'])),
    ]
    write_page('footer', sections, 'Footer', 'Site footer')


def prompts_file():
    lines = ['# Image prompts for the FieldMaster demo', '',
             'Generate each image, then in da.live replace the matching `IMAGE: name` text with the picture.',
             'Tip: keep the brand look consistent – amber body, charcoal details, no real brand logos.', '']
    for name, prompt in PROMPTS:
        lines.append(f'- **{name}** – {prompt}')
    with open(os.path.join(ROOT, 'IMAGE-PROMPTS.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    landing_page()
    for tractor in TRACTORS:
        tractor_page(tractor)
    nav_page()
    footer_page()
    prompts_file()
    print(f'Built {len(TRACTORS) + 3} pages, {len(PROMPTS)} image prompts.')
