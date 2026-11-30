#!/usr/bin/env python3
"""Build the i-Trace multi-page site.

Edit content in src/partials/*.html or the data below, then run:
    python3 src/build.py
Every page (index.html, about.html, ...) is regenerated in the repo root
with the shared header, dropdown navigation and footer.
"""
import hashlib
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
PART = ROOT / "src" / "partials"
REMOTE = "https://itracepharma.com/wp-content/uploads/"


def part(name):
    return (PART / f"{name}.html").read_text()


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
PHONE1, PHONE2 = "+91-9096335375", "+91-9096154639"
EMAIL = "bd@itracepharma.com"
LINKEDIN = "https://www.linkedin.com/company/itrace-pharmaceutical-solutions-private-limited/"

def photo(src, remote, alt, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="assets/{src}" data-r="{REMOTE}{remote}" alt="{alt}" loading="lazy" '
            "onerror=\"if(this.dataset.r){this.src=this.dataset.r;this.dataset.r=''}else{this.parentNode.remove()}\">")

SERVICES = [
    dict(slug="extractables-leachables", code="S—01", study="Extractables & Leachables",
         title="Extractables &amp; Leachables", plain="Extractables and Leachables",
         short="Compounds that migrate from packaging, container-closure and process components into drug product, supported by toxicological assessment.",
         img=photo("lab-service-3.jpg", "2018/12/lab-service-3.jpg", "Analytical chemistry laboratory work"),
         what="Extractables are compounds drawn out of packaging, container-closure, manufacturing or delivery-device materials under exaggerated laboratory conditions. Leachables are the compounds that actually migrate into the drug product during manufacture and storage. A study profiles the extractables first, then targets and quantifies the leachables across shelf life.",
         why="Leachables can compromise product quality and patient safety, affecting stability, potency or toxicity. Risk is highest for inhalation and injectable products, where contact with packaging is close. Regulators expect a risk-based E&amp;L assessment backed by toxicological evaluation.",
         how="We profile extractables and quantify leachables using mass spectrometry and spectroscopy, and support results with toxicological assessment. Studies also cover plastic analysis and medical-device analysis per ISO 10993-17 and ISO 10993-18.",
         tech=["LC-MS/MS", "GC-MS/MS", "ICP-MS", "FTIR"],
         guide=["USP &lt;1663&gt;", "USP &lt;1664&gt;", "USP &lt;661&gt; / &lt;661.2&gt;", "USP &lt;381&gt;", "PQRI", "BPOG", "ISO 10993-17 / -18", "ICH Q3E (draft, 2025)"]),
    dict(slug="nitrosamines", code="S—02", study="Nitrosamines",
         title="Nitrosamines", plain="Nitrosamines",
         short="Detection and quantitation of nitrosamine impurities in drug substances and products using high-sensitivity mass spectrometry.",
         img=photo("1600x900.jpg", "2022/11/1600x900.jpg", "Sample vials prepared for trace analysis"),
         what="N-nitrosamines can form when amines react with nitrosating agents such as nitrites during API synthesis, formulation or storage. They include small-molecule nitrosamines like NDMA and NDEA, and nitrosamine drug substance-related impurities (NDSRIs) formed from the API itself.",
         why="Many nitrosamines are probable human carcinogens and sit in the ICH M7 \"cohort of concern\". Since NDMA was found in sartan medicines in 2018, regulators have required risk assessment, confirmatory testing and control at nanogram-per-day limits (FDA: 96 ng/day for NDMA). That demands highly sensitive, validated methods.",
         how="We develop and validate trace-level methods for nitrosamines and NDSRIs, and run confirmatory testing of drug substances and products on tandem mass spectrometry platforms.",
         tech=["LC-MS/MS", "GC-MS/MS"],
         guide=["FDA guidance Rev. 2 (2024)", "FDA NDSRI AI limits", "EMA Art. 5(3)", "ICH M7"]),
    dict(slug="glass-delamination", code="S—03", study="Glass Delamination",
         title="Glass Delamination", plain="Glass Delamination",
         short="Assessment of inner-surface durability of glass containers, including SEM-EDS surface examination, aligned with USP &lt;1660&gt;.",
         img=photo("photos/sem-lab.jpg", "2021/08/DSC_0125.jpg", "ZEISS scanning electron microscope at the i-Trace laboratory"),
         what="Delamination is the breakdown of a glass container's inner surface, shedding thin glass flakes (lamellae) into the drug solution. Testing evaluates inner-surface durability using accelerated stress studies, particle and visual inspection, extract chemistry (e.g. Si, B, Na) and SEM-EDS imaging of the surface.",
         why="Glass flakes in injectable products are a patient-safety risk and have led to recalls; FDA issued an advisory on glass lamellae in 2011. Risk rises with high pH, citrate or phosphate buffers, terminal sterilisation and long storage, so container suitability should be demonstrated early.",
         how="We stress containers with your formulation or simulants, then examine the surface by SEM-EDS and analyse the extracted elements.",
         tech=["SEM-EDS", "ICP-MS"],
         guide=["USP &lt;1660&gt;", "USP &lt;660&gt;"]),
    dict(slug="method-development-validation", code="S—04", study="Method Development & Validation",
         title="Method Development &amp; Validation", plain="Method Development and Validation",
         short="All types of method development and validation, plus stability and batch analysis testing.",
         img=photo("photos/pipetting.jpg", "2022/11/pexels-martin-lopez-954583-scaled.jpg", "Sample preparation by pipette in the laboratory"),
         what="Method development designs an analytical procedure that is fit for purpose, choosing the technique, column, mobile phase, detector and sample preparation. Validation then demonstrates its performance: specificity, accuracy, precision, working range, detection and quantitation limits, and robustness.",
         why="Every release, stability and impurity result depends on the method behind it. Regulatory submissions require validated procedures, and weak methods lead to OOS investigations, failed transfers and delays.",
         how="We develop new methods and troubleshoot existing ones, validate them, and use them for stability studies and batch analysis testing.",
         tech=["HPLC", "LC-MS/MS", "GC-MS/MS", "UV", "FTIR"],
         guide=["ICH Q2(R2)", "ICH Q14", "USP &lt;1225&gt;", "EMEA guidelines"]),
    dict(slug="elemental-impurity-analysis", code="S—05", study="Elemental Impurity Analysis",
         title="Elemental Impurity Analysis", plain="Elemental Impurity Analysis",
         short="Elemental impurities by ICP-MS in line with USP &lt;232&gt; and &lt;233&gt;.",
         img=photo("photos/pouring.jpg", "2022/11/louis-reed-JeInkKlI2Po-unsplash-scaled.jpg", "Preparing a sample solution in the laboratory"),
         what="Elemental impurities are trace metals that can enter a drug from synthesis catalysts, raw materials and excipients, manufacturing equipment or container-closure systems. They are quantified at trace level, typically by ICP-MS, using procedures validated to USP &lt;233&gt;.",
         why="Elements such as arsenic, cadmium, mercury and lead are toxic even at low doses. ICH Q3D sets Permitted Daily Exposures (PDEs) for 24 elements by route of administration (oral, parenteral and inhalation) and expects a documented risk assessment and control strategy for each product.",
         how="We quantify elemental impurities in drug substances, products and packaging extracts by ICP-MS.",
         tech=["ICP-MS"],
         guide=["ICH Q3D", "USP &lt;232&gt;", "USP &lt;233&gt;"]),
    dict(slug="genotoxic-impurities", code="S—06", study="Genotoxic Impurities",
         title="Genotoxic Impurities", plain="Genotoxic Impurities",
         short="Identification and control-level analysis of potentially genotoxic impurities.",
         img=part("illus6"),
         what="Genotoxic (mutagenic) impurities are DNA-reactive substances, often reactive reagents, intermediates or by-products such as alkyl halides, epoxides or sulfonate esters. They can damage DNA and may raise cancer risk even at low levels.",
         why="ICH M7 requires these impurities to be assessed, including by (Q)SAR prediction, and controlled to limits such as the Threshold of Toxicological Concern (1.5 µg/day for lifetime exposure). At typical doses that means ppm-level quantitation, which needs sensitive, specific methods.",
         how="We develop and validate trace-level methods to identify and quantify potentially genotoxic impurities at their control limits.",
         tech=["LC-MS/MS", "GC-MS/MS"],
         guide=["ICH M7", "(Q)SAR", "TTC 1.5 µg/day"],
         figure=("photos/genotoxic-alerts.jpg", "2022/11/genotoxic.jpg",
                 "Structural alert groups: chemical features that flag a compound as potentially mutagenic during ICH M7 assessment.")),
]
for sv in SERVICES:
    sv["file"] = f"service-{sv['slug']}.html"
    sv["quote"] = f"quote.html?study={quote(sv['study'])}"

INSTRUMENTS = [
    dict(slug="lc-ms-ms", name="LC-MS/MS", cat="Mass spectrometry", full="Liquid chromatography – tandem mass spectrometry",
         what="Liquid chromatography separates the compounds in a sample; a tandem (triple quadrupole) mass spectrometer then selects each target ion and a characteristic fragment, giving highly selective and sensitive quantitation even in complex matrices.",
         why="It is the workhorse for trace-level work on non-volatile and thermally labile compounds, where limits are set in nanograms per day or parts per million.",
         uses=["nitrosamines", "genotoxic-impurities", "extractables-leachables", "method-development-validation"]),
    dict(slug="gc-ms-ms", name="GC-MS/MS", cat="Mass spectrometry", full="Gas chromatography – mass spectrometry (single and triple quadrupole)",
         what="Gas chromatography separates volatile and semi-volatile compounds, which are then identified and quantified by mass spectrometry. Single-quadrupole mode supports screening and identification; triple-quadrupole mode gives selective trace quantitation.",
         why="It is suited to volatile analytes such as small nitrosamines (e.g. NDMA, NDEA), volatile and semi-volatile extractables, and reactive genotoxic impurities such as alkyl halides.",
         uses=["nitrosamines", "extractables-leachables", "genotoxic-impurities", "method-development-validation"]),
    dict(slug="icp-ms", name="ICP-MS", cat="Elemental analysis", full="Inductively coupled plasma mass spectrometry",
         what="An argon plasma breaks the sample down into atoms and ionises them; the mass spectrometer then measures each element by mass, many elements in a single run.",
         why="It detects metals at trace and ultra-trace levels, as needed for elemental impurity limits under ICH Q3D and USP &lt;232&gt;/&lt;233&gt;, elemental extractables, and glass extract chemistry.",
         uses=["elemental-impurity-analysis", "extractables-leachables", "glass-delamination"]),
    dict(slug="sem-eds", name="SEM-EDS", cat="Surface analysis", full="Scanning electron microscopy with energy-dispersive X-ray spectroscopy",
         what="An electron beam produces high-magnification images of a surface, while EDS reads the X-rays it emits to show which elements are present and where.",
         why="It reveals surface damage and glass flakes (lamellae) that cannot be seen by eye, and identifies the elemental make-up of particles and surfaces.",
         uses=["glass-delamination"]),
    dict(slug="hplc", name="HPLC", cat="Chromatography", full="High-performance liquid chromatography",
         what="A high-pressure liquid chromatograph separates the components of a sample on a packed column, and a detector (such as UV) measures each one.",
         why="It is the core technique for assay and related-substance methods, stability studies and batch analysis, and the starting point for most method development and validation.",
         uses=["method-development-validation"]),
    dict(slug="ftir", name="FTIR", cat="Spectroscopy", full="Fourier-transform infrared spectroscopy",
         what="Infrared light is passed through or reflected from a sample; the absorption pattern acts as a fingerprint of its chemical bonds and functional groups.",
         why="It identifies materials quickly, for example confirming the polymer type of packaging components in extractables studies, or supporting identity testing.",
         uses=["extractables-leachables", "method-development-validation"]),
    dict(slug="uv", name="UV", cat="Spectroscopy", full="UV spectrophotometer",
         what="A UV spectrophotometer measures how much ultraviolet (and visible) light a solution absorbs at set wavelengths.",
         why="It provides fast, reliable quantitative measurements that support assays and method development work.",
         uses=["method-development-validation"]),
]
for ins in INSTRUMENTS:
    ins["file"] = f"instrument-{ins['slug']}.html"

INST_SYSTEMS = {'lc-ms-ms': ('LCMSMS-Thermo-Fisher-2048x1085.jpg', 'Thermo Scientific™ TSQ Quantis™ Triple Quadrupole Mass Spectrometer', ['Chromeleon™ chromatography data system software (21 CFR)', 'Built for the low detection limits needed to quantify nitrosamine impurities', 'Used to quantify extractable and leachable compounds']), 'gc-ms-ms': ('GCMSMS-Thermo-Fisher.jpg', 'Thermo Scientific™ TSQ™ 8000 Evo Triple Quadrupole GC-MS/MS with FID detector', ['Chromeleon™ software', 'Headspace autosampler for identifying and quantifying volatile compounds', 'FID detector for routine analysis and validation of residual solvents', 'Triple quadrupole detector for nitrosamine quantification, using FDA-published and in-house methods', 'Built-in NIST library to identify most compounds seen in extractables and leachables studies']), 'icp-ms': ('ICP-MS-Thermo-Fisher-.jpg', 'Thermo Scientific™ iCAP™ RQ ICP-MS', ['Complete trace multi-element analysis with comprehensive interference removal', 'Low detection limits for heavy metals and the ICH Q3D element list', 'Qtegra™ Intelligent Scientific Data Solution™ (ISDS) software']), 'sem-eds': ('SEM-EVO-18.jpg', 'ZEISS EVO 18 Special Edition scanning electron microscope with EDS', ['High-resolution surface imaging at magnifications above 100,000×', 'EDS detects the X-rays emitted under the electron beam to show elemental composition', 'Used for surface analysis and material characterisation, including glass delamination per USP &lt;1660&gt;'])}
# Freely licensed representative photos (Wikimedia Commons) where i-Trace has no own photo.
STOCK_PHOTOS = {
    "hplc": dict(artist="Pravin konde", lic="CC BY-SA 4.0", licurl="https://creativecommons.org/licenses/by-sa/4.0/",
                 page="https://commons.wikimedia.org/wiki/File:000_Nexera_FV_blue_JPG.jpg"),
    "ftir": dict(artist="Wang, F., Zhang, L., Zhang, X., Li, H. and Wu, S.", lic="CC BY 4.0", licurl="https://creativecommons.org/licenses/by/4.0/",
                 page="https://commons.wikimedia.org/wiki/File:FTIR_spectrometer.png"),
    "uv": dict(artist="Wiki210397", lic="CC BY-SA 4.0", licurl="https://creativecommons.org/licenses/by-sa/4.0/",
               page="https://commons.wikimedia.org/wiki/File:Wiki21039722.jpg"),
}
for ins in INSTRUMENTS:
    sysinfo = INST_SYSTEMS.get(ins["slug"])
    ins["credit"] = STOCK_PHOTOS.get(ins["slug"])
    if ins["credit"]:
        ins["photo"] = (f"instruments/{ins['slug']}.jpg", None)
    else:
        ins["photo"] = (f"instruments/{ins['slug']}.jpg", "2022/11/" + sysinfo[0]) if sysinfo else None
    ins["model"] = sysinfo[1] if sysinfo else None
    ins["features"] = sysinfo[2] if sysinfo else []
INST_BY_NAME = {i["name"]: i for i in INSTRUMENTS}
SVC_BY_SLUG = {sv["slug"]: sv for sv in SERVICES}

NAV = [
    ("home", "Home", "index.html", None),
    ("about", "About Us", "about.html", [
        ("About i-Trace", "about.html"), ("Vision &amp; Mission", "vision-mission.html"), ("Founders", "founders.html")]),
    ("services", "Services", "services.html",
        [("All services", "services.html")] + [(sv["title"], sv["file"]) for sv in SERVICES]),
    ("accreditations", "Accreditations", "accreditations.html", None),
    ("instruments", "Instruments", "instruments.html",
        [("All instruments", "instruments.html")] + [(i["name"], i["file"]) for i in INSTRUMENTS]),
    ("careers", "Careers", "careers.html", None),
    ("contact", "Contact Us", "contact.html", [
        ("Contact details", "contact.html"), ("Request a Quote", "quote.html")]),
]

SECTORS = {k: sub for k, _, _, sub in NAV if sub}


def sector_nav(key, current):
    """Sibling pages of a menu section, shown as tabs under the page header."""
    return [(t, h, h == current) for t, h in SECTORS[key]]

AC = ' aria-current="page"'
CARET = '<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'

# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------
def header(active):
    items = []
    for key, label, href, sub in NAV:
        cur = ' aria-current="page"' if key == active else ""
        cls = "top active" if key == active else "top"
        if not sub:
            items.append(f'      <li><a href="{href}" class="{cls}"{cur}>{label}</a></li>')
            continue
        wide = " wide" if len(sub) > 6 else ""
        links = "".join(f'<a href="{h}">{t}</a>' for t, h in sub)
        items.append(
            f'      <li class="has-dd"><a href="{href}" class="{cls}"{cur}>{label}</a>'
            f'<button class="dd-btn" type="button" aria-expanded="false" aria-label="{re.sub("&amp;", "and", label)} menu">{CARET}</button>'
            f'<div class="dd{wide}">{links}</div></li>')
    menu = "\n".join(items)
    return f'''<header id="top">
  <div class="topbar"><div class="wrap tb-in mono">
    <span class="tb-hours">Mon – Sat · 09:30 – 18:30 IST</span>
    <span class="tb-r">
      <a href="tel:{PHONE1.replace('-', '')}">{PHONE1}</a>
      <a class="tb-mail" href="mailto:{EMAIL}">{EMAIL}</a>
      <a class="tb-li" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>
      <a class="tb-cta" href="quote.html">Enquire Now →</a>
    </span>
  </div></div>
  <div class="wrap nav">
    <a href="index.html" class="logo" aria-label="i-Trace home">
      <img class="logo-img" src="assets/signal-2021-02-25-160226_002.jpeg" data-r="{REMOTE}2021/03/signal-2021-02-25-160226_002.jpeg" alt="i-Trace logo" onerror="if(this.dataset.r){{this.src=this.dataset.r;this.dataset.r=''}}else{{var m=document.createElement('span');m.className='logo-mark';this.replaceWith(m)}}">
      <span>i-Trace<small>Analytical Service Expert</small></span>
    </a>
    <nav aria-label="Main">
    <ul class="menu" id="menu">
{menu}
      <li class="m-cta"><a href="quote.html" class="btn">Request a Quote <span class="arr">→</span></a></li>
    </ul>
    </nav>
    <div class="nav-right">
    <a href="quote.html" class="btn">Request a Quote <span class="arr">→</span></a>
    <button class="theme-btn view-btn" id="viewBtn" type="button" aria-label="Switch to compact view" title="Change view">
      <svg class="vb-standard" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="4" width="18" height="7"/><rect x="3" y="13" width="18" height="7"/></svg>
      <svg class="vb-compact" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="4" width="7.5" height="7"/><rect x="13.5" y="4" width="7.5" height="7"/><rect x="3" y="13" width="7.5" height="7"/><rect x="13.5" y="13" width="7.5" height="7"/></svg>
    </button>
    <button class="theme-btn" id="themeBtn" aria-label="Switch to light mode">
      <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
      <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
    </button>
    <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>'''


def footer():
    svc = "".join(f'<li><a href="{sv["file"]}">{sv["title"]}</a></li>' for sv in SERVICES)
    return f'''<footer>
  <div class="wrap">
    <div class="f-grid">
      <div>
        <a href="index.html" class="logo"><span class="logo-mark" aria-hidden="true"></span><span>i-Trace<small>Analytical Service Expert</small></span></a>
        <p>Extractables &amp; leachables, nitrosamine, glass delamination and impurity testing for the pharmaceutical industry.</p>
        <p class="f-addr">Unit No F-7, D-wing, Udyog Bhavan-2, Plot No. K-2, Additional Ambernath Industrial Area, Ambernath (East), Thane – 421506</p>
      </div>
      <div><h5>Quick Links</h5><ul><li><a href="about.html">About Us</a></li><li><a href="services.html">Services</a></li><li><a href="accreditations.html">Accreditations</a></li><li><a href="instruments.html">Instruments</a></li><li><a href="careers.html">Careers</a></li><li><a href="contact.html">Contact Us</a></li></ul></div>
      <div><h5>Services</h5><ul>{svc}</ul></div>
      <div><h5>Get in touch</h5><ul><li><a href="tel:{PHONE1.replace('-', '')}">{PHONE1}</a></li><li><a href="tel:{PHONE2.replace('-', '')}">{PHONE2}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="mailto:sushil@itracepharma.com">sushil@itracepharma.com</a></li><li><a href="quote.html">Request a quote →</a></li></ul></div>
    </div>
    <div class="wordmark" aria-hidden="true">i-TRACE</div>
    <div class="f-bottom mono">
      <span>© <span id="yr"></span> i-Trace Pharmaceuticals Solutions Pvt. Ltd.</span>
      <a href="#page-top" class="to-top">Back to top ↑</a>
    </div>
  </div>
</footer>'''


HEAD_SCRIPT = ("<script>(function(){var t;try{t=localStorage.getItem('itrace-theme')}catch(e){}"
    "if(!t)t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';"
    "document.documentElement.setAttribute('data-theme',t);var v;try{v=localStorage.getItem('itrace-view')}catch(e){}"
    "document.documentElement.setAttribute('data-view',v==='compact'?'compact':'standard')})();"
    "window.imgNext=function(i){var l=(i.dataset.alt||'').split('|').filter(Boolean);if(l.length){i.src=l.shift();i.dataset.alt=l.join('|')}"
    "else{var b=i.closest('.cert-img');if(b){b.classList.add('noimg');b.setAttribute('aria-disabled','true')}i.remove()}};</script>")


def page_hero(crumb, title, lead, bg, subnav, label="In this section"):
    crumbs = '<a href="index.html">Home</a>' + "".join(
        f' <span aria-hidden="true">/</span> ' + (f'<a href="{h}">{t}</a>' if h else f'<span aria-current="page">{t}</span>')
        for t, h in crumb)
    bgimg = (f'<div class="ph-bg" aria-hidden="true"><img src="assets/{bg[0]}" data-r="{REMOTE}{bg[1]}" alt="" '
             "onerror=\"if(this.dataset.r){this.src=this.dataset.r;this.dataset.r=''}else{this.remove()}\"></div>") if bg else ""
    sub = ""
    if subnav:
        links = "".join(f'<a href="{h}"{AC if cur else ""}>{t}</a>' for t, h, cur in subnav)
        sub = f'''<nav class="subnav" aria-label="{label}"><div class="wrap sn-in"><span class="mono sn-label">{label}</span><div class="sn-links">{links}</div></div></nav>'''
    return f'''<section class="page-hero">
  {bgimg}
  <div class="wrap">
    <nav class="crumbs mono" aria-label="Breadcrumb">{crumbs}</nav>
    <h1 class="ph-title">{title}</h1>
    <p class="lead">{lead}</p>
  </div>
</section>
{sub}'''


def fix_links(html):
    """Point old one-page anchors at the right page when the target isn't on this page."""
    targets = {"home": "index.html", "about": "about.html", "services": "services.html",
               "accreditations": "accreditations.html", "instruments": "instruments.html",
               "contact": "contact.html", "quote": "quote.html", "standards": "services.html",
               "process": "services.html"}
    ids = set(re.findall(r'id="([^"]+)"', html))
    def rep(m):
        anchor = m.group(1)
        if anchor in ids or anchor not in targets or anchor == "page-top":
            return m.group(0)
        return f'href="{targets[anchor]}"'
    return re.sub(r'href="#([\w-]+)"', rep, html)


def renumber(html):
    n = [0]
    def f(m):
        n[0] += 1
        return f'<div class="idx"><b>{n[0]:02d}</b>'
    return re.sub(r'<div class="idx"><b>\d\d</b>', f, html)


def asset_ver(path):
    """Short content hash so browsers fetch the new file after every change."""
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]


def render(fname, active, title, desc, body):
    body = renumber(fix_links(body.replace(' style="padding-top:0"', "")))
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#079649">
{HEAD_SCRIPT}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,300..800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/site.css?v={asset_ver('assets/css/site.css')}">
</head>
<body data-page="{active}">
<span id="page-top" aria-hidden="true"></span>
<a href="#main" class="skip">Skip to content</a>

{header(active)}

<main id="main">
{body}
</main>

{footer()}

<script src="assets/js/config.js?v={asset_ver('assets/js/config.js')}" defer></script>
<script src="assets/js/site.js?v={asset_ver('assets/js/site.js')}" defer></script>
</body>
</html>
'''
    (ROOT / fname).write_text(html)
    print("built", fname)


def section(id_, idx_label, heading, intro, inner, cls=""):
    p = f"<p>{intro}</p>" if intro else ""
    c = f' class="{cls}"' if cls else ""
    return f'''<section id="{id_}"{c}>
  <div class="wrap">
    <div class="sec-head rv">
      <div class="idx"><b>00</b> / {idx_label}</div>
      <div><h2>{heading}</h2>{p}</div>
    </div>
{inner}
  </div>
</section>
'''


def plain(id_, inner):
    return f'<section id="{id_}" class="plain-sec">\n  <div class="wrap">\n{inner}\n  </div>\n</section>\n'


def cta_band(title="Ready to start a study?", text="Tell us about your product and packaging, and our team will respond with scope and pricing."):
    return f'''<section class="cta-band">
  <div class="wrap cta-in rv">
    <div><span class="mono tag">Next step</span><h2>{title}</h2><p>{text}</p></div>
    <div class="cta-btns"><a class="btn" href="quote.html">Request a Quote <span class="arr">→</span></a><a class="btn ghost" href="tel:{PHONE1.replace('-', '')}">Call {PHONE1}</a></div>
  </div>
</section>
'''

# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
def svc_card(sv):
    return f'''      <a class="hcard rv" href="{sv["file"]}">
        {sv['img'].strip() if '<svg' in sv['img'] else '<figure class="frame ph">' + sv['img'] + '</figure>'}
        <div class="hc-body"><div class="no"><span>{sv["code"]}</span><span class="core">Explore</span></div><h3>{sv["title"]}</h3><p>{sv["short"]}</p><span class="go">View service →</span></div>
      </a>'''


def build_home():
    cards = "\n".join(svc_card(sv) for sv in SERVICES)
    about_teaser = part("about_left").replace('<div class="rv">', '<div class="rv ov-grid">', 1)
    about_teaser = about_teaser.replace('<div class="facts">', '<a class="go more-link" href="about.html">More about i-Trace →</a>\n        <div class="facts">', 1)
    body = (part("hero") + part("creds") +
            section("what-we-do", "Services", "Six disciplines. <em>One accountable lab.</em>",
                    "Choose a service to see what it involves, why it matters and the guidelines we work to.",
                    f'    <div class="hgrid">\n{cards}\n    </div>') +
            part("stats") +
            section("welcome", "About Us", "Welcome to <em>the laboratory.</em>", "", about_teaser) +
            cta_band())
    render("index.html", "home",
           "i-Trace — Extractables & Leachables, Nitrosamine & Glass Delamination Testing | Mumbai",
           "i-Trace Pharmaceutical Solutions — USFDA-registered, ISO 9001:2015 analytical laboratory in Ambernath (Mumbai region) for extractables & leachables, nitrosamines, glass delamination, elemental and genotoxic impurity analysis.",
           body)


def next_pages(items):
    cards = "".join(
        f'<a class="np-card rv" href="{h}"><span class="mono">Also in this section</span><b>{t}</b><small>{d}</small><span class="arr">→</span></a>'
        for t, h, d in items)
    return f'<section class="next-pages"><div class="wrap"><div class="np-grid">{cards}</div></div></section>\n'


def build_about():
    hero = page_hero([("About Us", None)], "About <em>i-Trace</em>",
                     "Founded on September 26, 2020 by likeminded experts in analytical chemistry, with a team bringing over 30 years of pharmaceutical industry experience.",
                     ("1600x900.jpg", "2022/11/1600x900.jpg"), sector_nav("about", "about.html"), "About Us")
    left = part("about_left").replace('<div class="rv">', '<div class="rv ov-grid">', 1)
    body = (hero +
            section("overview", "Overview", "Welcome to <em>the laboratory.</em>", "", left) +
            section("team", "Our Team", "People <em>you can rely on.</em>", "", part("ourteam")) +
            next_pages([("Vision &amp; Mission", "vision-mission.html", "What drives our work"),
                        ("Founders", "founders.html", "The people behind i-Trace")]))
    render("about.html", "about", "About Us — i-Trace Pharmaceutical Solutions",
           "About i-Trace Pharmaceutical Solutions: founded September 26, 2020 in Ambernath; our team and facility.", body)

    hero = page_hero([("About Us", "about.html"), ("Vision &amp; Mission", None)], "Vision <em>&amp; Mission</em>",
                     "What we aim to be, and how we work for our clients every day.",
                     ("1600x900.jpg", "2022/11/1600x900.jpg"), sector_nav("about", "vision-mission.html"), "About Us")
    body = (hero + plain("mission", part("mv")) +
            next_pages([("About i-Trace", "about.html", "Overview, team and facility"),
                        ("Founders", "founders.html", "The people behind i-Trace")]))
    render("vision-mission.html", "about", "Vision & Mission — i-Trace Pharmaceutical Solutions",
           "i-Trace vision and mission: GxP-compliant analytical services with a global regulatory perspective.", body)

    hero = page_hero([("About Us", "about.html"), ("Founders", None)], "Our <em>founders</em>",
                     "The people behind i-Trace. Select a name to view their LinkedIn profile.",
                     ("lab-slide1.jpg", "revslider/lab-slide1.jpg"), sector_nav("about", "founders.html"), "About Us")
    founders = f'<div class="founders-wrap">{part("founders")}</div>'
    body = (hero + plain("founders", founders) +
            next_pages([("About i-Trace", "about.html", "Overview, team and facility"),
                        ("Vision &amp; Mission", "vision-mission.html", "What drives our work")]))
    render("founders.html", "about", "Founders — i-Trace Pharmaceutical Solutions",
           "Founders of i-Trace Pharmaceutical Solutions: Dr. Atul Nalavade, Dr. Neha Wandare, Mr. Saurabh Chaudhari, Mr. Sushil Davande, Mr. Vivek Nalawade.", body)


def build_services():
    sv_part = part("services")
    # flip-card request buttons become links to the quote form
    for sv in SERVICES:
        sv_part = re.sub(r'<button class="go" data-study="%s">([^<]+)</button>' % re.escape(sv["study"].replace("&", "&amp;")),
                         lambda m, sv=sv: f'<a class="go" href="{sv["quote"]}">{m.group(1)}</a>', sv_part)
    sv_part = sv_part.replace('<h2>Six disciplines. <em>One accountable lab.</em></h2>', '<h2>Choose a service <em>to explore.</em></h2>')
    sv_part = sv_part.replace("every programme is built around the guideline your submission will be judged against.",
                              "every programme is built around the guideline your submission will be judged against. Select a card to flip it, or open the full service page.")
    # add "Full details" link on each card front
    for sv in SERVICES:
        sv_part = sv_part.replace(f'aria-label="More about {re.sub("<[^>]+>", "", sv["title"]).replace("&amp;", "and")}">Learn more <span aria-hidden="true">↻</span></button>',
                                  f'aria-label="More about {re.sub("<[^>]+>", "", sv["title"]).replace("&amp;", "and")}">Learn more <span aria-hidden="true">↻</span></button><a class="go page-link" href="{sv["file"]}">Full page →</a>', 1)
    for sv in SERVICES:
        fig = sv["img"].strip() if "<svg" in sv["img"] else f'<figure class="frame ph">{sv["img"]}</figure>'
        a = sv_part.index(f'<span>{sv["code"]}</span>')
        start = sv_part.rfind('<figure', 0, a)
        art = sv_part.rfind('<article', 0, a)
        if start > art:
            end = sv_part.index('</figure>', start) + len('</figure>')
            sv_part = sv_part[:start] + fig + sv_part[end:]
        else:
            sv_part = sv_part[:a].rsplit('<div class="no">', 1)[0] + fig + '\n            <div class="no">' + sv_part[a:]
    hero = page_hero([("Services", None)], "Our <em>services</em>",
                     "Analytical testing for pharmaceutical packaging and drug products, built around USP, ICH, PQRI, BPOG, ISO and EMEA guidance.",
                     ("lab-slide1.jpg", "revslider/lab-slide1.jpg"), sector_nav("services", "services.html"), "Services")
    body = hero + sv_part + part("standards") + part("band") + part("process") + cta_band()
    render("services.html", "services", "Services — i-Trace Pharmaceutical Solutions",
           "Extractables & leachables, nitrosamines, glass delamination, method development & validation, elemental and genotoxic impurity analysis.", body)


def sd_figure(sv):
    if not sv.get("figure"):
        return ""
    src, remote, cap = sv["figure"]
    return (f'<figure class="sd-fig"><img src="assets/{src}" data-r="{REMOTE}{remote}" alt="{cap}" loading="lazy" '
            "onerror=\"if(this.dataset.r){this.src=this.dataset.r;this.dataset.r=''}else{this.parentNode.remove()}\">"
            f'<figcaption class="mono">{cap}</figcaption></figure>')


def build_service_pages():
    for sv in SERVICES:
        is_svg = "<svg" in sv["img"]
        img = (re.sub(r'^<figure class="frame ph illus" aria-hidden="true">', '<figure class="frame sd-img illus" aria-hidden="true">', sv["img"].strip())
               if is_svg else f'<figure class="frame sd-img">{sv["img"]}</figure>')
        tech = "".join(f'<a class="chip" href="{INST_BY_NAME[t]["file"]}">{t} →</a>' for t in sv["tech"])
        guide = "".join(f'<span class="chip">{g}</span>' for g in sv["guide"])
        others = "".join(f'<a href="{o["file"]}"{AC if o is sv else ""}><span>{o["code"]}</span>{o["title"]}</a>' for o in SERVICES)
        hero = page_hero([("Services", "services.html"), (sv["title"], None)], sv["title"], sv["short"], None,
                         sector_nav("services", sv["file"]), "Services")
        body = hero + f'''<section class="svc-detail">
  <div class="wrap sd-grid">
    <article class="sd-main">
      {img}
      <div class="sd-block rv"><span class="sd-k mono">01 · What it is</span><p>{sv["what"]}</p>{sd_figure(sv)}</div>
      <div class="sd-block rv"><span class="sd-k mono">02 · Why it matters</span><p>{sv["why"]}</p></div>
      <div class="sd-block rv"><span class="sd-k mono">03 · How we test</span><p>{sv["how"]}</p><div class="chips">{tech}</div></div>
      <div class="sd-block rv"><span class="sd-k mono">04 · Key guidance</span><div class="chips">{guide}</div></div>
    </article>
    <aside class="sd-side">
      <div class="side-card side-cta">
        <span class="mono tag">Start a study</span>
        <h3>Request a quote for {sv["title"]}</h3>
        <p>Share your product, packaging and target market. Our business development team will respond with scope and pricing.</p>
        <a class="btn" href="{sv["quote"]}">Request a Quote <span class="arr">→</span></a>
        <a class="btn ghost" href="tel:{PHONE1.replace('-', '')}">Call {PHONE1}</a>
      </div>
      <nav class="side-card side-nav" aria-label="All services"><h4 class="mono">All services</h4>{others}</nav>
    </aside>
  </div>
</section>
''' + part("process") + cta_band()
        render(sv["file"], "services", f"{sv['plain']} — i-Trace Pharmaceutical Solutions",
               re.sub("<[^>]+>|&lt;|&gt;", "", sv["short"]), body)


def build_accreditations():
    acc = part("accreditations")
    acc = acc.replace('<section id="accreditations"', '<section id="certificates"')
    acc = acc.replace('<article class="cert cert-cta rv">', '<article class="cert cert-cta rv" id="copies">')
    hero = page_hero([("Accreditations", None)], "Accreditations &amp; <em>certifications</em>",
                     "Our laboratory operates under recognised national and international quality and regulatory approvals.", None, None)
    body = hero + acc + cta_band("Need our certificates for an audit?", "We can share certificate copies for your supplier qualification and audit files.")
    render("accreditations.html", "accreditations", "Accreditations — i-Trace Pharmaceutical Solutions",
           "i-Trace accreditations: WHO GMP, FDA Maharashtra licence and site approval, USFDA registration (FEI 3018238790), ISO 9001:2015, MSME; NABL in process.", body)


def inst_img(ins, alt):
    src, remote = ins["photo"]
    dr = f' data-r="{REMOTE}{remote}"' if remote else ""
    return (f'<img src="assets/{src}"{dr} alt="{alt}" loading="lazy" '
            "onerror=\"if(this.dataset.r){this.src=this.dataset.r;this.dataset.r=''}else{this.parentNode.remove()}\">")


def inst_thumb(ins):
    if ins["photo"]:
        tag = '<span class="rep-tag">Representative image</span>' if ins["credit"] else ""
        alt = f'Representative {ins["name"]} instrument' if ins["credit"] else ins["name"] + " at i-Trace"
        return f'<span class="inst-thumb">{inst_img(ins, alt)}{tag}</span>'
    return f'<span class="inst-thumb blank" aria-hidden="true"><b>{ins["name"]}</b></span>'


def inst_media(ins):
    if ins["photo"] and ins["credit"]:
        c = ins["credit"]
        return (f'<figure class="inst-media rv"><div class="frame inst-photo">{inst_img(ins, "Representative " + ins["name"] + " instrument")}'
                f'<span class="rep-tag rep-lg">Representative image</span></div>'
                f'<figcaption class="credit mono">Representative {ins["name"]} instrument, not the i-Trace unit. Photo: {c["artist"]}, '
                f'<a href="{c["licurl"]}" target="_blank" rel="noopener license">{c["lic"]}</a>{", " + c["note"] if c.get("note") else ""}, via '
                f'<a href="{c["page"]}" target="_blank" rel="noopener">Wikimedia Commons</a>.</figcaption></figure>')
    if ins["photo"]:
        return (f'<figure class="frame inst-photo rv">{inst_img(ins, ins["model"] + " at the i-Trace laboratory")}'
                f'<figcaption class="cap"><b>●</b> {ins["name"]} · i-Trace laboratory</figcaption></figure>')
    return f'<div class="inst-hero rv"><span class="mono">{ins["cat"]}</span><b>{ins["name"]}</b></div>'


LAB_EXTRA = {"sem-eds": ("photos/sem-lab.jpg", "2021/08/DSC_0125.jpg", "ZEISS EVO 18 control console and column at the i-Trace laboratory")}


def system_block(ins):
    if not ins["model"]:
        return ""
    extra = ""
    if ins["slug"] in LAB_EXTRA:
        src, remote, cap = LAB_EXTRA[ins["slug"]]
        extra = (f'<figure class="sd-fig"><img src="assets/{src}" data-r="{REMOTE}{remote}" alt="{cap}" loading="lazy" '
                 "onerror=\"if(this.dataset.r){this.src=this.dataset.r;this.dataset.r=''}else{this.parentNode.remove()}\">"
                 f'<figcaption class="mono">In the lab · {cap}</figcaption></figure>')
    feats = "".join(f"<li>{f}</li>" for f in ins["features"])
    return (f'<div class="sd-block rv"><span class="sd-k mono">03 · Our system</span>'
            f'<p class="sys-model">{ins["model"]}</p><ul class="feat-list">{feats}</ul>{extra}</div>')


def gallery():
    items = "".join(
        f'<a class="g-item rv" href="{i["file"]}"><figure class="frame">{inst_img(i, i["model"])}'
        f'<figcaption class="cap"><b>●</b> {i["name"]}</figcaption></figure></a>'
        for i in INSTRUMENTS if i["photo"])
    return f'<div class="gallery">{items}</div>'


def build_instruments():
    cards = "".join(
        f'<a class="inst inst-link rv" href="{i["file"]}">{inst_thumb(i)}<span class="mono">{i["cat"]}</span><h4>{i["name"]}</h4>'
        f'<p>{i["model"] or i["full"]}.</p><span class="go">View instrument →</span></a>'
        for i in INSTRUMENTS)
    cards += ('<a class="inst inst-link rv" href="quote.html"><span class="inst-thumb ask" aria-hidden="true"><b>?</b></span><span class="mono">Not sure?</span><h4>Ask us</h4>'
              '<p>Tell us your matrix and target and we will confirm the right technique.</p><span class="go">Request a quote →</span></a>')
    grid = ('    <div class="marquee" aria-hidden="true"><div class="marquee-track" id="mq"></div></div>\n'
            f'    <div class="inst-grid">{cards}</div>')
    rows = ""
    for sv in SERVICES:
        chips = "".join(f'<a class="chip" href="{INST_BY_NAME[t]["file"]}">{t}</a>' for t in sv["tech"])
        rows += f'<tr><th scope="row"><a href="{sv["file"]}">{sv["title"]}</a></th><td>{chips}</td></tr>'
    table = ('<div class="tbl-wrap rv"><table class="tech-tbl"><thead><tr><th scope="col">Service</th>'
             f'<th scope="col">Main techniques</th></tr></thead><tbody>{rows}</tbody></table></div>')
    hero = page_hero([("Instruments", None)], "Our <em>instruments</em>",
                     "Mass spectrometry, elemental analysis, surface analysis, chromatography and spectroscopy for trace-level certainty.",
                     ("lab-slide1.jpg", "revslider/lab-slide1.jpg"), sector_nav("instruments", "instruments.html"), "Instruments")
    body = (hero +
            section("instruments", "Instruments", "Instrumentation <em>for trace-level certainty.</em>",
                    "Select an instrument to see what it does and which studies we use it for.", grid) +
            section("by-service", "By service", "Which technique <em>for which study.</em>", "The main platforms we use for each service.", table) +
            cta_band())
    render("instruments.html", "instruments", "Instruments — i-Trace Pharmaceutical Solutions",
           "LC-MS/MS, GC-MS/MS, ICP-MS, SEM-EDS, HPLC, FTIR and UV instrumentation at i-Trace, Ambernath.", body)

    for ins in INSTRUMENTS:
        used = "".join(
            f'<a class="used-card rv" href="{SVC_BY_SLUG[u]["file"]}"><span class="mono">{SVC_BY_SLUG[u]["code"]}</span>'
            f'<b>{SVC_BY_SLUG[u]["title"]}</b><span class="arr">→</span></a>'
            for u in ins["uses"])
        others = "".join(f'<a href="{o["file"]}"{AC if o is ins else ""}><span>{o["cat"]}</span>{o["name"]}</a>' for o in INSTRUMENTS)
        hero = page_hero([("Instruments", "instruments.html"), (ins["name"], None)], ins["name"], ins["full"] + ".", None,
                         sector_nav("instruments", ins["file"]), "Instruments")
        tel = PHONE1.replace("-", "")
        main = f'''<section class="svc-detail">
  <div class="wrap sd-grid">
    <article class="sd-main">
      {inst_media(ins)}
      <div class="sd-block rv"><span class="sd-k mono">01 · What it does</span><p>{ins["what"]}</p></div>
      <div class="sd-block rv"><span class="sd-k mono">02 · Why it matters</span><p>{ins["why"]}</p></div>
      {system_block(ins)}
      <div class="sd-block rv"><span class="sd-k mono">{"04" if ins["model"] else "03"} · Services that use it</span><div class="used-grid">{used}</div></div>
    </article>
    <aside class="sd-side">
      <div class="side-card side-cta">
        <span class="mono tag">Need this analysis?</span>
        <h3>Tell us your sample and target</h3>
        <p>We will confirm whether {ins["name"]} is the right technique and send you a scoped quote.</p>
        <a class="btn" href="quote.html">Request a Quote <span class="arr">→</span></a>
        <a class="btn ghost" href="tel:{tel}">Call {PHONE1}</a>
      </div>
      <nav class="side-card side-nav" aria-label="All instruments"><h4 class="mono">All instruments</h4>{others}</nav>
    </aside>
  </div>
</section>
'''
        render(ins["file"], "instruments", f"{ins['name']} — i-Trace Pharmaceutical Solutions",
               f"{ins['full']} at i-Trace, Ambernath.", hero + main + cta_band())


def build_careers():
    hero = page_hero([("Careers", None)], "Build your career <em>in analytical science</em>",
                     "Join a GxP-focused analytical laboratory working on studies for regulated markets.",
                     ("photos/pipetting.jpg", "2022/11/pexels-martin-lopez-954583-scaled.jpg"), None)
    why = '''    <div class="why-grid">
      <article class="why rv"><span class="why-n mono">01</span><h3>Advanced instrumentation</h3><p>Work hands-on with LC-MS/MS, GC-MS/MS, ICP-MS, SEM-EDS, HPLC, FTIR and UV.</p></article>
      <article class="why rv"><span class="why-n mono">02</span><h3>Regulated-market work</h3><p>Contribute to studies built around USP, ICH, PQRI, BPOG, ISO and EMEA guidance for client submissions.</p></article>
      <article class="why rv"><span class="why-n mono">03</span><h3>Learn from experience</h3><p>Our team brings over 30 years of pharmaceutical industry experience in analytical research and trace-level analysis.</p></article>
      <article class="why rv"><span class="why-n mono">04</span><h3>Quality culture</h3><p>An ISO 9001:2015 certified, GxP-focused laboratory where impartiality and integrity come first.</p></article>
    </div>'''
    openings = f'''    <div class="open-box rv">
      <div><span class="badge wait">No current openings</span><h3>There are no open positions listed right now.</h3>
      <p>We are always glad to hear from analytical chemists, quality professionals and graduates who share our commitment to quality. Send us your CV and we will keep it on file for future roles.</p></div>
      <a class="btn" href="#apply">Send your CV <span class="arr">→</span></a>
    </div>'''
    form = f'''<section class="quote" id="apply">
  <div class="wrap">
    <div class="sec-head rv">
      <div class="idx"><b>00</b> / Apply</div>
      <div><h2>Send us <em>your CV.</em></h2><p data-db-note="Fill in your details and upload your CV. It goes straight to our team.">Fill in your details and your email app will open a message to {EMAIL}. Please attach your CV before sending.</p></div>
    </div>
    <form class="career-form rv" id="careerForm" novalidate>
      <div class="row">
        <div class="field"><label for="c-name">Full name *</label><input id="c-name" name="name" required autocomplete="name"></div>
        <div class="field"><label for="c-mail">Email *</label><input id="c-mail" name="email" type="email" required autocomplete="email"></div>
      </div>
      <div class="row">
        <div class="field"><label for="c-tel">Phone</label><input id="c-tel" name="phone" type="tel" autocomplete="tel"></div>
        <div class="field"><label for="c-role">Area of interest *</label>
          <select id="c-role" name="role" required><option value="">Select</option><option>Analytical chemistry / laboratory</option><option>Quality assurance</option><option>Business development</option><option>Internship / trainee</option><option>Other</option></select></div>
      </div>
      <div class="row">
        <div class="field"><label for="c-qual">Highest qualification</label><input id="c-qual" name="qualification" placeholder="e.g. M.Sc. Analytical Chemistry"></div>
        <div class="field"><label for="c-exp">Experience (years)</label><input id="c-exp" name="experience" inputmode="decimal" placeholder="e.g. 3"></div>
      </div>
      <div class="field"><label for="c-msg">About you</label><textarea id="c-msg" name="message" placeholder="Instruments you have worked on, key skills, notice period…"></textarea></div>
      <div class="field file-field" data-db-only hidden><label for="c-cv">Your CV (PDF or Word, up to 5 MB)</label><input id="c-cv" name="cv" type="file" accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document"></div>
      <div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>
      <label class="consent"><input type="checkbox" id="c-ok" required> I agree that my submitted data is being collected and stored.</label>
      <button type="submit" class="btn" data-db-label="Submit application">Prepare application email <span class="arr">→</span></button>
      <div class="form-status" role="status" aria-live="polite"></div>
      <p class="form-note" data-db-note="Sent securely to the i-Trace team · Your CV is stored privately">Opens your email client addressed to {EMAIL} · Remember to attach your CV</p>
    </form>
  </div>
</section>
'''
    body = (hero + section("why", "Why join us", "Why work <em>at i-Trace.</em>", "", why) +
            section("openings", "Openings", "Current <em>openings.</em>", "", openings) + form)
    render("careers.html", "careers", "Careers — i-Trace Pharmaceutical Solutions",
           "Careers at i-Trace Pharmaceutical Solutions, Ambernath: send your CV to bd@itracepharma.com.", body)


def build_contact():
    hero = page_hero([("Contact Us", None)], "Talk to <em>the lab</em>",
                     "Call, email or visit us. We're open Monday to Saturday, 09:30 – 18:30 IST.",
                     None, sector_nav("contact", "contact.html"), "Contact Us")
    visit = section("visit", "Visit the lab", "Find <em>us.</em>", "", part("visit"))
    body = (hero + part("contact").replace("Talk to <em>the lab.</em>", "Get in <em>touch.</em>") + visit +
            next_pages([("Request a Quote", "quote.html", "Send us your study details")]))
    render("contact.html", "contact", "Contact Us — i-Trace Pharmaceutical Solutions",
           "Contact i-Trace in Ambernath (East), Thane: +91-9096335375, bd@itracepharma.com.", body)

    hero = page_hero([("Contact Us", "contact.html"), ("Request a Quote", None)], "Request <em>a quote</em>",
                     "Choose a study and tell us about your product and packaging. Our business development team will respond with scope and pricing.",
                     None, sector_nav("contact", "quote.html"), "Contact Us")
    body = hero + part("quote") + next_pages([("Contact details", "contact.html", "Phone, email, hours and map")])
    render("quote.html", "contact", "Request a Quote — i-Trace Pharmaceutical Solutions",
           "Request a quote for extractables & leachables, nitrosamine, glass delamination, method validation, elemental and genotoxic impurity studies.", body)


if __name__ == "__main__":
    build_home(); build_about(); build_services(); build_service_pages()
    build_accreditations(); build_instruments(); build_careers(); build_contact()
