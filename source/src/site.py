from html import escape as h
from pathlib import Path
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
OUT = ROOT / 'dist' / 'website'
data = json.loads((ROOT / 'src/content.json').read_text())
if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(PUBLIC, OUT)
(OUT / 'resources').mkdir(exist_ok=True)

ORG = 'Integrated Holistic Education Solutions'
HOME_TITLE = f'{ORG} | Educational Consultancy & Professional Development'
META = 'IHES supports schools and educators through holistic education, curriculum development, institutional transformation, professional training and educational consultancy.'
DOMAIN = 'https://ihesinstitute.org'
nav = [('Home','index'),('About','about'),('Framework','framework'),('Solutions','solutions'),('Academy','academy'),('Insights','insights'),('Blog','blog'),('Resources','resources'),('Contact','contact')]
paths = {
    'School Owner': ('Institutional improvement and strategic direction.', 'solutions.html#school-transformation', 'Explore school transformation', 'School owners and proprietors'),
    'Educator': ('Professional learning for purposeful classroom practice.', 'academy.html', 'Explore IHES Academy', 'Teachers and educators'),
    'School Leader': ('Leadership development and school-wide improvement.', 'solutions.html#leadership-and-management', 'Explore leadership support', 'School leaders'),
    'Researcher': ('Research collaboration and curriculum innovation.', 'insights.html', 'Explore research and insights', 'Researchers and curriculum designers'),
    'Education Stakeholder': ('Evidence-informed policy and institutional collaboration.', 'partnerships.html', 'Explore partnerships', 'Policymakers and stakeholders'),
    'Parent or Community Leader': ('Holistic development and community engagement.', 'partnerships.html#collaborate', 'Collaborate with IHES', 'Parents and community leaders'),
}
dims = [
    ('Knowledge','Build deep understanding and connect ideas across subjects.','Use inquiry, concept mapping and interdisciplinary projects.','Assess explanations, transfer tasks and the connections learners make.','Knowledgeable individuals'),
    ('Faith and Spirituality','Develop moral consciousness, spiritual grounding and a sense of purpose.','Use appropriate guided reflection, dialogue and ethical case discussions.','Review reasoning and reflection through portfolios and self-assessment.','Spiritually grounded individuals'),
    ('Character','Develop integrity, discipline, empathy and responsibility.','Use cooperative roles, ethical dilemmas and reflective practice.','Document observable behaviour and invite peer and self-reflection.','Ethical individuals'),
    ('Intellect','Develop critical thinking, creativity, reasoning and intellectual independence.','Use debates, investigations and open-ended design tasks.','Assess evidence, argument quality and originality using rubrics.','Reflective thinkers'),
    ('Skills','Build practical, technological, communication and problem-solving abilities.','Use demonstrations, prototypes and authentic performance tasks.','Assess process and output through demonstrations and performance rubrics.','Competent individuals'),
    ('Service','Connect learning with social responsibility and community contribution.','Work with the community on a service-learning project and reflect on its impact.','Gather feedback and review contribution logs and learning reflections.','Responsible citizens'),
    ('Leadership','Develop initiative, collaboration, decision-making and influence.','Rotate team leadership and practise planning and evaluating a shared project.','Review decisions, peer feedback and evidence of follow-through.','Purposeful leaders'),
]
glyphs = {
 'book':'<path d="M12 6c-3-2-6-2-9-1v14c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1Zm0 0v14"/>',
 'school':'<path d="M3 21h18M6 21V9m12 12V9M3 10l9-7 9 7m-9 11v-5m0-6v2"/>',
 'compass':'<circle cx="12" cy="12" r="9"/><path d="m16 8-2 6-6 2 2-6z"/>',
 'users':'<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2m2-15a3 3 0 0 1 0 6m4 9v-2a5 5 0 0 0-3-4"/>',
 'check':'<path d="M5 4h14v16H5zM8 12l3 3 5-6"/>',
 'spark':'<path d="M12 3c1 5 3 7 8 9-5 2-7 4-8 9-1-5-3-7-8-9 5-2 7-4 8-9Z"/>',
 'sun':'<circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2m0-14-2 2M7 17l-2 2"/>',
 'layers':'<path d="m12 3 9 5-9 5-9-5zm9 9-9 5-9-5m18 4-9 5-9-5"/>',
 'download':'<path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/>',
 'globe':'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 0 0 18 15 15 0 0 0 0-18z"/>',
}

def icon(name):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">{glyphs[name]}</svg>'

def slug(s):
    return '-'.join(s.lower().replace('&','and').split())

def button(title, href, style='primary'):
    return f'<a class="button {style}" href="{h(href)}">{h(title)}</a>'

def brand():
    return f'<a class="brand" href="index.html" aria-label="{ORG} home"><span class="brand-icon">{icon("book")}</span><span><strong>IHES</strong><small>Integrated Holistic<br>Education Solutions</small></span></a>'

def navlinks(page):
    return ''.join(f'<a href="{ref}.html"'+(' aria-current="page"' if ref == page else '')+f'>{label}</a>' for label, ref in nav)

def header(page):
    return f'''<header class="header"><div class="wrap navbar">
      {brand()}<button class="menu-button" type="button" aria-controls="navigation" aria-expanded="false"><span class="menu-lines" aria-hidden="true"></span>Menu</button>
      <nav id="navigation" aria-label="Main navigation">{navlinks(page)}</nav>
      {button('Book a consultation','contact.html?intent=Consultation','nav-cta')}
    </div></header>'''

def footer():
    return f'''<footer class="footer"><div class="wrap footer-grid">
      <div>{brand()}<p>Education consultancy and professional development for schools and educators.</p></div>
      <div><h2>Quick links</h2><a href="about.html">About IHES</a><a href="framework.html">Our framework</a><a href="insights.html">Research & Insights</a><a href="blog.html">Blog</a><a href="resources.html">Resources</a></div>
      <div><h2>Programmes & services</h2><a href="academy.html">IHES Academy</a><a href="solutions.html#school-transformation">School improvement</a><a href="solutions.html#curriculum-development">Curriculum development</a><a href="solutions.html#teacher-development">Teacher development</a></div>
      <div><h2>Connect</h2><a href="contact.html">Contact IHES</a><a href="partnerships.html">Partnerships</a><a href="news-events.html">News & Events</a><a data-whatsapp hidden>WhatsApp</a><p>Nigeria · Africa · Global</p></div>
      <div><h2>The Holistic Educator</h2><p>Sign up for news and education resources from IHES.</p>{button('Subscribe','contact.html?intent=Newsletter','light-outline')}</div>
    </div><div class="wrap footer-base"><span>© {ORG}</span><div><a href="privacy.html">Privacy</a><a href="terms.html">Terms of use</a><a href="cookies.html">Cookie policy</a><a href="admin.html">Admin</a></div></div></footer>'''

def page(key, title, desc, body, schema=None, indexable=True, dynamic=False, social_image="assets/educator.webp", blog=False, nav_page=None, article_date=None):
    filename = key + '.html'
    canonical = DOMAIN + ('/' if key == 'index' else '/' + filename)
    structured = json.dumps(schema, ensure_ascii=False).replace('<','\\u003c') if schema else ''
    ld = f'<script type="application/ld+json">{structured}</script>' if schema else ''
    markup = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)}</title><meta name="description" content="{h(desc)}"><link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#0a1b36"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:type" content="{'article' if article_date else 'website'}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{DOMAIN}/{h(social_image)}">
{f'<meta property="article:published_time" content="{article_date}">' if article_date else ''}
{'<meta name="robots" content="noindex, nofollow">' if not indexable else ''}<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/site.css"><link rel="stylesheet" href="assets/template.css?v=blog-20261229"><script src="assets/site.js?v=tawk-live-chat" defer></script>{'<link rel="stylesheet" href="assets/blog.css?v=20270102"><script src="assets/blog.js?v=20270102" defer></script>' if blog else ''}{ld}</head>
<body data-page="{key}"{' data-cms="true"' if dynamic else ''}><a class="skip" href="#main">Skip to content</a>{header(nav_page or key)}<main id="main">{body}</main>{footer()}</body></html>'''
    (OUT / filename).write_text(markup)

def inner(title, lead, label=None, action=''):
    return f'''<section class="inner-hero"><div class="wrap">
      <a class="breadcrumb" href="index.html">Home</a><span class="crumb-separator">/</span><span class="breadcrumb-current">{h(label or title)}</span>
      <h1>{h(title)}</h1><p>{h(lead)}</p>{action}
    </div></section>'''

def tag(text):
    return f'<p class="eyebrow"><span></span>{h(text)}</p>'

def cta(title, copy, action, url):
    return f'<section class="section cta"><div class="wrap cta-inner"><div><h2>{h(title)}</h2><p>{h(copy)}</p></div>{button(action,url,"gold")}</div></section>'

def pathway_cards():
    return ''.join(f'''<article class="path-card"><h3>{h(role)}</h3><p>{h(copy)}</p><ul><li><a href="{href}">{link}</a></li><li><a href="resources.html">Browse resources</a></li><li><a href="contact.html?intent=General%20enquiry">Talk to IHES</a></li></ul></article>''' for role, (copy, href, link, _) in paths.items())

def home_programmes():
    return ''.join(f'''<article class="feature-card programme-card">
      <span class="card-icon">{icon(record["icon"])}</span><h3>{h(record["title"])}</h3>
      <p>{h(record["summary"])}</p>
      <a class="text-link" href="academy.html#{slug(record["title"])}">View programme<span class="sr-only">: {h(record["title"])}</span></a>
    </article>''' for record in data['programmes'])

def audience_prompts():
    titles = [('School Owner','school'), ('Educator','users'), ('School Leader','compass')]
    return ''.join(f'''<article class="path-card home-path">
      <span class="card-icon">{icon(symbol)}</span><div><h3>{h(title)}s</h3><p>{h(paths[title][0])}</p>
      <a class="text-link" href="about.html#path-{slug(title)}">Find support<span class="sr-only"> for {h(title.lower())}s</span></a></div>
    </article>''' for title, symbol in titles)

highlights = [
    ('globe','Nigeria & beyond','Schools and education partners','about.html'),
    ('layers','7 dimensions','IHES Framework','framework.html'),
    ('book','Professional learning','IHES Academy','academy.html'),
    ('school','School improvement','Consultancy services','solutions.html'),
]

home = f'''<section class="hero"><div class="hero-visual"><img src="assets/educator.webp" width="1500" height="1000" alt="Illustrative portrait of an educator at a professional learning workshop" fetchpriority="high"></div>
<div class="wrap hero-grid"><div class="hero-copy">{tag('Education consultancy & professional development')}
  <h1>Transforming education.<br><em>Empowering educators.</em></h1>
  <p>IHES helps schools and educators connect knowledge, character and practical skills through consultancy, curriculum support and professional learning.</p>
  <div class="button-group">{button('Explore programmes','academy.html')}{button('Discover our framework','framework.html','outline')}</div>
</div></div></section>
<section class="home-highlights" aria-label="IHES at a glance"><div class="wrap highlight-grid">
{''.join(f'<a href="{href}"><span class="highlight-icon">{icon(symbol)}</span><span><strong>{label}</strong><small>{caption}</small></span></a>' for symbol,label,caption,href in highlights)}
</div></section>
<section class="section home-programmes"><div class="wrap"><div class="home-section-heading">
  <div>{tag('IHES Academy')}<h2>Featured programmes</h2></div>
  <a class="text-link" href="academy.html">View all programmes</a>
</div><div class="programme-grid">{home_programmes()}</div></div></section>
<section class="section home-approach"><div class="wrap approach-grid">
  <div class="approach-photo"><img src="assets/classroom.webp" width="1500" height="1000" alt="A teacher guides students as they work in a classroom" loading="lazy"></div>
  <div class="approach-copy">{tag('Our approach')}<h2>Educating the<br>whole person</h2>
    <p>The IHES Framework connects what learners know, how they think, and how they contribute. We help schools turn those principles into classroom and leadership practice.</p>
    <ul><li>School improvement and leadership development</li><li>Curriculum design and assessment</li><li>Teacher development and responsible technology use</li><li>Character, faith and community contribution</li></ul>
    {button('Explore our solutions','solutions.html')}
  </div>
</div></section>
<section class="section home-audiences"><div class="wrap">
  <div class="audience-heading">{tag('Who we support')}<h2>Find support for your role</h2></div>
  <div class="card-grid three">{audience_prompts()}</div>
  <a class="text-link audience-more" href="about.html#audience">See all audience pathways</a>
</div></section>
<section class="section home-consultation"><div class="wrap">
  <div class="consultation-panel"><span class="consultation-icon">{icon('compass')}</span><div><h2>Plan your next step with IHES</h2><p>Discuss consultancy, professional development or a partnership for your institution.</p></div>
  {button('Book a consultation','contact.html?intent=Consultation','gold')}</div>
</div></section>'''
page('index', HOME_TITLE, META, home, {'@context':'https://schema.org','@type':'EducationalOrganization','name':ORG,'alternateName':'IHES','description':META,'url':DOMAIN,'areaServed':['Nigeria','Africa','Global']})

about = inner('About IHES','We work with educators and institutions to connect intellectual development, character, practical competence and purposeful living.') + f'''
<section class="section"><div class="wrap split-panel"><div>{tag('Who we are')}<h2>Education for human flourishing</h2></div><div><p>Integrated Holistic Education Solutions is an educational consultancy and professional development initiative. We work with institutions, leaders, teachers, curriculum developers, researchers and other stakeholders to improve teaching, learning, leadership and institutional practice.</p><p>We draw on educational research, contemporary pedagogy and ethical principles to cultivate the whole person intellectually, morally, spiritually, socially and professionally.</p></div></div></section>
<section class="section tint"><div class="wrap card-grid three">
<article class="feature-card"><h2>Our vision</h2><p>To become a globally respected centre of excellence in integrated education, institutional transformation, educator development and human flourishing.</p></article>
<article class="feature-card"><h2>Our mission</h2><p>To transform educational practice through research-informed consultancy, curriculum development, professional training and leadership development that integrate knowledge, character, competence and purposeful living.</p></article>
<article class="feature-card"><h2>Our philosophy</h2><p>A coherent education helps learners understand, think independently, act responsibly and apply what they learn. Each part of the learning experience should reinforce the others.</p></article></div></section>
<section class="section"><div class="wrap"><h2>Our core values</h2><dl class="values">
<dt>Knowledge</dt><dd>Deep understanding and lifelong learning</dd><dt>Character</dt><dd>Integrity, responsibility and ethical conduct</dd><dt>Intellectual agency</dt><dd>Independent thought and sound judgment</dd><dt>Competence</dt><dd>Practical skills and meaningful application</dd><dt>Service</dt><dd>Contribution to society and human welfare</dd><dt>Excellence</dt><dd>Continuous improvement and quality</dd></dl></div></section>
<section class="section tint" id="audience"><div class="wrap"><h2>Find support for your role</h2><div class="card-grid three">{pathway_cards()}</div></div></section>
<section class="section"><div class="wrap split-panel"><article id="team"><h2>Leadership & team</h2><p>IHES brings together expertise in school improvement, curriculum development, educational leadership and professional learning.</p><a class="text-link" href="contact.html">Enquire about working with our team</a></article><article id="impact"><h2>How we assess impact</h2><p>We focus on evidence that shows changes in teaching, learning and institutional practice. Each engagement can define its own improvement priorities, observable indicators and review points.</p></article></div></section>
'''
for role in paths:
    about = about.replace(f'<article class="path-card"><h3>{h(role)}',f'<article id="path-{slug(role)}" class="path-card"><h3>{h(role)}')
page('about','About IHES | '+ORG,'Learn about the philosophy, vision and values behind IHES and find support for your education role.',about,dynamic=True)

positions = ['north','east','south','west','outer-top','outer-right','outer-left']
diagram = ''.join(f'<a class="node {position}" href="#dimension-{slug(d[0])}" data-dimension="{slug(d[0])}">{h(d[0])}</a>' for position,d in zip(positions,dims))
details = ''.join(f'''<article class="dimension-detail" id="dimension-{slug(d[0])}" data-detail="{slug(d[0])}">
<h3>{h(d[0])}</h3><p>{h(d[1])}</p><dl><dt>Learning experiences</dt><dd>{h(d[2])}</dd><dt>Assessment approaches</dt><dd>{h(d[3])}</dd><dt>Intended outcome</dt><dd>{h(d[4])}</dd></dl></article>''' for d in dims)
framework = inner('The IHES Framework','Integrated Holistic Education develops what learners know, who they become and how they apply their learning.', 'Framework') + f'''
<section class="section"><div class="wrap"><div class="section-top"><div>{tag('The educational model')}<h2>Seven dimensions of learning</h2></div><p>Select a dimension to explore its implications for teaching, learning and assessment.</p></div>
<div class="model-grid"><div><div class="model" aria-label="Integrated Holistic Education model"><div class="ring ring-outer"></div><div class="ring ring-inner"></div><div class="model-core">Integrated<br>Holistic<br>Education</div>{diagram}</div><p class="foundation"><strong>Foundation</strong> Ethical principles, educational research and purposeful learning</p></div><div class="model-detail" aria-live="polite">{details}</div></div></div></section>
<section class="section tint"><div class="wrap split-panel"><div><h2>Educational outcomes</h2><p>The dimensions work together to support human flourishing and responsible contribution.</p></div><ul class="outcomes"><li>Immersion of knowledge</li><li>Character building</li><li>Skills and competency enhancement</li><li>Academic achievement</li><li>Application of knowledge in life</li></ul></div></section>
<section class="section"><div class="wrap split-panel"><div><h2>Implementation framework</h2><ol class="steps"><li>Review existing practice and identify priorities.</li><li>Map the dimensions to curriculum outcomes and school routines.</li><li>Design learning experiences and agree on assessment evidence.</li><li>Pilot the approach, review results and refine practice.</li></ol></div><div><h2>Research & evidence</h2><p>Use research-informed practice and local evidence to decide where the framework can improve teaching, learning and institutional performance.</p><div class="button-group">{button('Read our insights','insights.html')}{button('Download framework','resources/ihes-framework-overview.pdf','outline')}</div></div></div></section>'''
page('framework','The IHES Framework | '+ORG,'Explore the seven dimensions of Integrated Holistic Education and practical ways to apply and assess them.',framework,dynamic=True)

def list_cards(records, kind):
    if not records:
        return '<p class="empty">No scheduled events are listed at the moment.</p>'
    cards = []
    for x in records:
        title = x['title']
        category = x.get('category','')
        href = action = ''
        if kind == 'solutions':
            action, href = 'Discuss this solution', 'contact.html?intent=Consultation'
        if kind == 'programmes':
            from urllib.parse import quote
            action, href = 'Register interest', 'contact.html?intent=Training%20registration&programme=' + quote(title)
        if kind == 'resources':
            action, href = 'Download PDF', 'resources/' + x['file'] + '.pdf'
        cards.append(f'''<article class="feature-card" id="{slug(title)}" data-category="{h(category)}" data-entry>
        {f'<span class="card-icon">{icon(x["icon"])}</span>' if x.get('icon') else ''}
        {f'<span class="card-kicker">{h(category)}</span>' if category else ''}
        <h3>{h(title)}</h3><p>{h(x.get('summary',''))}</p>
        {f'<details><summary>{"Read more" if kind == "insights" else "View details"}</summary><p>{h(x["body"])}</p></details>' if x.get('body') else ''}
        {f'<a class="text-link" href="{h(href)}"{" download" if kind == "resources" else ""}>{h(action)}</a>' if href else ''}</article>''')
    return ''.join(cards)

def collection(key, title, desc, kind, additional='', filters=True, schema_type=None):
    items = data[kind]
    categories = list(dict.fromkeys(x.get('category','') for x in items if x.get('category')))
    controls = f'''<div class="filters"><label>Search <input data-search type="search" placeholder="Search {h(title.lower())}"></label><label>Category <select data-filter><option value="">All categories</option>{''.join(f'<option>{h(c)}</option>' for c in categories)}</select></label></div>''' if filters else ''
    structured = {'@context':'https://schema.org','@graph':[{'@type':schema_type,'name':x['title'],'description':x['summary'],**({'provider':{'@type':'Organization','name':ORG}} if schema_type=='Course' else {'publisher':{'@type':'Organization','name':ORG}})} for x in items]} if schema_type else None
    page(key,title+' | '+ORG,desc,inner(title,desc)+f'''<section class="section"><div class="wrap">{controls}<p data-no-results class="empty" hidden>No items match your search.</p><div class="card-grid three" data-collection="{kind}">{list_cards(items,kind)}</div></div></section>'''+additional,structured,dynamic=True)

collection('solutions','Education Solutions','Consultancy, programme design and training for schools, education professionals and institutions.','solutions',cta('Discuss your priorities','Tell us what you want to improve and where you need support.','Book a consultation','contact.html?intent=Consultation'),False)
collection('academy','IHES Academy','Explore professional courses, certification pathways, leadership programmes, workshops and webinars.','programmes',f'<section class="section tint" id="calendar"><div class="wrap split-panel"><div><h2>Training calendar</h2><p>See the events page for published dates. Register your interest to enquire about a programme or request training for your team.</p>{button("View training events","news-events.html")}</div><div><h2>Training for your institution</h2><p>Discuss a development programme for your teaching, curriculum or leadership team.</p>{button("Request training","contact.html?intent=Training%20request","outline")}</div></div></section>',schema_type='Course')
collection('insights','Research & Insights','Explore articles, policy briefs and perspectives on integrated holistic education, school improvement and educator development.','insights',cta('The Holistic Educator','Sign up for insights and resources from IHES.','Subscribe to the newsletter','contact.html?intent=Newsletter'),schema_type='Article')
collection('resources','Resources','Download practical tools, templates and guides for schools, teachers and educational leaders.','resources')
collection('news-events','News & Events','Find upcoming training, workshops, announcements and past events from IHES.','events',cta('Programme enquiries','Ask about upcoming sessions or request a workshop for your institution.','Request training','contact.html?intent=Training%20request'),False)

partnerships = inner('Partnerships','Collaborate with IHES on institutional development, research, training and curriculum innovation.') + f'''<section class="section"><div class="wrap card-grid three">
<article class="feature-card"><span class="card-icon">{icon("school")}</span><h2>Institutional partnerships</h2><p>Develop an engagement around school improvement, performance or professional capacity.</p>{button("Become a partner","contact.html?intent=Partnership","outline")}</article>
<article class="feature-card" id="collaborate"><span class="card-icon">{icon("users")}</span><h2>Research and collaboration</h2><p>Work with IHES to explore a research question, test an approach or develop an educational resource.</p>{button("Propose a collaboration","contact.html?intent=Collaboration","outline")}</article>
<article class="feature-card"><span class="card-icon">{icon("compass")}</span><h2>Consultancy engagement</h2><p>Discuss institutional assessment, curriculum planning or a speaker for your event.</p>{button("Start a conversation","contact.html?intent=Consultation","outline")}</article>
</div></section>'''
page('partnerships','Partnerships | '+ORG,'Partner with IHES on educational development, research, consultancy and curriculum innovation.',partnerships,dynamic=True)

intents = ['General enquiry','Consultation','Training request','Training registration','Partnership','Collaboration','Invite IHES to speak','Institutional assessment','Newsletter']
contact = inner('Contact IHES','Tell us how IHES can support your school, team or institution.') + f'''<section class="section"><div class="wrap contact-grid"><div><h2>How can we help?</h2><p>Use this form to ask about consultancy, professional development, institutional partnerships or The Holistic Educator newsletter.</p><p>IHES works with schools and education stakeholders in Nigeria, across Africa and internationally.</p><a data-whatsapp class="button outline" hidden>Message IHES on WhatsApp</a></div>
<form class="panel contact-form" data-contact><h2>Send an enquiry</h2><label>How can we help?<select name="intent" required>{''.join(f'<option>{h(i)}</option>' for i in intents)}</select></label>
<div class="form-row"><label>Full name<input name="name" required maxlength="120" autocomplete="name"></label><label>Email address<input name="email" type="email" required maxlength="254" autocomplete="email"></label></div>
<label data-organ>School or organisation <span class="optional">(optional)</span><input name="organisation" maxlength="160" autocomplete="organization"></label>
<label data-programme hidden>Programme <input name="programme" maxlength="160"></label>
<label data-message>Tell us what you need<textarea name="message" rows="5" maxlength="3000" required></textarea></label>
<div class="trap" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
<label class="checkbox"><input name="consent" type="checkbox" required> <span>I agree to the handling of my details as described in the <a href="privacy.html">Privacy Policy</a>.</span></label>
<button type="submit" class="button primary">Send enquiry</button><p class="form-status" role="status"></p></form></div></section>'''
page('contact','Contact IHES | '+ORG,'Book a consultation, request training, register interest in a programme or contact IHES about a partnership.',contact,dynamic=True)

privacy = [('Information you provide','The contact form asks for details such as your name, email address and the information you choose to share. Information submitted through the form is used to respond to your request or manage the newsletter if you opt in.'),('Website usage','When internal analytics are active, the site counts page views in aggregate. Analytics counts do not include the contents of your enquiries or require a visitor tracking cookie.'),('Live chat','The live chat widget is provided by Tawk.to. The service may process chat messages, contact details you choose to provide, and technical information to operate the chat service. For more information, see <a href="https://www.tawk.to/privacy-policy/">Tawk.to Privacy Policy</a>.'),('Managing your information','Use the contact form to ask about the handling of your information, request a correction or withdraw a newsletter subscription. Avoid including sensitive personal information in an enquiry.')]
terms = [('Website content','IHES provides educational information and resources. Use professional judgment and adapt materials to your institution and local context.'),('Programme enquiries','Submitting an enquiry or registering interest does not confirm a place, a qualification or a consultancy engagement. Confirm arrangements directly with IHES.')]
cookies = [('Site storage','This website does not set advertising or analytics cookies. The hosting service may use essential cookies to manage sign-in and access for a private deployment.'),('Live chat storage','The Tawk.to live chat widget may use cookies and browser storage to manage chat connections and sessions. The storage used depends on the widget consent settings. For details, see <a href="https://help.tawk.to/article/what-are-tawkto-cookies-and-what-do-they-do">Tawk.to cookie information</a>.'),('Local copies','Opening the downloaded HTML files on your computer does not activate contact submissions or administration.')]
for key, title, sections in [('privacy','Privacy Policy',privacy),('terms','Terms of Use',terms),('cookies','Cookie Policy',cookies)]:
    page(key,title+' | IHES',title+' for the IHES website.',inner(title,'Information about using the IHES website.')+'<section class="section"><div class="wrap prose">'+''.join(f'<h2>{t}</h2><p>{p}</p>' for t,p in sections)+'</div></section>')

admin = inner('IHES Administration','Manage content, review enquiries and monitor website activity.') + '''
<section class="section"><div class="wrap" data-admin><p data-admin-status role="status">Checking access…</p><div data-admin-content hidden>
<div class="filters" aria-label="Admin sections">
<label>Module <select data-admin-module></select></label><button class="button outline" data-admin-refresh>Refresh</button></div>
<div data-admin-panel></div></div></div></section>'''
page('admin','Administration | IHES','Administration for the IHES website.',admin,indexable=False)

from blog import render_blog
blog_routes = render_blog(page, ROOT)

routes = ['', 'about.html','framework.html','solutions.html','academy.html','insights.html','resources.html','partnerships.html','news-events.html','contact.html','privacy.html','terms.html','cookies.html'] + blog_routes
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{DOMAIN}/{x}</loc></url>\n' for x in routes)+'</urlset>\n')
(OUT / 'robots.txt').write_text(f'User-agent: *\nDisallow: /admin.html\nDisallow: /api/\nSitemap: {DOMAIN}/sitemap.xml\n')
