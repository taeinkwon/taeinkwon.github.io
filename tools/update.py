"""Refresh the static publication lists and linked data. Requires Python 3.9+."""
import json
import re
from html import escape as esc, unescape
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://" + (ROOT / "CNAME").read_text(encoding="utf-8").strip() + "/"
PERSON = BASE + "#taein-kwon"
ARCHIVE = BASE + "publications/"
DATA = Path(__file__).with_name("papers.json")
papers = sorted(json.loads(DATA.read_text(encoding="utf-8")), key=lambda r: (-r["year"], r.get("order", 99)))
assert len({p["id"] for p in papers}) == len(papers)
for paper in papers:
    assert re.fullmatch(r"[a-z0-9-]+", paper["id"])
    assert (ROOT / paper["image"]).is_file()


def names(p):
    plain = unescape(re.sub(r"<[^>]+>", "", p["authors"]))
    return [name.strip(" *") for name in plain.split(",")]


def project(p):
    path = p["links"].get("Project", "")
    return path if path.startswith("projects/") else ""


def record(p):
    url = BASE + project(p).removesuffix("index.html") if project(p) else ARCHIVE + "#" + p["id"]
    authors = [{"@type": "Person", "name": n} for n in names(p)]
    for author in authors:
        if author["name"] == "Taein Kwon":
            author["@id"] = PERSON
    venue = p.get("journal", p["venue"])
    entry = {
        "@type": "ScholarlyArticle", "@id": url + ("#article" if project(p) else ""),
        "url": url, "headline": p["title"], "name": p["title"],
        "author": authors, "description": p["lead"], "image": BASE + p["image"],
        "datePublished": str(p.get("issueYear", p["year"])),
        "sameAs": p["links"]["Paper"],
    }
    if "journal" in p:
        if all(k in p for k in ("issue", "volume", "pages")):
            entry["isPartOf"] = {
                "@type": "PublicationIssue", "issueNumber": p["issue"],
                "isPartOf": {"@type": "PublicationVolume", "volumeNumber": p["volume"],
                             "isPartOf": {"@type": "Periodical", "name": venue}},
            }
            entry["pagination"] = p["pages"]
        else:
            entry["isPartOf"] = {"@type": "Periodical", "name": venue}
    elif venue == "Technical report":
        entry["genre"] = venue
    else:
        entry["isPartOf"] = {"@type": "CreativeWork", "name": venue + " " + str(p["year"]) + " proceedings"}
    if p.get("doi"):
        entry["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]}
    return entry


def script(obj):
    data = json.dumps(obj, ensure_ascii=False, indent=2).replace("<", r"\u003c")
    return '<script type="application/ld+json">\n' + data + '\n  </script>'


def render_entry(p, home):
    prefix = "" if home else "../"
    tag = "h4" if home else "h3"
    mark = " data-selected" if p["selected"] else ""
    def link(label, url):
        href = url if url.startswith(("https://", "http://")) else prefix + url
        return f'<a href="{esc(href)}">{esc(label)}</a>'
    links = " ".join(link(k, v) for k, v in p["links"].items())
    title = link(p["title"], p["links"].get("Project", p["links"]["Paper"]))
    notes = f'<p class="notes">{esc(p["notes"])}</p>' if p["notes"] else ""
    distinction = f'<span class="distinction"> · {esc(p["distinction"])}</span>' if p["distinction"] else ""
    venue = esc(p["venue"]) + " " + str(p["year"])
    if "issueYear" in p:
        venue = esc(p["venue"]) + " · Accepted " + str(p["year"])
    return f'''        <article class="paper" id="{p['id']}"{mark}>
          <img loading="lazy" src="{prefix}{esc(p['image'])}" alt="{esc(p['title'])} ({esc(p['venue'])} {p['year']})">
          <div>
            <{tag}>{title}</{tag}>
            <p class="authors">{p['authors']}</p>
            <p class="venue"><em>{venue}</em>{distinction}</p>{f"{chr(10)}            {notes}" if notes else ""}
            <p class="takeaway">{esc(p['lead'])}</p>
            <div class="resources">{links}</div>
            <details>
              <summary>Summary</summary>
              <p>{esc(p['summary'])}</p>
            </details>
          </div>
        </article>'''


def update_list(home):
    path = ROOT / ("index.html" if home else "publications/index.html")
    text = path.read_text(encoding="utf-8")
    blocks = []
    for year, group in groupby(papers, key=lambda p: p["year"]):
        blocks.append(f'      <section class="year" id="year-{year}">')
        blocks.append(f'        <h3 class="year-label">{year}</h3>' if home else f'        <h2>{year}</h2>')
        blocks.extend(render_entry(p, home) for p in group)
        blocks.append("      </section>")
    start = text.index('      <section class="year"')
    end = text.index("\n    </section>", start)
    text = text[:start] + "\n".join(blocks) + text[end:]
    if not home:
        schema = {
            "@context": "https://schema.org", "@type": "CollectionPage",
            "url": ARCHIVE, "name": "Publications by Taein Kwon",
            "description": "Egocentric Embodied AI and related research by Taein Kwon.",
            "about": {"@id": PERSON, "@type": "Person", "name": "Taein Kwon"},
            "hasPart": [record(p) for p in papers],
        }
        text = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: script(schema), text, flags=re.S)
    path.write_text(text, encoding="utf-8")


def update_project(p):
    path = ROOT / project(p)
    text = path.read_text(encoding="utf-8")
    entry = record(p)
    entry["image"] = re.search(r'<meta property="og:image" content="([^"]+)"', text)[1]
    schema = {"@context": "https://schema.org", **entry}
    tags = [("title", p["title"]), *(("author", n) for n in names(p)),
            ("publication_date", entry["datePublished"]), ("conference_title", p["venue"])]
    metadata = "\n  ".join(f'<meta name="citation_{k}" content="{esc(v)}">' for k,v in tags)
    start = text.index('<meta name="citation_title"')
    end = text.index("</script>", start) + len("</script>")
    text = text[:start] + metadata + "\n  " + script(schema) + text[end:]
    for attr in ['name="description"', 'property="og:description"']:
        text = re.sub(r'<meta ' + attr + ' content="[^"]*">', lambda m: f'<meta {attr} content="{esc(p["lead"])}">', text)
    text = re.sub(r'<h1>.*?</h1>', lambda m: '<h1>' + esc(p["title"]) + '</h1>', text, count=1)
    text = re.sub(r'\n        <p class="project-lead">.*?</p>', '', text)
    text = text.replace('      </header>', '        <p class="project-lead">' + esc(p["lead"]) + '</p>\n      </header>', 1)
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    update_list(True)
    update_list(False)
    for paper in papers:
        if project(paper):
            update_project(paper)
