"""Record a short narrated video that shows an organisation how to set up and use the Resume Tailor skill.

    pip install imageio-ffmpeg edge-tts pypdfium2 playwright    # only for this script
    python scripts/record_skill_video.py             # with voice (edge-tts, online); needs Word for the finished-page picture
    python scripts/record_skill_video.py --no-voice  # silent, to check the scenes quickly

Writes into docs/video/ (git-ignored, the files are large):
    rmg_skill_setup_and_use.mp4            silent
    rmg_skill_setup_and_use_narrated.mp4   with voice

What is live and what is not: the scripts in the "use it" scenes are the skill's real scripts, run on made-up data (var/dummy, made by
var/dummy/run_dummy.py) while recording. The set-up scenes are illustrative cards, NOT screenshots of Claude's settings: menu names
differ a little by plan. Nothing here uses real resumes, secrets or the company template's contents beyond one finished page of a
made-up resume. Narration text (the NARRATION dictionary, no data) is sent to Microsoft's online voice service by edge-tts.
Edit NARRATION and run again; clips are cached by content.
"""
import asyncio
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "video"
AUDIO_DIR = OUT / "audio"
SKILL = ROOT / "skills" / "rmg"
DUMMY = ROOT / "var" / "dummy"
NAME = "rmg_skill_setup_and_use"
VOICE, RATE, GAP = "en-IN-NeerjaNeural", "-4%", 0.5

NARRATION = {
    "title": "Welcome. This is a quick guide to the Resume Tailor skill for Claude. In a few minutes you will see how to set it up, and how to use it.",
    "what": "The skill takes a candidate's resume and a job description, and builds a tailored resume in the company template. You choose a level. Mirror keeps the resume as it is. Bridge aims for at least fifty percent of the must-have skills. Summit aims for at least eighty.",
    "need": "Before you start, you need three things. Claude Desktop, or claude dot A I, on a plan where code execution is turned on. The skill zip file. And the company template.",
    "setup": "To set it up for yourself, open Claude and go to Settings, then Capabilities, then Skills. Choose upload skill, pick the zip, and switch the skill on. Menu names can differ a little by plan.",
    "org": "To give it to the whole organization, an admin uploads the same zip in the organization's admin settings, under Skills. Everyone then sees it in their own Skills list and can switch it on. Ask your admin to do this once.",
    "template": "The company template belongs to the company, so it is shared separately. Put it in the skill's assets folder before uploading, or attach it in the chat when you ask.",
    "use": "To use it, start a new chat, attach the resume and the job description, and ask, for example: tailor this resume to this job description, level Summit. Claude finds the skill, loads its instructions, and works step by step.",
    "measure": "From here, the scripts you see are running live, on made-up data. First the skill measures how many must-have skills the resume already shows, and which missing skills have evidence in the resume.",
    "warn": "At Summit, if a skill is still missing after the evidence, and a question to the candidate, the skill may add it, but only with a warning. Every change is listed in a note, with the project and the exact line.",
    "check": "Then a checker runs. It accepts the listed additions and prints a warning for each. And if the text contains an invented number or technology, it refuses.",
    "badges": "Certification badges in the header of a Word resume are pulled out, cleaned, and placed in the template, in one row under the company logo. Here it is on a made-up resume.",
    "rules": "Three rules to remember. The candidate approves the resume before it goes to a client. Employers, dates, certifications and numbers are never invented. And if you do not like the result, rebuild in Mirror to undo the added skills.",
    "close": "That is all. Try it on a real resume, and send your feedback to the team that shared this with you. Thank you.",
}

REQUIRED = "Java, Spring Boot, REST APIs, Kafka, PostgreSQL, Docker, Kubernetes, CI/CD, Terraform, AWS"
NICE = "Redis, GraphQL, Datadog"

PAGE = """<!doctype html><meta charset=utf-8><style>
*{box-sizing:border-box}body{margin:0;width:1280px;height:720px;overflow:hidden;font-family:Segoe UI,Arial,sans-serif;background:#f4f6fb;color:#14213d}
#cap{height:72px;background:#14213d;color:#fff;display:flex;align-items:center;padding:0 36px;gap:18px}
#badge{background:#ff7a1a;color:#fff;font-weight:700;border-radius:20px;padding:6px 16px;font-size:20px}#ttl{font-size:30px;font-weight:600}
#stage{position:relative;height:648px}.scene{position:absolute;inset:0;padding:34px 56px;opacity:0;transition:opacity .35s;pointer-events:none}.scene.on{opacity:1}
h1{font-size:54px;margin:80px 0 12px}h2{font-size:34px;margin:0 0 18px}p{font-size:26px;line-height:1.4;margin:8px 0}.muted{color:#52607a}
.cards{display:flex;gap:26px;margin-top:26px}.card{flex:1;background:#fff;border-radius:16px;padding:26px;box-shadow:0 2px 10px #0002;border-top:8px solid #ff7a1a}
.card b{font-size:34px;display:block;margin-bottom:8px}.card span{font-size:24px;line-height:1.35}
.rv{opacity:0;transform:translateY(10px);transition:all .45s}.rv.on{opacity:1;transform:none}
.step{display:flex;align-items:center;gap:18px;background:#fff;border-radius:14px;padding:16px 22px;margin:12px 0;font-size:27px;box-shadow:0 2px 8px #0002}
.step i{font-style:normal;background:#14213d;color:#fff;border-radius:50%;width:44px;height:44px;display:flex;align-items:center;justify-content:center;font-weight:700;flex:none}
.path{font-family:Consolas,monospace;background:#e8ecf7;border-radius:8px;padding:2px 10px}
.note{margin-top:14px;font-size:22px;color:#52607a}
.chat{background:#fff;border-radius:18px;padding:26px;box-shadow:0 2px 10px #0002;margin-top:20px}.chip{display:inline-block;background:#e8ecf7;border-radius:20px;padding:8px 18px;margin:0 10px 12px 0;font-size:22px}
#typed{font-size:30px;min-height:90px;line-height:1.4}
#term{background:#0b1220;color:#d6e2ff;font-family:Consolas,monospace;font-size:19px;line-height:1.38;white-space:pre-wrap;word-break:break-word;border-radius:14px;padding:20px 24px;height:580px;overflow:hidden}
.cmd{color:#7ee787}.warn{color:#ffd166}.bad{color:#ff7b72}.ok{color:#7ee787}.dim{color:#8aa0c8}
#shot{display:block;margin:0 auto;height:590px;border-radius:6px;box-shadow:0 4px 18px #0004;background:#fff}
.quote{background:#fff7e6;border-left:8px solid #ff7a1a;border-radius:10px;padding:20px 26px;font-size:25px;line-height:1.4;margin:16px 0}
ul.n{font-size:25px;line-height:1.55;margin:8px 0 0 20px}
</style>
<div id=cap><span id=badge></span><span id=ttl></span></div>
<div id=stage>
<div class=scene id=s_title><h1>Resume Tailor skill for Claude</h1><p class=muted>How to set it up, and how to use it</p>
<p class="rv" style="margin-top:34px">Made-up data on screen &nbsp;·&nbsp; set-up screens are illustrative</p></div>
<div class=scene id=s_what><h2>Pick a level for the match to the job description</h2><div class=cards>
<div class="card rv"><b>Mirror</b><span>As is. Wording polished, no skill added that the resume does not show.</span></div>
<div class="card rv"><b>Bridge</b><span>Aim for at least 50 percent of the must-have skills shown.</span></div>
<div class="card rv"><b>Summit</b><span>Aim for at least 80 percent of the must-have skills shown.</span></div></div></div>
<div class=scene id=s_need><h2>What you need</h2>
<div class="step rv"><i>1</i>Claude Desktop or claude.ai, on a plan with code execution turned on</div>
<div class="step rv"><i>2</i>The skill zip file&nbsp;<span class=path>ideas2it-resume-builder.zip</span></div>
<div class="step rv"><i>3</i>The company resume template&nbsp;<span class=path>template.docx</span></div></div>
<div class=scene id=s_setup><h2>Set it up for yourself</h2>
<div class="step rv"><i>1</i>Open Claude, then&nbsp;<span class=path>Settings</span></div>
<div class="step rv"><i>2</i><span class=path>Capabilities</span>&nbsp;then&nbsp;<span class=path>Skills</span></div>
<div class="step rv"><i>3</i>Choose&nbsp;<span class=path>Upload skill</span>&nbsp;and pick the zip</div>
<div class="step rv"><i>4</i>Switch the skill on</div>
<p class=note>Illustrative: menu names differ a little by plan.</p></div>
<div class=scene id=s_org><h2>Share it with the whole organization</h2>
<div class="step rv"><i>1</i>An admin opens the organization's admin settings, under&nbsp;<span class=path>Skills</span></div>
<div class="step rv"><i>2</i>The admin uploads the same zip once</div>
<div class="step rv"><i>3</i>Everyone sees it in their own Skills list</div>
<div class="step rv"><i>4</i>Each person switches it on</div>
<p class=note>Illustrative: ask your admin; the exact menu depends on your plan.</p></div>
<div class=scene id=s_template><h2>Add the company template</h2>
<div class="step rv"><i>A</i>Before uploading: put&nbsp;<span class=path>template.docx</span>&nbsp;in the skill's&nbsp;<span class=path>assets</span>&nbsp;folder</div>
<div class="step rv"><i>B</i>Or: attach it in the chat when you ask</div>
<p class="note rv">The template is company property: share it separately, inside the company only.</p></div>
<div class=scene id=s_use><h2>Use it</h2><div class=chat>
<div><span class=chip>resume.docx</span><span class=chip>job_description.docx</span></div><div id=typed></div></div>
<p class="note rv" style="margin-top:24px">Claude finds the skill from its description, loads SKILL.md, then the scripts and reference files it needs.</p></div>
<div class=scene id=s_term><div id=term></div></div>
<div class=scene id=s_warn><h2>What the person sees at Summit</h2><div class=quote id=warntext></div>
<p style="font-size:24px"><b>The change note lists, at the top:</b></p><ul class=n>
<li class=rv>Added for the match, not in the original resume (skill, project, exact line)</li>
<li class=rv>Inferred skills, with the evidence</li><li class=rv>Confirmed by the candidate</li><li class=rv>Match: level asked and level reached</li></ul></div>
<div class=scene id=s_shot><img id=shot></div>
<div class=scene id=s_rules><h2>Three rules to remember</h2>
<div class="step rv"><i>1</i>The candidate approves the resume before it goes to a client</div>
<div class="step rv"><i>2</i>Employers, job titles, dates, certifications and numbers are never invented</div>
<div class="step rv"><i>3</i>Not happy with the result? Rebuild in Mirror to undo added skills</div></div>
<div class=scene id=s_close><h1 style="margin-top:130px">Try it on a real resume</h1><p class=muted>Send feedback to the team that shared this with you.</p></div>
</div>
<script>
const $=s=>document.querySelector(s);
function scene(id,badge,title){document.querySelectorAll('.scene').forEach(e=>e.classList.remove('on'));$('#s_'+id).classList.add('on');$('#badge').textContent=badge;$('#ttl').textContent=title}
function reveal(id){const e=document.querySelector('#s_'+id+' .rv:not(.on)');if(e)e.classList.add('on')}
function revealAll(id){document.querySelectorAll('#s_'+id+' .rv').forEach(e=>e.classList.add('on'))}
function termClear(){$('#term').textContent=''}
function termAdd(t,c){const s=document.createElement('span');s.className=c||'';s.textContent=t;$('#term').appendChild(s)}
</script>"""


def ffmpeg_exe() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def audio_seconds(path: Path) -> float:
    info = subprocess.run([ffmpeg_exe(), "-i", str(path)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", info).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def narration_clip(text: str) -> tuple[Path, float]:
    import edge_tts

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    path = AUDIO_DIR / (hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode()).hexdigest()[:16] + ".mp3")
    if not path.exists() or path.stat().st_size < 2000:
        partial = path.with_suffix(".part")
        partial.unlink(missing_ok=True)
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(lambda: asyncio.run(edge_tts.Communicate(text, VOICE, rate=RATE).save(str(partial)))).result()
        partial.replace(path)
    return path, audio_seconds(path)


class Narrator:
    """Starts each narration clip on the video timeline, and holds the next one back until the last has finished."""

    def __init__(self, page, enabled: bool) -> None:
        self.page, self.enabled, self.t0 = page, enabled, time.monotonic()
        self.clips: list[tuple[float, Path]] = []
        self.busy_until = 0.0

    def now(self) -> float:
        return time.monotonic() - self.t0

    def wait(self) -> None:
        remaining = self.busy_until - self.now()
        if remaining > 0:
            self.page.wait_for_timeout(int(remaining * 1000))

    def say(self, key: str) -> None:
        if not self.enabled:
            return
        self.wait()
        path, seconds = narration_clip(NARRATION[key])
        start = self.now()
        self.clips.append((start, path))
        self.busy_until = start + seconds + GAP


def mux(video: Path, clips: list[tuple[float, Path]], target: Path) -> None:
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(video)]
    for _, path in clips:
        cmd += ["-i", str(path)]
    delays = [f"[{i}:a]adelay={int(start * 1000)}:all=1[a{i}]" for i, (start, _) in enumerate(clips, start=1)]
    labels = "".join(f"[a{i}]" for i in range(1, len(clips) + 1))
    graph = ";".join(delays + [f"{labels}amix=inputs={len(clips)}:normalize=0:dropout_transition=0[aout]"])
    cmd += ["-filter_complex", graph, "-map", "0:v", "-map", "[aout]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
            "-preset", "medium", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(target)]
    subprocess.run(cmd, check=True)


def to_mp4(webm: Path, target: Path) -> None:
    subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(webm), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
                    "-preset", "medium", "-movflags", "+faststart", str(target)], check=True)


def docx_first_page(docx: Path, folder: Path) -> Path:
    """The first page of a Word file as a picture, as Word draws it."""
    import pypdfium2

    pdf = folder / (docx.stem + ".pdf")
    script = ("$w = New-Object -ComObject Word.Application; $w.Visible = $false; try { "
              f"$d = $w.Documents.Open('{docx}', $false, $true); $d.ExportAsFixedFormat('{pdf}', 17); $d.Close($false) "
              "} finally { try { $w.Quit() } catch {} }")
    subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, timeout=180)
    if not pdf.exists():
        raise RuntimeError("Word did not produce a PDF; is Word installed?")
    target = folder / (docx.stem + "_p1.png")
    pypdfium2.PdfDocument(str(pdf))[0].render(scale=1.5).to_pil().save(target)
    return target


def make_badge(label: str, color: tuple[int, int, int], path: Path) -> None:
    """A made-up certification badge: a coloured disc with a short word."""
    from PIL import Image, ImageDraw, ImageFont

    image = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((6, 6, 234, 234), fill=color)
    draw.ellipse((26, 26, 214, 214), outline=(255, 255, 255), width=6)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 54)
    except OSError:
        font = ImageFont.load_default()
    box = draw.textbbox((0, 0), label, font=font)
    draw.text(((240 - (box[2] - box[0])) / 2, (240 - (box[3] - box[1])) / 2 - box[1]), label, fill=(255, 255, 255), font=font)
    image.save(path)


def made_up_resume_docx(tailored: Path, badges: list[Path], work: Path) -> tuple[Path, Path]:
    """(a Word resume with badges in its header, the company template filled with the made-up resume), both made-up data."""
    import io as _io

    from docx import Document
    from docx.shared import Inches

    sys.path.insert(0, str(ROOT))
    from app.rmg.resume.model import Education, Item, Origin, Project, Resume, SkillGroup
    from app.rmg.resume.render import render_resume

    doc = Document()
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Ben Carter"
    run = table.cell(0, 1).paragraphs[0].add_run()
    for path in badges:
        run.add_picture(str(path), width=Inches(0.8))
    doc.add_paragraph("Java Developer")
    source = work / "resume.docx"
    doc.save(source)

    lines = [line for line in tailored.read_text(encoding="utf-8").splitlines() if line.strip()]
    names = {"Claims Portal", "Batch Loader"}
    projects: list[Project] = []
    for line in lines[3:]:
        if line in names:
            projects.append(Project(name=line, description=None, bullets=[]))
        elif projects and projects[-1].description is None:
            projects[-1] = projects[-1].model_copy(update={"description": Item(text=line, origin=Origin.ORIGINAL, source="s")})
        elif projects:
            projects[-1].bullets.append(Item(text=line, origin=Origin.ORIGINAL, source="s"))
    o = lambda text: Item(text=text, origin=Origin.ORIGINAL, source="s")  # noqa: E731
    bullets = [b.text for p in projects for b in p.bullets]
    resume = Resume(name="Ben Carter", role_title=o(lines[0]), summary=o(lines[1]),
                    skill_groups=[SkillGroup(category="Backend", items=[o(x) for x in ("Java", "Spring Boot", "REST APIs", "Kafka")]),
                                  SkillGroup(category="Data and tools", items=[o(x) for x in ("MySQL", "PostgreSQL", "Docker", "Jenkins", "CI/CD")])],
                    education=[Education(degree="B.E. Computer Science", institution="Anna University", year="2012")],
                    highlights=[o(b) for b in bullets[:5]], projects=projects)
    filled = work / "filled.docx"
    filled.write_bytes(render_resume((SKILL / "assets" / "template.docx").read_bytes(), resume, years_text="8+ years").docx)
    return source, filled


# ---------- the live part: run the skill's real scripts ----------
def run_skill(work: Path, args: list[str]) -> str:
    done = subprocess.run([sys.executable, "-I", *args], cwd=work, capture_output=True, text=True, timeout=90)
    return (done.stdout + done.stderr).rstrip()


def type_command(page, shown: str) -> None:
    page.evaluate("termAdd('$ ','dim')")
    step = 5
    for i in range(0, len(shown), step):
        page.evaluate("t => termAdd(t,'cmd')", shown[i:i + step])
        page.wait_for_timeout(18)
    page.evaluate("termAdd('\\n','')")
    page.wait_for_timeout(300)


def print_output(page, text: str, limit: int = 16) -> None:
    lines = text.splitlines()
    for line in lines[:limit]:
        cls = "warn" if line.startswith("WARNING") else "bad" if "FAILED" in line else "ok" if "PASSED" in line else ""
        page.evaluate("([t,c]) => termAdd(t+'\\n',c)", [line, cls])
        page.wait_for_timeout(110)
    if len(lines) > limit:
        page.evaluate("termAdd('...\\n','dim')")


def record(narrate: bool) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp()) / "ideas2it-resume-builder"
    shutil.copytree(SKILL, work, ignore=shutil.ignore_patterns("__pycache__", "template.docx"))
    results = json.loads((DUMMY / "results.json").read_text(encoding="utf-8"))
    ben = results["candidates"]["Ben Carter (partial fit)"]["levels"]["summit"]["notes"]
    shutil.copy(DUMMY / "Ben_resume.txt", work / "resume.txt")
    shutil.copy(DUMMY / "Ben_summit.txt", work / "tailored.txt")
    (work / "bad.txt").write_text((DUMMY / "Ben_summit.txt").read_text(encoding="utf-8") + "\nCut latency by 73 percent using a Zorblax engine.\n", encoding="utf-8")
    inferred = ", ".join(n["skill"] for n in ben["inferred"])
    added = ", ".join(n["skill"] for n in ben["added"])
    confirmed = ", ".join(n["skill"] for n in ben["confirmed"])
    badge_files = []
    for label, color in (("AWS", (255, 153, 0)), ("SA", (35, 47, 62)), ("DB", (220, 38, 38))):
        badge_files.append(work / f"made_up_{label}.png")
        make_badge(label, color, badge_files[-1])
    made_up_resume_docx(DUMMY / "Ben_summit.txt", badge_files, work)
    run_skill(work, ["scripts/extract_badges.py", "resume.docx", "badges"])
    run_skill(work, ["scripts/place_badges.py", "filled.docx", "final.docx", "badges/badge1.png", "badges/badge2.png", "badges/badge3.png"])
    page_png = docx_first_page(work / "final.docx", Path(tempfile.mkdtemp()))
    if narrate:
        for key in NARRATION:
            narration_clip(NARRATION[key])
            print(f"  narration {key} ready", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        video_dir = Path(tempfile.mkdtemp())
        context = browser.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(video_dir), record_video_size={"width": 1280, "height": 720})
        page = context.new_page()
        page.set_content(PAGE)
        n = Narrator(page, narrate)
        hold = page.wait_for_timeout

        def reveal_steps(scene_id: str, count: int, gap: int = 1500) -> None:
            for _ in range(count):
                page.evaluate("id => reveal(id)", scene_id)
                hold(gap)

        page.evaluate("scene('title','Intro','Resume Tailor skill')"); n.say("title"); page.evaluate("reveal('title')"); n.wait()
        page.evaluate("scene('what','1 of 9','What it does')"); n.say("what"); hold(2500); reveal_steps("what", 3, 3500); n.wait()
        page.evaluate("scene('need','2 of 9','What you need')"); n.say("need"); hold(1500); reveal_steps("need", 3, 2200); n.wait()
        page.evaluate("scene('setup','3 of 9','Set it up for yourself')"); n.say("setup"); hold(1200); reveal_steps("setup", 4, 1700); n.wait()
        page.evaluate("scene('org','4 of 9','Share it with the organization')"); n.say("org"); hold(1500); reveal_steps("org", 4, 2200); n.wait()
        page.evaluate("scene('template','5 of 9','Add the company template')"); n.say("template"); hold(1500); reveal_steps("template", 3, 2500); n.wait()

        page.evaluate("scene('use','6 of 9','Use it in a chat')"); n.say("use")
        request = "Tailor this resume to this job description. Level: Summit."
        for i in range(0, len(request), 3):
            page.evaluate("t => document.querySelector('#typed').textContent += t", request[i:i + 3]); hold(45)
        page.evaluate("reveal('use')"); n.wait()

        page.evaluate("scene('term','7 of 9','Live: measuring the match')"); n.say("measure")
        type_command(page, f'python scripts/coverage.py --resume resume.txt --required "{REQUIRED}" --nice "{NICE}"')
        print_output(page, run_skill(work, ["scripts/coverage.py", "--resume", "resume.txt", "--required", REQUIRED, "--nice", NICE]))
        hold(3500)
        page.evaluate("termClear()")
        type_command(page, f'python scripts/match_level.py --resume resume.txt --required "..." --level summit')
        print_output(page, run_skill(work, ["scripts/match_level.py", "--resume", "resume.txt", "--required", REQUIRED, "--nice", NICE, "--level", "summit"]))
        hold(2500); n.wait()

        warn = (f"To reach Summit I added {len(ben['added'])} skill(s) your resume does not show: {added}. They are marked in the notes below. "
                "Only keep a skill you can speak to in an interview. Rebuild in Mirror to undo.")
        page.evaluate("t => document.querySelector('#warntext').textContent = t", warn)
        page.evaluate("scene('warn','8 of 9','The warning and the change note')"); n.say("warn"); hold(4500); reveal_steps("warn", 4, 2200); n.wait()

        page.evaluate("scene('term','8 of 9','Live: the checker')"); page.evaluate("termClear()"); n.say("check")
        flags = f'--inferred "{inferred}" --added "{added}" --confirmed "{confirmed}"'
        type_command(page, f'python scripts/check_claims.py --original resume.txt --tailored tailored.txt --required "..." {flags}')
        print_output(page, run_skill(work, ["scripts/check_claims.py", "--original", "resume.txt", "--tailored", "tailored.txt", "--required", REQUIRED, "--nice", NICE,
                                             "--inferred", inferred, "--added", added, "--confirmed", confirmed]), limit=9)
        hold(2500)
        page.evaluate("termClear()")
        type_command(page, "python scripts/check_claims.py --original resume.txt --tailored bad.txt --required \"...\"")
        print_output(page, run_skill(work, ["scripts/check_claims.py", "--original", "resume.txt", "--tailored", "bad.txt", "--required", REQUIRED, "--nice", NICE,
                                             "--inferred", inferred, "--added", added, "--confirmed", confirmed]), limit=6)
        hold(2500); n.wait()

        import base64
        page.evaluate("src => document.querySelector('#shot').src = src", "data:image/png;base64," + base64.b64encode(page_png.read_bytes()).decode())
        page.evaluate("scene('term','9 of 9','Live: badges into the template')"); page.evaluate("termClear()"); n.say("badges")
        type_command(page, "python scripts/extract_badges.py resume.docx badges")
        print_output(page, run_skill(work, ["scripts/extract_badges.py", "resume.docx", "badges"]), limit=6)
        hold(900)
        type_command(page, "python scripts/place_badges.py filled.docx final.docx badges/badge1.png badges/badge2.png badges/badge3.png")
        print_output(page, run_skill(work, ["scripts/place_badges.py", "filled.docx", "final.docx", "badges/badge1.png", "badges/badge2.png", "badges/badge3.png"]), limit=4)
        hold(1500)
        page.evaluate("scene('shot','9 of 9','The finished page, with badges')"); hold(3500); n.wait()
        page.evaluate("scene('rules','Remember','Three rules')"); n.say("rules"); hold(1200); reveal_steps("rules", 3, 3500); n.wait()
        page.evaluate("scene('close','Done','Thank you')"); n.say("close"); hold(1500); n.wait(); hold(800)

        clips = n.clips
        for (start, _), key in zip(clips, NARRATION, strict=False):
            print(f"  {key}: narration starts at {start:.1f}s")
        page.close()
        context.close()
        webm = Path(page.video.path())
        browser.close()

    silent = OUT / f"{NAME}.mp4"
    to_mp4(webm, silent)
    print("silent video:", silent)
    if narrate and clips:
        narrated = OUT / f"{NAME}_narrated.mp4"
        mux(webm, clips, narrated)
        print("narrated video:", narrated)


if __name__ == "__main__":
    record(narrate="--no-voice" not in sys.argv)
