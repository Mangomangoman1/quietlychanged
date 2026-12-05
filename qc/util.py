"""Small shared helpers: escaping, slugs, dates, light markdown."""
import datetime, html, re

E = html.escape
LABEL = {"pricing": "Pricing", "terms": "Terms", "privacy": "Privacy"}
IMPACT = {1: "Minor", 2: "Notable", 3: "Major"}

def slug(x): return re.sub(r"[^a-z0-9]+", "-", x.lower().replace("+", "-plus")).strip("-")
def slug_tr(x): return re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-")
def art_slug(d, c): return f"{d}-{slug(c['service'])}-{slug(c.get('headline') or c.get('page', 'update'))}"[:90].strip("-")
def date(s): return datetime.date.fromisoformat(s)
def nice(d): return date(d).strftime("%B %-d, %Y")
def short(d): return date(d).strftime("%b %-d")
def short_y(d): return date(d).strftime("%b %-d, %Y")
def weekday(d): return date(d).strftime("%A, %B %-d, %Y")
def days_until(d, today): return (date(d) - date(today)).days

def plain(t):
    """Light markdown -> plain text for meta descriptions / JSON-LD: [label](url) -> label,
    drop **bold** / *em* / __ / ` markers and # heading / - list prefixes, collapse whitespace."""
    t = t or ""
    t = re.sub(r"!?\[([^\]]*)\]\(([^)\s]*)\)", r"\1", t)
    t = re.sub(r"(?m)^\s{0,3}#{1,6}\s+", "", t)
    t = re.sub(r"(?m)^\s*[-*]\s+", "", t)
    t = re.sub(r"\*\*|`", "", t)
    t = re.sub(r"(?<!\w)__(\S(?:.*?\S)?)__(?!\w)", r"\1", t)
    t = re.sub(r"(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()

def clip_plain(t, n=155):
    t = plain(t)
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"

def monogram(name):
    m = re.search(r"[A-Za-z0-9]", name)
    return (m.group(0) if m else "?").upper()

def md(t):
    """The light markdown the daily summaries use: # / ## headings, - lists, **bold**, [links](url)."""
    out = []; inl = False
    for l in t.splitlines():
        e = E(l); e = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e); e = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', e)
        if l.startswith("- "):
            if not inl: out.append("<ul>"); inl = True
            out.append(f"<li>{e[2:]}</li>"); continue
        if inl: out.append("</ul>"); inl = False
        if l.startswith("## "): out.append(f"<h2>{e[3:]}</h2>")
        elif l.startswith("# "): out.append(f"<h1>{e[2:]}</h1>")
        elif l.strip(): out.append(f"<p>{e}</p>")
    if inl: out.append("</ul>")
    return "\n".join(out)

def plural(n, word, pl=None): return f"{n} {word if n == 1 else (pl or word + 's')}"

def words(h):
    """Visible word count of an HTML fragment (scripts/styles dropped, tags stripped)."""
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    return len(html.unescape(re.sub(r"<[^>]+>", " ", h)).split())

def inline(t):
    """Escape text, then allow [label](url) links and **bold**."""
    e = E(t); e = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', e)
