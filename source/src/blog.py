"""Render the static monthly blog from blog.json.

For a new issue, add a record containing the same fields as the existing posts
and an image in public/assets. Rebuild the static website with scripts/build.py.
"""
from datetime import date
from html import escape as h
from pathlib import Path
from urllib.parse import quote
import json
import re

BLOG_DOMAIN = 'https://ihesinstitute.org'
BLOG_DESCRIPTION = 'Monthly articles on Islamic education, holistic development, educational leadership, teaching practice and personal well-being.'
POST_PREFIX = 'blog-'

def filename(post):
    return POST_PREFIX + post['slug'] + '.html'

def date_label(value):
    day = date.fromisoformat(value)
    return f'{day.day} {day.strftime("%B %Y")}'

def month_label(value):
    return date.fromisoformat(value + '-01').strftime('%B %Y')

def post_meta(post):
    return f'<span>{h(post.get("credit") or post["author"])}</span><span aria-hidden="true">·</span><time datetime="{h(post["date"])}">{date_label(post["date"])}</time><span aria-hidden="true">·</span><span>{post["reading_minutes"]} min read</span>'

def cover(post, lazy=True):
    loading = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'<img src="{h(post["image"])}" alt="{h(post["alt"])}" width="1320" height="880"{loading}>'

def card(post, featured=False):
    return f'''<article class="blog-card{' blog-featured' if featured else ''}" data-blog-post data-month="{h(post["date"][:7])}" data-category="{h(post["category"])}">
      <a class="blog-cover" href="{filename(post)}" tabindex="-1" aria-hidden="true">{cover(post, not featured)}</a>
      <div class="blog-card-content">
        <div class="blog-kicker"><span>{h(post["category"])}</span>{'<span class="blog-feature-label">Featured article</span>' if featured else ''}</div>
        <h2><a href="{filename(post)}">{h(post["title"])}</a></h2>
        <p>{h(post["summary"])}</p>
        <div class="blog-meta">{post_meta(post)}</div>
        <a class="text-link" href="{filename(post)}">Read article <span aria-hidden="true">→</span><span class="sr-only">: {h(post["title"])}</span></a>
      </div>
    </article>'''

def section_toc(body):
    headings = re.findall(r'<h2[^>]*id="([^"]+)"[^>]*>(.*?)</h2>',body,re.S)
    links=[]
    for key, label in headings:
        # Heading content comes from the supplied ODT conversion.
        label = re.sub(r'<bdi[^>]*>.*?</bdi> — ', '', label)
        label = re.sub(r'<[^>]+>', '', label)
        links.append(f'<li><a href="#{h(key)}">{label}</a></li>')
    return '<details class="blog-toc" open><summary>In this article</summary><ol>'+''.join(links)+'</ol></details>' if links else ''

def share(post):
    link = BLOG_DOMAIN + '/' + filename(post)
    enc = quote(link, safe='')
    title = quote(post['title'],safe='')
    return f'''<div class="blog-share" aria-label="Share this article">
      <strong>Share article</strong>
      <a href="https://wa.me/?text={title}%20{enc}" target="_blank" rel="noopener noreferrer">WhatsApp</a>
      <a href="https://www.linkedin.com/sharing/share-offsite/?url={enc}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
      <a href="mailto:?subject={title}&amp;body={enc}">Email</a>
      <button type="button" data-copy-link="{h(link)}">Copy link</button>
      <span role="status" class="blog-copy-status" data-copy-status></span>
    </div>'''

def render_blog(page, root):
    posts=json.loads((root/'src/blog.json').read_text(encoding='utf-8'))
    posts=sorted(posts,key=lambda p:p['date'],reverse=True)
    if len({p['slug'] for p in posts}) != len(posts):
        raise ValueError('Blog slugs must be unique.')
    months=sorted({p['date'][:7] for p in posts},reverse=True)
    categories=sorted({p['category'] for p in posts})
    month_options=''.join(f'<option value="{h(m)}">{month_label(m)}</option>' for m in months)
    category_options=''.join(f'<option value="{h(c)}">{h(c)}</option>' for c in categories)
    issues=[]
    for month in months:
        articles=''.join(card(p,p is posts[0]) for p in posts if p['date'][:7]==month)
        issues.append(f'<section data-issue="{month}" aria-labelledby="issue-{month}" style="margin-bottom:2.5rem"><h2 id="issue-{month}" style="margin-bottom:1.2rem">{month_label(month)}</h2><div class="blog-grid">{articles}</div></section>')
    listing=f'''<section class="inner-hero blog-intro"><div class="wrap">
      <a class="breadcrumb" href="index.html">Home</a><span class="crumb-separator">/</span><span class="breadcrumb-current">Blog</span>
      <h1>IHES Blog</h1><p>Monthly reflections and practical insights on Islamic education, holistic development and teaching with purpose.</p>
    </div></section>
    <section class="section blog-list-section"><div class="wrap">
      <div class="blog-list-heading"><p class="eyebrow"><span></span>Monthly editions</p><span class="blog-results" aria-live="polite" data-blog-count>{len(posts)} articles</span></div>
      <div class="blog-filters" data-blog-filters hidden>
        <label>Search articles<input type="search" placeholder="Search by title, topic or author" data-blog-search></label>
        <label>Category<select data-blog-category><option value="">All categories</option>{category_options}</select></label>
        <label>Archive<select data-blog-month><option value="">All months</option>{month_options}</select></label>
        <button class="button outline" type="button" data-blog-reset>Reset</button>
      </div>
      <p class="empty" data-blog-empty hidden>No articles match your search. Try another topic or reset the filters.</p>
      {''.join(issues)}
    </div></section>'''
    schema={'@context':'https://schema.org','@type':'Blog','name':'IHES Blog','description':BLOG_DESCRIPTION,'url':BLOG_DOMAIN+'/blog.html','blogPost':[{'@type':'BlogPosting','headline':p['title'],'url':BLOG_DOMAIN+'/'+filename(p),'datePublished':p['date']} for p in posts]}
    page('blog','IHES Blog | Monthly Articles',BLOG_DESCRIPTION,listing,schema=schema, social_image=posts[0]['image'], blog=True)
    for post in posts:
        other=[p for p in posts if p['slug']!=post['slug']]
        note=f'<p class="blog-editor-note">{h(post["editorial_note"])}</p>' if post.get('editorial_note') else ''
        related=f'''<section class="blog-related"><div class="wrap"><h2>Read another article</h2><div class="blog-grid">{''.join(card(p) for p in other[:2])}</div><a class="button outline" href="blog.html">View all articles</a></div></section>''' if other else ''
        article=f'''<article class="blog-article"><header class="blog-article-header"><div class="wrap">
          <a class="breadcrumb" href="index.html">Home</a><span class="crumb-separator">/</span><a class="breadcrumb" href="blog.html">Blog</a><span class="crumb-separator">/</span><span class="breadcrumb-current">{h(post["category"])}</span>
          <p class="blog-article-category">{h(post["category"])}</p><h1>{h(post["title"])}</h1><p class="blog-subtitle">{h(post["subtitle"])}</p>
          <div class="blog-meta">{post_meta(post)}</div>
        </div></header>
        <figure class="wrap blog-hero-image">{cover(post, False)}<figcaption>Illustrative image generated for IHES.</figcaption></figure>
        <div class="wrap blog-reading-layout">
          <aside class="blog-sidebar">{section_toc(post['body_html'])}{share(post)}</aside>
          <div class="blog-prose">{note}{post['body_html']}<div class="blog-end"><a class="text-link" href="blog.html">← Back to the IHES Blog</a></div></div>
        </div></article>{related}'''
        schema={'@context':'https://schema.org','@type':'BlogPosting','headline':post['title'],'description':post['summary'],'image':BLOG_DOMAIN+'/'+post['image'],'datePublished':post['date'],**({'author':{'@type':'Person','name':post['author']}} if post.get('author') else {}),'publisher':{'@type':'Organization','name':'Integrated Holistic Education Solutions'},'articleSection':post['category'],'inLanguage':'en','wordCount':post['word_count'],'mainEntityOfPage':BLOG_DOMAIN+'/'+filename(post)}
        page(POST_PREFIX+post['slug'],post['title']+' | IHES Blog',post['summary'],article,schema=schema,social_image=post['image'],blog=True,nav_page='blog',article_date=post['date'])
    return ['blog.html']+[filename(p) for p in posts]
