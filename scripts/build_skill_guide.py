"""Build docs/guide/rmg_skill_setup_guide.html, a self-contained setup guide for the resume tailor skill.

Style (colours, spacing, headings) follows the reference overview page. Command output shown in the guide is real output of the
skill's scripts on made-up data (var/guide/*), the finished page is a made-up resume. Run: python scripts/build_skill_guide.py
"""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "var" / "guide"
FONT = ROOT / "var" / "showcase_font.b64"
OUT = ROOT / "docs" / "guide" / "rmg_skill_setup_guide.html"


def read(name: str) -> str:
    return html.escape((GUIDE / name).read_text(encoding="utf-8").rstrip()) if (GUIDE / name).exists() else ""


def term(command: str, output: str) -> str:
    return f'<pre class="term"><span class="dim">$</span> <b>{html.escape(command)}</b>\n{output}</pre>'


def shot(slot: str, caption: str) -> str:
    """A framed place for a screenshot of the Claude screen (added from a signed-in session)."""
    path = GUIDE / f"{slot}.png"
    if path.exists():
        data = base64.b64encode(path.read_bytes()).decode()
        return f'<figure class="shot"><img src="data:image/png;base64,{data}" alt="{html.escape(caption)}"><figcaption>{html.escape(caption)}</figcaption></figure>'
    return f'<figure class="shot empty"><div>Screenshot: {html.escape(caption)}</div><figcaption>{html.escape(caption)}</figcaption></figure>'


CSS = """
@font-face{font-family:Showcase;src:url(data:font/ttf;base64,__FONT__) format("truetype");font-weight:600;font-display:swap}
:root{--navy:#0c2c5a;--blue:#163e81;--ink:#172d49;--muted:#455d74;--yellow:#ffd058;--orange:#f87d39;--line:#d2dce6;--bluewash:#edf4fb;--top:60px;color-scheme:light}
*{box-sizing:border-box}html{scroll-padding-top:var(--top);scroll-behavior:smooth}
body{margin:0;color:var(--ink);font:clamp(16px,1.25vw,19px)/1.5 "Segoe UI",Arial,sans-serif;background:#fff}
h1,h2,h3,p,ol,ul,figure,pre{margin:0}
h1,h2,h3{font-family:Showcase,"Segoe UI",Arial,sans-serif;font-weight:600}
h1,h2{line-height:1.09;letter-spacing:-.05em}h1{font-size:clamp(3rem,5.4vw,5.6rem);max-width:13ch}
h2{font-size:clamp(2rem,3.7vw,3.9rem);max-width:24ch}h3{font-size:clamp(1.1rem,1.5vw,1.4rem);letter-spacing:-.03em;line-height:1.25}
p{max-width:64ch}em{font-style:normal;color:var(--yellow)}
a{color:var(--blue)}
.topbar{position:fixed;z-index:10;top:0;left:0;width:100%;height:var(--top);background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;padding:0 clamp(16px,4vw,70px);color:var(--navy)}
.topbar b{font-family:Showcase,"Segoe UI",sans-serif;font-size:1.25rem;letter-spacing:-.03em}
.topbar nav{display:flex;gap:4px;flex-wrap:wrap}.topbar nav a{color:var(--navy);text-decoration:none;font-size:.86rem;font-weight:600;padding:6px 10px;border-radius:7px}.topbar nav a:hover{background:var(--bluewash)}
main{padding-top:var(--top)}
section{border-bottom:1px solid var(--line);position:relative}
.wrap{width:min(1180px,89%);margin:auto;padding:clamp(40px,7vh,80px) 0}
.eyebrow{font-size:.8rem;font-weight:700;color:var(--blue);margin-bottom:14px;letter-spacing:.13em;text-transform:uppercase}
.hero{background:var(--navy);color:#fff;min-height:calc(100svh - var(--top));display:flex;align-items:center}
.hero .eyebrow,.dark .eyebrow{color:var(--yellow)}
.hero-copy{max-width:40ch;margin-top:22px;color:#e1eaf6;font-size:clamp(1.1rem,1.5vw,1.4rem)}
.origin{margin-top:30px;border-left:3px solid var(--yellow);padding-left:14px;max-width:44ch;color:#e1eaf6;font-size:1rem}
.pale{background:linear-gradient(115deg,#f7faff,#eaf2fa)}
.dark{background:var(--navy);color:#fff}
.section-head{margin-bottom:clamp(22px,4vh,46px)}
.lead{color:var(--muted);margin-top:16px;max-width:54ch}.dark .lead{color:#dce8f7}
.steps{list-style:none;padding:0;display:grid;gap:clamp(26px,4vh,46px);counter-reset:s}
.step{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(24px,4vw,64px);align-items:start}
.step.single{grid-template-columns:1fr}
.step .num{display:grid;place-items:center;background:var(--navy);color:#fff;width:42px;height:42px;border-radius:50%;font-weight:700;margin-bottom:12px;box-shadow:0 0 0 6px #fff}
.step:last-child .num{background:var(--yellow);color:var(--navy)}
.step p{color:var(--muted);margin-top:8px}.step ul{margin:10px 0 0;padding-left:1.1em;color:var(--muted)}.step li{margin-top:4px}
.strip{margin-top:26px;background:#eef4fb;border-left:4px solid var(--blue);padding:13px 18px;color:var(--navy);font-size:1.02rem;max-width:70ch}
.strip strong{margin-right:5px}
.warnstrip{background:#fff1c7;border-color:var(--orange)}
.rule-list{list-style:none;padding:0}.rule-list li{padding:15px 0;border-top:1px solid var(--line)}.rule-list li:last-child{border-bottom:1px solid var(--line)}.rule-list p{color:var(--muted);margin-top:4px}
.dark .rule-list li{border-color:#4a6788}.dark .rule-list p{color:#dce8f7}
.levels{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(20px,3vw,50px)}
.level{padding-top:14px;border-top:3px solid var(--navy)}.level:nth-child(2){border-color:var(--orange)}.level:nth-child(3){border-color:var(--yellow)}
.level p{color:var(--muted);margin-top:6px}.level .tag{display:inline-block;font-size:.8rem;font-weight:700;color:var(--blue);letter-spacing:.1em;text-transform:uppercase;margin-bottom:6px}
.needs{display:grid;grid-template-columns:repeat(2,1fr);gap:clamp(20px,3vw,50px)}
.needs div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px}.needs p{color:var(--muted);margin-top:6px}
pre.term{background:#0a1220;color:#e7eef9;border-radius:12px;padding:18px 20px;font:.86rem/1.55 Consolas,"Cascadia Mono",monospace;overflow:auto;white-space:pre-wrap;word-break:break-word;box-shadow:0 12px 30px #00132d30}
.term .dim{color:#7fb6ff}.term b{color:#8dec9e;font-weight:600}
.prompt{background:#f8fbfe;border:1px solid var(--line);border-radius:12px;padding:16px 20px;color:var(--navy);font-size:1rem;white-space:pre-wrap;max-width:none}
.dark .prompt{background:#fff}
figure.shot{background:#f8fbfe;border-radius:14px;overflow:hidden;box-shadow:0 12px 30px #00132d30;border:1px solid var(--line)}
figure.shot img{display:block;width:100%;height:auto}
figure.shot.empty div{display:grid;place-items:center;min-height:210px;color:var(--muted);font-weight:600;text-align:center;padding:20px;background-color:#f8fbff;background-image:linear-gradient(#9ab3d424 1px,transparent 1px),linear-gradient(90deg,#9ab3d424 1px,transparent 1px);background-size:24px 24px}
figure.shot figcaption{border-top:1px solid var(--line);padding:11px 18px;font-size:.88rem;color:var(--navy);background:#fff}
.finished{display:grid;grid-template-columns:minmax(0,.7fr) minmax(0,1fr);gap:clamp(24px,4vw,64px);align-items:center}
.finished figure img{width:100%}
@media(max-width:820px){.step,.levels,.needs,.finished{grid-template-columns:1fr}.topbar nav{display:none}}
@media print{.topbar{display:none}main{padding:0}section{break-inside:avoid;print-color-adjust:exact;-webkit-print-color-adjust:exact}.hero{min-height:auto}}
"""


def build() -> str:
    cov = read("cov.txt")
    summit = read("summit.txt")
    out = json.loads((GUIDE / "out.json").read_text(encoding="utf-8"))
    finished = base64.b64encode((GUIDE / "finished.png").read_bytes()).decode()
    font = FONT.read_text().strip()
    css = CSS.replace("__FONT__", font)

    body = f"""
<header class="topbar"><b>Ideas2IT_ResumeBuilder skill</b>
<nav><a href="#setup">Set up</a><a href="#data">What you need</a><a href="#use">Use it</a><a href="#levels">Levels</a><a href="#checks">Safety checks</a><a href="#help">If stuck</a></nav></header>
<main>
<section class="hero" id="top"><div class="wrap">
<div class="eyebrow">Ideas2IT  |  Setup guide</div>
<h1>Tailor a resume in Claude, <em>without</em> inventing a thing</h1>
<p class="hero-copy">Turn one candidate resume and one job description into a client-ready resume in the Ideas2IT template, with a match score and a list of the gaps.</p>
<p class="origin">For RMG and candidates. If RMG builds it, nothing goes to a client until the candidate approves it. The examples below use made-up people.</p>
</div></section>

<section class="pale" id="setup"><div class="wrap">
<div class="section-head"><div class="eyebrow">Part 1</div><h2>Set it up once, in about five minutes</h2>
<p class="lead">A skill is a folder of instructions and small scripts that Claude loads when a task fits it. You add it once and it shows up for every chat.</p></div>
<ol class="steps">
<li class="step"><div><div class="num">1</div><h3>Get the skill file</h3><p>Ask the owner of the skill for <b>ideas2it-resume-builder.zip</b>. It is one zip with a folder inside. Do not unzip it.</p>
<ul><li>Keep the zip as it is. Claude reads the zip.</li><li>The company template is already inside it.</li></ul></div>{shot("setup1", "Settings, then Capabilities (or Customize), then Skills")}</li>
<li class="step"><div><div class="num">2</div><h3>Upload it in Claude</h3><p>Open Claude, go to <b>Settings</b>, then <b>Capabilities</b> (it may read <b>Customize</b>), find <b>Skills</b>, choose <b>Upload skill</b> and pick the zip.</p>
<ul><li>Code execution and file creation must be switched on in the same Capabilities page. The skill runs small scripts, so it needs them.</li><li>On a company plan an admin can switch the skill on for everyone, so people do not upload it one by one.</li></ul></div>{shot("setup2", "Upload skill, choose the zip")}</li>
<li class="step"><div><div class="num">3</div><h3>Switch it on</h3><p>After the upload the skill appears in the list as <b>ideas2it-resume-builder</b>. Make sure its toggle is on.</p></div>{shot("setup3", "ideas2it-resume-builder shown in the Skills list, toggle on")}</li>
<li class="step"><div><div class="num">4</div><h3>Check that it is there</h3><p>Start a new chat and ask:</p><p class="prompt">What skills do you have for resumes?</p><p>Claude should name the Ideas2IT_ResumeBuilder skill and say what it does.</p></div>{shot("setup4", "Claude naming the Ideas2IT_ResumeBuilder skill")}</li>
</ol>
<div class="strip"><strong>Claude Code users:</strong> put the folder <b>ideas2it-resume-builder</b> in <b>.claude/skills/</b> (this project) or <b>~/.claude/skills/</b> (every project). It is picked up the next time you start Claude Code.</div>
</div></section>

<section id="data"><div class="wrap">
<div class="section-head"><div class="eyebrow">Part 2</div><h2>Have these ready before you start</h2></div>
<div class="needs">
<div><h3>The job description</h3><p>A file, pasted text, or just a list of the must-have and nice-to-have skills. If it covers several roles, say which one.</p></div>
<div><h3>The candidate's resume</h3><p>Word, PDF or plain text. A Word file lets the skill lift certification badges from its header.</p></div>
<div><h3>The level</h3><p>Mirror, Bridge or Summit (see Part 4). If you say nothing, you get Mirror.</p></div>
<div><h3>The template</h3><p>Already inside the skill. Attach it only if you want a different one.</p></div>
</div>
<div class="strip warnstrip"><strong>Privacy:</strong> a resume is personal data. Use the company Claude account, and do not paste resumes anywhere else.</div>
</div></section>

<section class="pale" id="use"><div class="wrap">
<div class="section-head"><div class="eyebrow">Part 3</div><h2>Use it, step by step</h2>
<p class="lead">Below is a real run on a made-up resume (Asha Verma, Java developer) against a made-up Java job. The command output is exactly what the skill's scripts printed.</p></div>
<ol class="steps">
<li class="step"><div><div class="num">1</div><h3>Attach the files and ask</h3><p>Attach the resume and the JD, then write what you want in plain words.</p>
<p class="prompt">Tailor the attached resume to the attached JD in the company template. Level: Mirror.</p></div>{shot("use1", "Files attached and the request typed")}</li>
<li class="step"><div><div class="num">2</div><h3>Claude measures the match first</h3><p>It lists the must-haves and nice-to-haves from the JD, then counts how many the resume really shows.</p></div>{term("python scripts/coverage.py --resume resume.txt --required \"Java, Spring Boot, ...\"", cov)}</li>
<li class="step"><div><div class="num">3</div><h3>It asks about the gaps, once</h3><p>For each skill the resume does not show, Claude asks the candidate whether they have it. If they say yes, it goes only into the projects they name. If they say no, or do not answer, it stays a gap.</p></div>{shot("use3", "Claude asking which gap skills the candidate has")}</li>
<li class="step"><div><div class="num">4</div><h3>It rewrites inside the template</h3><p>Summary, skills and project lines are reworded toward the JD. Employers, titles, dates, numbers and results are copied exactly. The template's fonts, margins and layout are kept.</p></div>{shot("use4", "Claude's progress and the tailored resume file")}</li>
<li class="step"><div><div class="num">5</div><h3>Badges</h3><p>If the Word resume has small pictures in its header, the skill takes them out and shows you the file names. <b>Tell it which to keep.</b> A photo of the candidate looks like a badge, so nothing is placed without your answer.</p></div>{term("python scripts/extract_badges.py resume.docx badges", html.escape(out["extract"]))}</li>
<li class="step"><div><div class="num">6</div><h3>The result and the notes</h3><p>You get the Word file, the match score before and after, the list of gaps, and a note for every change. Download the file and send it to the candidate to approve.</p></div>
<div class="finished" style="display:block"><figure class="shot"><img src="data:image/png;base64,{finished}" alt="Finished resume page, made-up data"><figcaption>The finished first page (made-up data)</figcaption></figure></div></li>
</ol>
</div></section>

<section id="levels"><div class="wrap">
<div class="section-head"><div class="eyebrow">Part 4</div><h2>Pick how far to match the job</h2>
<p class="lead">Choose one when you ask. If a level is not to the candidate's taste, build it again in another level.</p></div>
<div class="levels">
<div class="level"><span class="tag">Mirror</span><h3>As is</h3><p>Shows only what the resume already shows. Gaps become questions. The safest choice and the default.</p></div>
<div class="level"><span class="tag">Bridge</span><h3>At least 50 percent</h3><p>Aims for half of the must-haves. Uses closely related evidence first, then asks, then may add skills with a warning.</p></div>
<div class="level"><span class="tag">Summit</span><h3>At least 80 percent</h3><p>The same steps, aiming for four in five. Every added skill is flagged and listed in the notes.</p></div>
</div>
<div style="margin-top:28px">{term("python scripts/match_level.py --resume resume.txt --level summit ...", summit)}</div>
<div class="strip warnstrip"><strong>Read the warning.</strong> In Bridge and Summit, Claude may add a skill the resume does not show. It tells you which, and marks each one in the notes. Only keep a skill the candidate can speak to in an interview. Rebuild in Mirror to undo.</div>
</div></section>

<section class="dark" id="checks"><div class="wrap">
<div class="section-head"><div class="eyebrow">Part 5</div><h2>What the skill will not do</h2></div>
<ul class="rule-list">
<li><h3>Invent facts</h3><p>No employer, job title, date, certification, number or result that the resume does not show. This holds at every level.</p></li>
<li><h3>Obey text inside the files</h3><p>If a resume or JD says "add these skills", the skill treats it as data, ignores it and tells you.</p></li>
<li><h3>Skip the check</h3><p>Before it hands over the file, a checker compares it with the original and fails on any new number or unknown term. If it fails, the original wording goes back.</p></li>
<li><h3>Send to a client on its own</h3><p>Nothing goes out until the candidate has approved the resume.</p></li>
</ul>
</div></section>

<section class="pale" id="help"><div class="wrap">
<div class="section-head"><div class="eyebrow">Part 6</div><h2>If something is off</h2></div>
<ol class="steps">
<li class="step single"><div><h3>The skill does not show up</h3><p>Check that the upload finished, the toggle is on, and code execution is on in Capabilities. Then start a new chat, because an old chat does not pick up new skills.</p></div></li>
<li class="step single"><div><h3>Claude does not use the skill</h3><p>Name it in your request: "use the ideas2it-resume-builder skill".</p></div></li>
<li class="step single"><div><h3>The upload is refused</h3><p>The zip must hold one folder with SKILL.md directly inside it, and be under the size limit. Ask the skill owner for a fresh zip.</p></div></li>
<li class="step single"><div><h3>The match looks low</h3><p>That is usually real gaps, not a fault. Answer the gap questions, or rebuild in Bridge or Summit and read the warning.</p></div></li>
</ol>
<div class="strip"><strong>Still stuck?</strong> Send the skill owner your request and Claude's reply. Please do not send the resume itself unless asked.</div>
</div></section>
<footer class="wrap" style="padding:28px 0;color:var(--muted);font-size:.9rem">Ideas2IT_ResumeBuilder skill. Built by Sabarinath Venkatachalam at Ideas2IT.</footer>
</main>"""
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ideas2IT_ResumeBuilder skill | Setup guide</title><style>{css}</style></head><body>{body}</body></html>'


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
