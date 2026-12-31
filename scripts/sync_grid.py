import json, os, re, textwrap
from pathlib import Path
from html import escape
from urllib.request import Request, urlopen

OWNER = "Shashwath-EP"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/tron/projects"
CONFIG = json.loads((ROOT / "config/grid-projects.json").read_text())
def api(path):
    headers = {"Accept":"application/vnd.github+json","User-Agent":"grid-profile"}
    if os.getenv("GH_TOKEN"): headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urlopen(Request("https://api.github.com"+path, headers=headers), timeout=30) as response:
        return json.load(response)
def discover():
    result=[]
    for page in range(1,101):
        batch=api(f"/users/{OWNER}/repos?type=owner&per_page=100&page={page}")
        result.extend(r for r in batch if not r["private"] and r["name"].lower()!=OWNER.lower())
        if len(batch)<100: return result
    raise RuntimeError("Pagination limit reached")
def sector(r):
    if r.get("archived"): return "Archive"
    if not r.get("size"): return "Development Zone"
    return CONFIG.get(r["name"],{}).get("sector","Unclassified Programs")
def card(r,title,group):
    lines=textwrap.wrap(title,26,break_long_words=True)[:3]
    labels="".join(f'<text x="16" y="{146+i*18}" fill="#e0f7ff" font-size="15">{escape(line)}</text>' for i,line in enumerate(lines))
    color="#ff7900" if group=="Development Zone" else "#00dfff"
    shapes={
      "Vision Protocol":'<ellipse cx="160" cy="79" rx="62" ry="38"/><ellipse cx="160" cy="79" rx="42" ry="26"/><circle cx="160" cy="79" r="13"/><path d="M88 79H232M160 35V123"/>',
      "Edge Systems":'<path d="M80 105L96 65L120 48H200L224 65L240 105Z"/><rect x="132" y="82" width="56" height="16"/><path d="M70 65V40H100M220 40H250V65"/>',
      "Data Grid":'<path d="M80 115V45M80 115H245"/><path d="M100 115V85H125V115M145 115V65H170V115M190 115V42H215V115"/>',
      "AI Evaluation Lab":'<rect x="112" y="35" width="96" height="88"/><path d="M124 55l5 5 10 -12M145 55H195M124 78l5 5 10 -12M145 78H195M124 100H195"/>',
      "Neural Architecture":'<path d="M90 50L160 80L230 50M90 110L160 80L230 110M90 50V110M230 50V110"/><circle cx="90" cy="50" r="8"/><circle cx="90" cy="110" r="8"/><circle cx="160" cy="80" r="12"/><circle cx="230" cy="50" r="8"/><circle cx="230" cy="110" r="8"/>',
      "Intelligence Core":'<path d="M80 115V40M80 115H245M95 105L135 88L170 65L230 45"/><circle cx="135" cy="88" r="6"/><circle cx="170" cy="65" r="6"/>'
    }
    shape=shapes.get(group,'<path d="M160 35L215 65V105L160 130L105 105V65Z M105 65L160 90L215 65M160 90V130"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="320" height="220" viewBox="0 0 320 220"><defs><linearGradient id="g"><stop stop-color="#003cff"/><stop offset="1" stop-color="#00fff0"/></linearGradient><pattern id="p" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" stroke="#00bfff" opacity=".12" fill="none"/></pattern></defs><path d="M1 16L16 1H294L319 26V204L304 219H1Z" fill="#081827" stroke="url(#g)"/><rect x="12" y="30" width="296" height="102" fill="url(#p)"/><g stroke="{color}" fill="none" stroke-width="1.5">{shape}<path d="M20 40H300" opacity=".6"><animateTransform attributeName="transform" type="translate" values="0 0;0 85;0 0" dur="5s" repeatCount="indefinite"/></path></g><g font-family="monospace"><text x="16" y="22" fill="{color}" font-size="10">{escape(group.upper())}</text>{labels}<text x="16" y="208" fill="#00bfff" font-size="10">{escape((r.get("language") or "REPOSITORY").upper())}</text></g></svg>'''
def main():
    repos=discover()
    if not repos: raise RuntimeError("Empty inventory; refusing to replace profile")
    OUT.mkdir(parents=True,exist_ok=True)
    sections={}
    for r in sorted(repos,key=lambda r:r["name"].lower()):
        title=CONFIG.get(r["name"],{}).get("title",r["name"].replace("_"," ").replace("-"," "))
        group=sector(r)
        filename=str(r["id"])+".svg"
        (OUT/filename).write_text(card(r,title,group),encoding="utf-8")
        sections.setdefault(group,[]).append((r,title,filename))
    lines=['<p align="center"><img src="assets/tron/header.svg" width="960" alt="The Grid — Shashwath EP"/></p>','','# The Grid // Engineering the Future','','Applied AI, machine learning, computer vision, NLP and data analytics. Open to collaboration. [Contact](mailto:shashwath.ep@gmail.com).','','## System telemetry','',f'**{len(repos)} public project repositories** · [All repositories](https://github.com/{OWNER}?tab=repositories)','','## Recently updated','']
    for r in sorted(repos,key=lambda r:r.get("pushed_at") or "",reverse=True)[:5]:
        lines.append(f'- [{r["name"]}]({r["html_url"]}) — {(r.get("pushed_at") or "No push recorded")[:10]}')
    for group,items in sorted(sections.items()):
        lines.extend(["", "## "+group,""])
        for i in range(0,len(items),2):
            lines.append('<p align="center">')
            for r,title,filename in items[i:i+2]:
                lines.append(f'  <a href="{escape(r["html_url"],quote=True)}"><img src="assets/tron/projects/{filename}" width="48%" alt="{escape(title,quote=True)}"/></a>')
            lines.append("</p>")
        lines.append("")
        for r,title,filename in items:
            desc=" ".join((r.get("description") or "See repository for details.").split())
            lines.append(f'- [{title}]({r["html_url"]}) — {escape(desc)}')
    langs=sorted({r["language"] for r in repos if r.get("language")})
    lines.extend(["","## Technology matrix","",", ".join(langs) or "No primary languages reported.","","<p align=\"center\"><sub>END OF LINE // LEARN / BUILD / ITERATE</sub></p>",""])
    import xml.etree.ElementTree as ET
    for p in OUT.glob("*.svg"): ET.parse(p)
    (ROOT/"README.md").write_text("\n".join(lines),encoding="utf-8")
    keep={str(r["id"])+".svg" for r in repos}
    for p in OUT.glob("*.svg"):
        if p.name not in keep: p.unlink()
if __name__=="__main__": main()
