IHES WEBSITE — NAVY AND GOLD EDITION

Extract the entire ZIP, then open index.html in your browser. Keep the assets
and resources folders beside it. Navigation, programme search, the interactive
framework and six PDF resources work offline.

Form submissions, newsletter sign-ups and administration use the hosted site:
https://ihes-holistic-education.workspace-091724.chatgpt.site/

The source folder includes editable page templates, the programme and resource
content, CSS, JavaScript and the hosting code. To rebuild the offline site,
install Python 3 and ReportLab and run this command from the source folder:
    python scripts/build.py --static
The resulting website is in source/dist/website.

The photographs illustrate the IHES approach. They are not staff portraits
or photographs of an IHES event.

MONTHLY BLOG
The Blog page and individual article pages are generated from
source/src/blog.json by source/src/blog.py. Add one record per new
article, using an ISO publication date (YYYY-MM-DD), a unique slug,
an author, a category, a summary, an image path and accessible alt text,
reading time, word count and clean article HTML. Place its WebP cover
image in source/public/assets. Rebuild using:
    cd source
    python scripts/build.py --static
Copy the generated HTML pages, sitemap.xml, robots.txt and the new
assets from source/dist/website to the repository root, retaining CNAME.
Commit the updated source and generated files to main; GitHub Pages
will publish the new edition. The month/archive and category filters
are generated automatically from the article dates and categories.
