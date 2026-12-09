"""Build the setup guide for the Ideas2IT_ResumeBuilder skill: a slide-by-slide page (right arrow = next slide).

    python scripts/build_skill_guide.py [shots_folder]    default: var/shots/renamed (S1.png ... S9.png, in order)

Writes var/guide/ideas2it_resume_builder_setup_guide.html. It is not kept in git: the screenshots show a client JD.
Look and behaviour follow the reference overview page (Showcase font, navy and yellow, top bar, footer with arrows and progress,
contents, speaker notes, full screen). The font and the Ideas2IT logo come from that reference file; they are read from
var/showcase_font.b64 and var/brand_i.txt (extracted once from the reference).
"""
from __future__ import annotations

import base64
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "var" / "guide" / "ideas2it_resume_builder_setup_guide.html"
FONT = ROOT / "var" / "showcase_font.b64"
LOGO = ROOT / "var" / "brand_i.txt"

CSS = """
@font-face{font-family:Showcase;src:url(data:font/ttf;base64,__FONT__) format("truetype");font-weight:600;font-display:swap}
:root{--navy:#0c2c5a;--blue:#163e81;--ink:#172d49;--muted:#455d74;--yellow:#ffd058;--orange:#f87d39;--line:#d2dce6;--bluewash:#edf4fb;--top:66px;--foot:56px;color-scheme:light}
*{box-sizing:border-box}html{scroll-padding-top:var(--top)}
body{margin:0;color:var(--ink);font:clamp(16px,1.3vw,20px)/1.48 "Segoe UI",Arial,sans-serif;background:white}
button,a{font:inherit}button{cursor:pointer}
button:focus-visible,a:focus-visible{outline:3px solid #bd5a11;outline-offset:4px}
h1,h2,h3,p,ol,ul,figure{margin:0}
h1,h2,h3,.display{font-family:Showcase,"Segoe UI",Arial,sans-serif;font-weight:600}
h1,h2{line-height:1.09;letter-spacing:-.057em}
h1{font-size:clamp(3rem,5.4vw,5.8rem)}
h2{font-size:clamp(1.9rem,3.2vw,3.6rem);max-width:23ch}
h3{font-size:clamp(1.15rem,1.7vw,1.55rem);letter-spacing:-.035em;line-height:1.23}
p{max-width:62ch}em{font-style:normal;color:var(--yellow)}
.topbar,.foot{position:fixed;z-index:10;left:0;width:100%;background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 clamp(16px,4vw,70px);color:var(--navy)}
.topbar{top:0;height:var(--top);border-bottom:1px solid var(--line)}
.brands,.controls,.foot-title,.pagebuttons{display:flex;align-items:center}
.brands{gap:17px}.brand-i{height:40px;width:auto}.brand-s{font-family:Showcase,"Segoe UI",sans-serif;font-size:1.25rem;letter-spacing:-.03em}
.brand-rule{height:25px;width:1px;background:var(--line)}
.controls{gap:8px}
.action,.pagebtn,.close{display:inline-flex;align-items:center;justify-content:center;gap:7px;min-height:38px;border:1px solid transparent;background:white;color:var(--navy);border-radius:7px;font-size:.88rem;font-weight:600;padding:5px 10px}
.action:hover,.pagebtn:hover:enabled,.close:hover{background:var(--bluewash)}
.action:last-child,.pagebtn{border-color:var(--line)}
.icon{display:block;width:1.15em;height:1.15em;fill:none;stroke:currentColor;stroke-width:1.65;stroke-linecap:round;stroke-linejoin:round;flex:none}
.foot{bottom:0;height:var(--foot);border-top:1px solid var(--line);font-size:.94rem}
.foot-title{gap:14px;font-weight:600}.count{color:var(--muted);font-variant-numeric:tabular-nums;font-weight:400}
.pagebuttons{gap:6px}.pagebtn{width:40px;padding:0}.pagebtn:disabled{opacity:.29;cursor:default}
.progress{position:absolute;left:0;top:-2px;height:3px;background:var(--orange);width:5%;transition:width .3s ease}
main{padding:var(--top) 0 var(--foot)}
section{min-height:calc(100svh - var(--top) - var(--foot));display:flex;align-items:center;position:relative;border-bottom:1px solid var(--line)}
.wrap{width:min(1560px,94%);margin:auto;padding:clamp(24px,4vh,56px) 0}
.eyebrow{font-size:.83rem;font-weight:700;color:var(--blue);margin-bottom:15px;letter-spacing:.13em;text-transform:uppercase}
.hero{background:var(--navy);color:white;isolation:isolate;overflow:hidden;border:0}
.hero:before{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(ellipse at 78% 40%,#1b4f94 0%,#12376c 38%,#0c2c5a 72%)}
.hero .eyebrow,.dark .eyebrow{color:var(--yellow)}
.hero h1{max-width:13ch}
.hero-copy{max-width:38ch;margin-top:23px;color:#e1eaf6;font-size:clamp(1.1rem,1.6vw,1.48rem)}
.hero .origin{display:block;margin-top:34px;border-left:3px solid var(--yellow);padding-left:14px;max-width:44ch;font-size:1rem;color:#e1eaf6}
.pale{background:linear-gradient(115deg,#f7faff,#eaf2fa)}
.dark{background:var(--navy);color:white}
.split{display:grid;grid-template-columns:minmax(0,.58fr) minmax(0,1.42fr);gap:clamp(24px,3.4vw,56px);align-items:center}
.lead{color:var(--muted);margin-top:18px;max-width:46ch}
.dark .lead{color:#dce8f7}
.stepnum{display:inline-grid;place-items:center;background:var(--navy);color:#fff;width:46px;height:46px;border-radius:50%;font-weight:700;margin-bottom:16px}
.stepnum.last{background:var(--yellow);color:var(--navy)}
.bullets{list-style:none;padding:0;margin-top:18px;display:grid;gap:10px}
.bullets li{padding-left:16px;border-left:3px solid var(--yellow);color:var(--muted)}
.strip{margin-top:26px;background:#eef4fb;border-left:4px solid var(--blue);padding:13px 18px;color:var(--navy);font-size:1.02rem;max-width:62ch}
.strip strong{margin-right:5px}
.warnstrip{background:#fff1c7;border-color:var(--orange)}
.draft{background:#f8fbfe;color:var(--navy);border-radius:14px;overflow:hidden;box-shadow:0 12px 30px #00132d30;border:1px solid var(--line)}
.draft-head{padding:12px 20px;font-size:.9rem;font-weight:600;border-bottom:1px solid var(--line);background:#fff}
.draft img{display:block;width:100%;height:auto;max-height:calc(100svh - var(--top) - var(--foot) - 130px);object-fit:contain;cursor:zoom-in;image-rendering:auto;background-color:#f8fbff;background-image:linear-gradient(#9ab3d424 1px,transparent 1px),linear-gradient(90deg,#9ab3d424 1px,transparent 1px);background-size:24px 24px}
.section-head{margin-bottom:clamp(22px,4vh,46px)}
.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:clamp(16px,2.4vw,34px)}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px 22px}
.card p{color:var(--muted);margin-top:6px}
.levels{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(20px,4vw,60px)}
.level{padding-top:15px;border-top:3px solid var(--navy)}
.level:nth-child(2){border-color:var(--orange)}.level:nth-child(3){border-color:var(--yellow)}
.level p{color:var(--muted);margin-top:6px}
.tag{display:inline-block;font-size:.8rem;font-weight:700;color:var(--blue);letter-spacing:.1em;text-transform:uppercase;margin-bottom:6px}
.roles{display:grid;grid-template-columns:repeat(2,1fr);gap:28px 40px}
.role{padding-top:13px;border-top:1px solid #647e9e}
.role h3{color:white}.role p{color:#deebf6;margin-top:5px}
.light-roles .role{border-color:var(--line)}.light-roles .role h3{color:var(--ink)}.light-roles .role p{color:var(--muted)}
.closing-question{margin-top:30px;color:var(--blue);font-weight:600;max-width:55ch;font-size:clamp(1.1rem,1.6vw,1.45rem)}
dialog{color:var(--ink);border:1px solid var(--line);border-radius:16px;background:white;padding:24px;width:min(540px,calc(100vw - 32px));max-height:80svh;box-shadow:0 20px 80px #001d4066}
#zoom-dialog{width:min(96vw,2000px);max-height:94svh;padding:10px;overflow:auto}#zoom-dialog img{display:block;max-width:none;width:auto;height:auto}
dialog::backdrop{background:#071a36a8}
.dialoghead{display:flex;align-items:center;justify-content:space-between;margin-bottom:15px;gap:12px}
.dialoghead h2{font-size:1.55rem;letter-spacing:-.035em}
.close{border-color:var(--line);width:38px;padding:0}
.menu{list-style:none;padding:0}
.menu a{display:block;color:var(--navy);padding:8px 10px;font-size:1rem;text-decoration:none;border-top:1px solid var(--line)}
.menu a:hover,.menu a[aria-current]{background:var(--bluewash)}
#notes-text{font-size:1.13rem}.note-title{font-size:.86rem;font-weight:600;color:var(--blue);margin-bottom:8px}
@keyframes appear{from{opacity:.25;transform:translateY(10px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:no-preference){.enter .wrap{animation:appear .48s ease-out both}}
@media(max-width:820px){.split{grid-template-columns:1fr}.levels,.cards,.roles{grid-template-columns:1fr}}
@media(max-width:650px){:root{--top:58px;--foot:52px}.action span{display:none}.action{width:36px;padding:0}.topbar,.foot{padding-inline:14px}}
@media print{@page{size:landscape;margin:10mm}.topbar,.foot,dialog{display:none!important}main{padding:0}section{min-height:170mm;break-after:page;break-inside:avoid;print-color-adjust:exact;-webkit-print-color-adjust:exact}}
"""

ICONS = """<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" aria-hidden="true" style="position:absolute"><defs>
<symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></symbol>
<symbol id="i-notes" viewBox="0 0 24 24"><path d="M5 3h14v13l-5 5H5zM14 21v-5h5M8 7h8m-8 4h6"/></symbol>
<symbol id="i-expand" viewBox="0 0 24 24"><path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/></symbol>
<symbol id="i-left" viewBox="0 0 24 24"><path d="m14 5-7 7 7 7"/></symbol>
<symbol id="i-right" viewBox="0 0 24 24"><path d="m10 5 7 7-7 7"/></symbol>
<symbol id="i-x" viewBox="0 0 24 24"><path d="m6 6 12 12M18 6 6 18"/></symbol></defs></svg>"""

SCRIPT = """
const sections=[...document.querySelectorAll('main section')];
const menu=document.querySelector('#contents-dialog'),noteDialog=document.querySelector('#notes-dialog');
const links=[...menu.querySelectorAll('a')],previous=document.querySelector('#previous'),next=document.querySelector('#next'),fs=document.querySelector('#fullscreen');
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let active=-1,scheduled=false;
function update(){
  scheduled=false;
  const top=parseInt(getComputedStyle(document.documentElement).getPropertyValue('--top'))+40;
  let index=0;
  sections.forEach((s,i)=>{if(s.getBoundingClientRect().top<=top)index=i;});
  if(Math.ceil(scrollY+innerHeight)>=document.documentElement.scrollHeight-2)index=sections.length-1;
  if(index===active)return;
  active=index;
  sections[index].classList.add('enter');
  document.querySelector('#counter').textContent=(index+1)+' / '+sections.length;
  document.querySelector('#chapter').textContent=sections[index].dataset.title;
  document.querySelector('.progress').style.width=(index+1)/sections.length*100+'%';
  previous.disabled=index===0;next.disabled=index===sections.length-1;
  links.forEach((l,i)=>{if(index===i)l.setAttribute('aria-current','location');else l.removeAttribute('aria-current');});
}
function observeScroll(){if(!scheduled){scheduled=true;requestAnimationFrame(update);}}
function go(i){sections[Math.max(0,Math.min(sections.length-1,i))].scrollIntoView({behavior:reduced.matches?'instant':'smooth',block:'start'});}
function showNotes(){document.querySelector('#note-title').textContent=sections[active].dataset.title;document.querySelector('#notes-text').textContent=sections[active].dataset.notes;noteDialog.showModal();}
document.querySelector('#contents').addEventListener('click',()=>menu.showModal());
document.querySelector('#notes').addEventListener('click',showNotes);
document.querySelectorAll('dialog').forEach(d=>{
  d.querySelector('button')?.addEventListener('click',()=>d.close());
  d.addEventListener('click',e=>{if(e.target===d){const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();}});
});
links.forEach((l,i)=>l.addEventListener('click',e=>{e.preventDefault();menu.close();go(i);}));
previous.addEventListener('click',()=>go(active-1));
next.addEventListener('click',()=>go(active+1));
async function fullscreen(){try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}catch{fs.hidden=true;}}
fs.addEventListener('click',fullscreen);
if(!document.fullscreenEnabled)fs.hidden=true;
document.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||document.querySelector('dialog[open]'))return;
  if(e.key==='ArrowRight'||e.key==='PageDown'||e.key===' '){e.preventDefault();go(active+1);}
  if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();go(active-1);}
  if(e.key==='Home'){e.preventDefault();go(0);}
  if(e.key==='End'){e.preventDefault();go(sections.length-1);}
  if(e.key.toLowerCase()==='n'){e.preventDefault();showNotes();}
});
addEventListener('scroll',observeScroll,{passive:true});addEventListener('resize',observeScroll);
document.querySelectorAll('.draft img').forEach(img=>img.addEventListener('click',()=>{const z=document.querySelector('#zoom-dialog');z.querySelector('img').src=img.src;z.showModal();z.scrollTop=0;z.scrollLeft=0;}));
const zoom=document.querySelector('#zoom-dialog');zoom.addEventListener('click',()=>zoom.close());
update();
"""


def image(shots: Path, name: str) -> str:
    return "data:image/png;base64," + base64.b64encode((shots / f"{name}.png").read_bytes()).decode()


def slide(sid: str, title: str, notes: str, body: str, klass: str = "") -> tuple[str, str, str]:
    markup = (f'<section id="{sid}" class="{klass}" data-title="{html.escape(title)}" data-notes="{html.escape(notes)}">'
              f'<div class="wrap">{body}</div></section>')
    return sid, title, markup


def step_slide(shots: Path, sid: str, shot: str, number: int, title: str, text: str, points: list[str], caption: str,
               notes: str, last: bool = False, part: str = ""):
    bullets = "".join(f"<li>{p}</li>" for p in points)
    listing = f"<ul class=bullets>{bullets}</ul>" if points else ""
    body = (f'<div class="split"><div><div class="eyebrow">{part}</div><div class="stepnum{" last" if last else ""}">{number}</div>'
            f'<h2>{title}</h2><p class="lead">{text}</p>{listing}</div>'
            f'<figure class="draft"><div class="draft-head">{html.escape(caption)} <span style="font-weight:400;color:#455d74">(click to enlarge)</span></div>'
            f'<img src="{image(shots, shot)}" alt="{html.escape(caption)}"></figure></div>')
    return slide(sid, title, notes, body, "pale" if number % 2 else "")


def build(shots: Path) -> str:
    font = FONT.read_text().strip()
    logo = LOGO.read_text().strip()
    css = CSS.replace("__FONT__", font)
    s = []

    s.append(slide("start", "Ideas2IT_ResumeBuilder",
        "This guide shows how to set up the Ideas2IT Resume Builder skill in Claude, and how to use it. Press the right arrow to go to the next slide.",
        '<div class="eyebrow">Ideas2IT | Setup guide</div><h1>Tailor a resume in Claude, <em>without</em> inventing a thing</h1>'
        '<p class="hero-copy">Turn one candidate resume and one job description into a client-ready resume in the Ideas2IT template, with a match score and the gaps listed.</p>'
        '<p class="origin">For RMG and candidates. Nothing goes to a client until the candidate approves it. Press the right arrow to move through the slides. Built by Sabarinath Venkatachalam.</p>',
        "hero"))

    part1 = "Part 1 | Set it up once"
    s.append(step_slide(shots, "setup-1", "S1", 1, "Open Plugins, then Add",
        "Ask the skill owner for <b>ideas2it-resume-builder.zip</b> and keep it zipped. In Claude, open <b>Plugins</b>, click <b>Add</b> at the top right, then choose <b>Upload plugin</b>.",
        ["The company template is already inside the zip."], "Plugins, then Add, then Upload plugin",
        "In Claude, open Plugins, choose Add, then Upload plugin.", part=part1))
    s.append(step_slide(shots, "setup-2", "S2", 2, "Choose the zip and upload",
        "Pick <b>ideas2it-resume-builder.zip</b>. Claude previews the skill's name and what it does. Click <b>Upload</b>.",
        ["Only upload plugins you trust. This one only adds instructions for Claude."], "Choose the zip, check the preview, click Upload",
        "Pick the ideas2it resume builder zip and click Upload.", part=part1))
    s.append(step_slide(shots, "setup-3", "S3", 3, "Check that it is added",
        "The skill now shows as <b>Added</b>, with its description and the file it reads. Click <b>Try in chat</b> to start.",
        ['"Developer: You" means the account that uploaded it.'], "The skill is added and listed under Skills",
        "The skill is added. It only adds instructions for Claude.", last=True, part=part1))

    s.append(slide("ready", "Have these ready",
        "Before you start, have the job description, the candidate's resume, and a level in mind. The template is already inside the skill.",
        '<div class="section-head"><div class="eyebrow">Part 2 | Before you start</div><h2>Have these ready</h2></div>'
        '<div class="cards"><div class="card"><h3>The job description</h3><p>A file, pasted text, or a list of must-have and nice-to-have skills. If it covers several roles, Claude asks which one.</p></div>'
        '<div class="card"><h3>The candidate\'s resume</h3><p>Word, PDF or plain text. A Word file lets the skill lift certification badges from its header.</p></div>'
        '<div class="card"><h3>The level</h3><p>Mirror, Bridge or Summit. Claude asks you first, as a choice.</p></div>'
        '<div class="card"><h3>The template</h3><p>Already inside the skill. Attach a different one only if you want to.</p></div></div>'
        '<div class="strip warnstrip"><strong>Privacy:</strong> a resume is personal data. Use the company Claude account and do not paste resumes anywhere else.</div>',
        "pale"))

    part3 = "Part 3 | Use it"
    s.append(step_slide(shots, "use-1", "S4", 1, "Start with the skill name",
        "In a new chat, type <b>/ideas2it-resume-builder</b> and say what you want, for example: tailor my resume to a job description.",
        [], "A new chat starting with /ideas2it-resume-builder",
        "To use it, start a chat with slash ideas2it resume builder, and say what you want.", part=part3))
    s.append(step_slide(shots, "use-2", "S5", 2, "Pick the match level",
        "Claude always asks this first. Choose <b>Mirror</b>, <b>Bridge</b> or <b>Summit</b>. Mirror is recommended. You click; you do not type.",
        [], "Claude asks which match level to use",
        "Claude first asks for the match level. Pick Mirror, Bridge or Summit. No typing.", part=part3))
    s.append(step_slide(shots, "use-3", "S6", 3, "Attach the JD and the resume",
        "Attach the job description (PDF, Word or text) and the candidate's resume. Word is best, because the header badges can be lifted.",
        [], "The JD and the resume attached",
        "Then attach the job description and the candidate's resume.", part=part3))
    s.append(step_slide(shots, "use-4", "S7", 4, "Tick the skills you really have",
        "Claude lists what the resume already shows, then asks about the gaps as tick boxes. Tick only skills you have really worked with, or choose Skip.",
        ["Nothing is added without your answer."], "Tick the gap skills you really have; the draft appears on the right",
        "It shows what the resume already has, and asks which missing skills you really have. Just tick them.", part=part3))
    s.append(step_slide(shots, "use-5", "S8", 5, "Pick the project for each skill",
        "For each skill you ticked, choose the project where you used it, or all relevant projects.",
        [], "Choose the project for each confirmed skill",
        "Then pick the project each skill belongs to.", part=part3))
    s.append(step_slide(shots, "use-6", "S9", 6, "Review the result and the notes",
        "You get the tailored Word resume in the company template, where each confirmed skill was placed, and the gaps that remain. Read every line, then send it to the candidate to approve.",
        ["To change the level, ask Claude to rebuild."], "The tailored resume, the notes and the remaining gaps",
        "You get the tailored Word resume, the gaps, and a note of every change. Read every line, then send it to the candidate to approve.", last=True, part=part3))

    s.append(slide("levels", "The three levels",
        "Mirror shows only what the resume shows. Bridge aims for at least fifty percent of the must-haves, Summit for at least eighty. Added skills are always warned and noted.",
        '<div class="section-head"><div class="eyebrow">Part 4 | Levels</div><h2>Pick how far to match the job</h2><p class="lead">Not happy with a level? Build it again in another one.</p></div>'
        '<div class="levels"><div class="level"><span class="tag">Mirror</span><h3>As is</h3><p>Shows only what the resume already shows. Gaps become questions. The safest choice.</p></div>'
        '<div class="level"><span class="tag">Bridge</span><h3>At least 50 percent</h3><p>Uses closely related evidence first, then asks, then may add skills, with a warning.</p></div>'
        '<div class="level"><span class="tag">Summit</span><h3>At least 80 percent</h3><p>The same steps, aiming for four in five. Every added skill is flagged and listed in the notes.</p></div></div>'
        '<div class="strip warnstrip"><strong>Read the warning.</strong> Only keep a skill the candidate can speak to in an interview. Rebuild in Mirror to undo.</div>'))

    s.append(slide("never", "What it will not do",
        "It never invents facts, ignores instructions hidden in the files, checks its own work, and never sends anything to a client by itself.",
        '<div class="section-head"><div class="eyebrow">Part 5 | Safety</div><h2>What the skill will not do</h2></div>'
        '<div class="roles"><div class="role"><h3>Invent facts</h3><p>No employer, title, date, certification, number or result that the resume does not show.</p></div>'
        '<div class="role"><h3>Obey text inside the files</h3><p>If a resume or JD says "add these skills", it is treated as data and ignored.</p></div>'
        '<div class="role"><h3>Skip the check</h3><p>A checker compares the result with the original and fails on any new number or unknown term.</p></div>'
        '<div class="role"><h3>Send to a client on its own</h3><p>Nothing goes out until the candidate has approved the resume.</p></div></div>', "dark"))

    s.append(slide("help", "If something is off",
        "If the skill does not appear, check the upload and start a new chat. Name the skill in your request. A low match is usually real gaps.",
        '<div class="section-head"><div class="eyebrow">Part 6 | Help</div><h2>If something is off</h2></div>'
        '<div class="roles light-roles"><div class="role"><h3>It does not show up</h3><p>Check the upload finished and it says Added. Then start a new chat: an old chat does not pick up new skills.</p></div>'
        '<div class="role"><h3>Claude does not use it</h3><p>Start the message with /ideas2it-resume-builder.</p></div>'
        '<div class="role"><h3>The upload is refused</h3><p>The zip must hold one folder with SKILL.md inside it. Ask the skill owner for a fresh zip.</p></div>'
        '<div class="role"><h3>The match looks low</h3><p>Usually real gaps. Tick what you have, or rebuild at Bridge or Summit and read the warning.</p></div></div>'
        '<p class="closing-question">Still stuck? Send the skill owner your request and Claude\'s reply, not the resume.</p>'))

    contents = "".join(f'<li><a href="#{sid}">{i}. {html.escape(title)}</a></li>' for i, (sid, title, _) in enumerate(s, start=1))
    sections = "".join(markup for _, _, markup in s)

    def icon(name: str) -> str:
        return f'<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><use href="#i-{name}"/></svg>'

    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>Ideas2IT_ResumeBuilder | Setup guide</title><style>{css}</style></head><body>{ICONS}"
            f'<header class="topbar"><div class="brands"><img class="brand-i" alt="Ideas2IT" src="{logo}"><i class="brand-rule" aria-hidden="true"></i>'
            f'<span class="brand-s">Resume Builder</span></div><div class="controls">'
            f'<button type="button" class="action" id="contents" aria-label="Contents" title="Contents">{icon("menu")}<span>Contents</span></button>'
            f'<button type="button" class="action" id="notes" aria-label="Speaker notes" title="Speaker notes (N)">{icon("notes")}<span>Speaker notes</span></button>'
            f'<button type="button" class="action" id="fullscreen" aria-label="Full screen" title="Full screen">{icon("expand")}<span>Full screen</span></button></div></header>'
            f"<main>{sections}</main>"
            f'<footer class="foot"><span class="progress" aria-hidden="true"></span><div class="foot-title"><span class="count" id="counter">1 / {len(s)}</span><span id="chapter"></span></div>'
            f'<nav aria-label="Slide navigation" class="pagebuttons"><button class="pagebtn" id="previous" title="Previous (Left arrow)" aria-label="Previous slide" disabled>{icon("left")}</button>'
            f'<button class="pagebtn" id="next" title="Next (Right arrow)" aria-label="Next slide">{icon("right")}</button></nav></footer>'
            f'<dialog id="contents-dialog"><div class="dialoghead"><h2>Contents</h2><button class="close" aria-label="Close">{icon("x")}</button></div><ol class="menu">{contents}</ol></dialog>'
            f'<dialog id="notes-dialog"><div class="dialoghead"><h2>Speaker notes</h2><button class="close" aria-label="Close">{icon("x")}</button></div>'
            f'<p class="note-title" id="note-title"></p><p id="notes-text"></p></dialog><dialog id="zoom-dialog"><img alt="Full size screenshot"></dialog><script>{SCRIPT}</script></body></html>')


def main() -> None:
    shots = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "var" / "shots" / "renamed"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(shots), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
