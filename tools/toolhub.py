"""The site's tools, shown as pictures: the home page grid, the /tools/ hub, the header menu, the footer list and the
action bars on project and part pages.

The screenshots come from tools/tool_shots.py (site/assets/tools/<name>-320/800/1600.webp). Everything written here is data
about tools that exist; counts are read from the build, never typed in.
"""
import html, json
from pathlib import Path

E = html.escape
SITE = Path(__file__).resolve().parent.parent / "site"

GROUPS = [("build", "Build and simulate"), ("know", "Know your board"), ("share", "Share and keep")]

# key: id and image name. group. title (card/menu). short (one line, a benefit). href (relative to the site root).
TOOLS = {
    "builder": dict(group="build", title="Circuit Builder", short="Wire real parts together in 3D and see every mistake before you build.",
                    href="build/", alt="The Circuit Builder with an Arduino Uno, a breadboard, an LED and a resistor, the LED lit by the running sketch"),
    "simulate": dict(group="build", title="Simulate it", short="Press play on a project: the real code runs and the 3D scene reacts.",
                     href="projects/bme280-oled-weather/#sim", alt="A weather station project running in the simulator: the OLED shows temperature, humidity and pressure"),
    "code": dict(group="build", title="Edit and run your code", short="Change the sketch, compile it in your browser, watch it run.",
                 href="projects/knight-rider-595/#code-edit", alt="The code editor under a running project, saying the edited sketch compiled and is running"),
    "blocks": dict(group="build", title="Blocks editor", short="Build the program from blocks named after your own parts.",
                   href="projects/ldr-night-light/#code-edit", alt="The blocks editor: a light-sensor program as blocks, with the C++ it generates beside it"),
    "debugger": dict(group="build", title="Step debugger", short="Pause on a line, step through, read the variables.",
                     href="projects/knight-rider-595/#code-edit", alt="The debugger stopped at a breakpoint in the sketch, with variables, registers and the call stack"),
    "instruments": dict(group="build", title="Instruments", short="Logic analyzer, multimeter and oscilloscope on the simulated circuit.",
                        href="projects/knight-rider-595/#sim", alt="The logic analyzer decoding the SPI bytes sent to a shift register"),
    "pins": dict(group="know", title="Pin guides", short="Which pins can I use? Filter by job, with the datasheet's traps spelled out.",
                 href="pins/", alt="The ESP32 pin guide filtered to analog pins that still work with Wi-Fi"),
    "compare": dict(group="know", title="Board comparisons", short="Specs, pin counts and traps side by side.",
                    href="compare/", alt="A comparison table of the ESP32 and two Raspberry Pi Pico boards"),
    "wiring": dict(group="know", title="Wiring guides", short="A part on a board: every wire, checked, with 3D view and code.",
                   href="wire/", alt="A wiring guide listing each wire between an OLED display and an ESP32, all marked checked"),
    "plan": dict(group="know", title="Plan a build", short="Pick a board and parts; get pins, checks and a starter sketch.",
                 href="plan/", alt="The planner with an ESP32, a BME280, a servo and an ultrasonic sensor: pin assignments and a sketch"),
    "compat": dict(group="know", title="Will it work?", short="One part, one board: voltage, logic level and what to change.",
                   href="compat/", alt="The compatibility checker warning that a 5 V echo pin needs a level shifter on an ESP32"),
    "embed": dict(group="share", title="Embeds", short="Put a live 3D project or circuit in your own page.",
                  href="embed/", alt="An embedded 3D project with the simulation running, as it appears inside another page"),
    "offline": dict(group="share", title="Offline and install", short="Save the Builder, simulator and compiler for a workshop with no signal.",
                    href="", alt="The offline dialog: choose the Builder, the compiler and projects to save on this device"),
}
# extra pictures used on the home page and the hub that are not tools of their own
EXTRA_SHOTS = {
    "projects": ("projects/", "The project catalogue, with filters for board and level"),
    "viewer": ("parts/", "A BME280 module in 3D with every pin labelled"),
}


def alt_of(name):
    return TOOLS[name]["alt"] if name in TOOLS else EXTRA_SHOTS[name][1]


def img(up, name, sizes, cls="", eager=False):
    """A screenshot with srcset, intrinsic size and lazy loading (the frames are 16:10)."""
    b = f"{up}assets/tools/{name}"
    return (f'<img{(" class=" + cls) if cls else ""} src="{b}-800.webp" srcset="{b}-320.webp 320w, {b}-800.webp 800w, {b}-1600.webp 1600w" '
            f'sizes="{sizes}" alt="{E(alt_of(name))}" width="800" height="500" decoding="async"{"" if eager else " loading=lazy"}>')


def sim_counts():
    """How many projects run in the browser simulator, and how many of those are ESP32 (from site/sim/index.json)."""
    try:
        d = json.loads((SITE / "sim" / "index.json").read_text(encoding="utf-8"))
    except Exception:
        return 0, 0
    run = [v for v in d.values() if v.get("file")]
    return len(run), sum(1 for v in run if str(v.get("fqbn", "")).startswith("esp32"))


# ------------------------------------------------------------------------------------------ header and footer

def menu(up):
    """The 'Tools' dropdown in the header: every tool with a thumbnail, in three groups."""
    cols = []
    for g, gname in GROUPS:
        items = "".join(
            f'<a href="{up}{t["href"] or "tools/#" + k}"><img src="{up}assets/tools/{k}-320.webp" alt="" width="72" height="45" loading="lazy" decoding="async">'
            f'<span><b>{E(t["title"])}</b><small>{E(t["short"])}</small></span></a>'
            for k, t in TOOLS.items() if t["group"] == g)
        cols.append(f'<div class="mgroup"><h4>{E(gname)}</h4>{items}</div>')
    return (f'<details class="menu"><summary>Tools</summary><div class="menu-pop mega">{"".join(cols)}'
            f'<a class="mall" href="{up}tools/">See every tool with screenshots →</a></div></details>')


def foot_col(up):
    ks = ["builder", "simulate", "code", "blocks", "debugger", "instruments", "plan", "compat", "embed", "offline"]
    li = "".join(f'<li><a href="{up}{TOOLS[k]["href"] or "tools/#" + k}">{E(TOOLS[k]["title"])}</a></li>' for k in ks)
    return f'<div><h4>Tools</h4><ul>{li}<li><a href="{up}tools/">All tools →</a></li></ul></div>'


# ------------------------------------------------------------------------------------------ home page

HOME = [  # (image, big?, title, line, href, [(label, href)])
    ("builder", True, "Circuit Builder", "Wire any of {n_parts} parts in 3D, plug them into a breadboard, and have every wire checked as you draw it.", "build/",
     [("Open a ready-made circuit", "build/?project=rgb-colour-mixer")]),
    ("simulate", True, "Simulate it, then change the code", "{n_sim} projects run in your browser. Edit the sketch, compile it on the spot, and watch the 3D scene react.", "projects/bme280-oled-weather/#sim",
     [("Edit and run code", "projects/knight-rider-595/#code-edit")]),
    ("pins", False, "Pin guides", "Which pins can I use? Filter {n_boards} boards by job and see what to avoid.", "pins/", []),
    ("projects", False, "Projects", "{n_proj} guided builds with wiring, steps and code that compiles.", "projects/", []),
    ("compare", False, "Compare boards", "ESP32, Pico, Uno and Nano side by side, from the same sourced data.", "compare/", []),
    ("debugger", False, "Debugger and instruments", "Break on a line, read variables, decode SPI and I2C on a logic analyzer.", "projects/knight-rider-595/#code-edit",
     [("Instruments", "projects/knight-rider-595/#sim")]),
    ("blocks", False, "Blocks editor", "Program with blocks named after your own parts and pins.", "projects/ldr-night-light/#code-edit", []),
    ("plan", False, "Plan and check", "Pick a board and parts, get a checked pin plan and a sketch.", "plan/", [("Will it work?", "compat/")]),
    ("embed", False, "Offline and embed", "Keep it on a laptop with no signal, or put a live 3D project in your own page.", "tools/#embed", [("Offline", "tools/#offline")]),
    ("viewer", False, "Every part in 3D", "{n_parts} parts, each pin labelled and explained, with its datasheet.", "parts/", []),
]


def home_section(up, n_parts, n_boards, n_proj, projects):
    n_sim, _ = sim_counts()
    fmt = dict(n_parts=f"{n_parts:,}", n_boards=n_boards, n_proj=n_proj, n_sim=n_sim or "Dozens of")
    cards = []
    for name, big, title, line, href, more in HOME:
        href = href if not href.startswith("projects/") or href.split("/")[1] in projects else "projects/"
        sizes = "(max-width:700px) 100vw, (max-width:1000px) 50vw, 600px" if big else "(max-width:700px) 100vw, (max-width:1000px) 50vw, 290px"
        more_html = ('<div class="tmores">' + "".join(f'<a class="tmore" href="{up}{h}">{E(l)} →</a>' for l, h in more) + '</div>') if more else ""
        go = "" if (big or more) else '<span class="tgo" aria-hidden="true">Open →</span>'
        cards.append(
            f'<article class="tcard{" big" if big else ""}"><div class="tshot">{img(up, name, sizes, eager=(name == "builder"))}</div>'
            f'<div class="tbody"><h3><a class="tlink" href="{up}{href}">{E(title)}</a></h3><p>{E(line.format(**fmt))}</p>{more_html}{go}</div></article>')
    return (f'<section class="wrap band doit" id="tools"><div class="bandhead"><div><div class="eyebrow"><b>●</b> The workbench</div>'
            f'<h2>What you can do here</h2></div><a href="{up}tools/">All tools →</a></div>'
            f'<div class="tgrid">{"".join(cards)}</div></section>')


# ------------------------------------------------------------------------------------------ /tools/ hub

def hub_data(stats, projects):
    """The long text of each tool; examples are dropped when the project they point at does not exist."""
    n_sim, n_esp = sim_counts()
    sim_line = (f"{n_sim} projects run today" + (f", {n_esp} of them on an ESP32" if n_esp else "")) if n_sim else "Many projects run"

    def ex(*items):
        out = []
        for label, href in items:
            m = href.split("/")
            if m[0] == "projects" and len(m) > 1 and m[1] and m[1] not in projects:
                continue
            out.append((label, href))
        return out
    return {
        "builder": dict(
            what="Drop parts onto a 3D bench, plug them into a breadboard or wire pin to pin, and the same rules that guard every part page check each wire as you draw it: voltage, pin roles, a missing resistor, a pin that must be left alone. Look at the circuit in 3D, as a diagram or as a schematic. Press Run, compile a sketch in the page, and the circuit reacts.",
            who="Anyone who is about to wire something: a beginner checking a circuit before building it, a maker planning a board, a teacher preparing a lesson.",
            bullets=["Breadboards, 3D wiring, diagram and schematic views", "Live checks, a bill of materials and a starter sketch",
                     "Export a KiCad netlist or a Wokwi diagram, or share the circuit as a link", "Missing a part? Make a custom one with your own pins"],
            cta=("Open the Builder", "build/"), examples=ex(("RGB colour mixer, ready to open", "build/?project=rgb-colour-mixer"), ("Knight Rider LEDs", "build/?project=knight-rider-595"))),
        "simulate": dict(
            what="Open a project, choose 3D wiring and press Simulate this build. The real compiled sketch runs on an emulated chip (ATmega328P, ATmega2560, RP2040 or ESP32) and the parts in the 3D scene react: LEDs light, displays show text, servos turn, sliders stand in for sensors, and the serial monitor prints what the sketch says.",
            who="Learners who want to see a circuit work before buying parts, and anyone debugging an idea without the hardware on the desk.",
            bullets=[f"{sim_line}", "LEDs, OLED and LCD text, 7-segment digits, servos, buzzers, buttons and sliders", "Runs at real time or slowed down, with sound if you want it",
                     "Not simulated yet? The project page says so and offers a Wokwi export instead"],
            cta=("Try the weather station", "projects/bme280-oled-weather/#sim"),
            examples=ex(("Knight Rider LEDs", "projects/knight-rider-595/#sim"), ("Pico PWM fade", "projects/pico-pwm-led-fade/#sim"), ("ESP32 OLED clock", "projects/esp32-oled-clock/#sim"))),
        "code": dict(
            what="Under a running simulation, open Edit the code and run your own version. Arduino C++ for the Uno, Nano and Mega is compiled in your browser (a WebAssembly avr-gcc, nothing is uploaded) and swapped into the running chip. Errors are marked on the line. On a Raspberry Pi Pico you switch to MicroPython and edit the script instead.",
            who="Anyone past the first sketch who wants to change a delay, add a feature or fix an error and see the effect straight away.",
            bullets=["Compiles in the page: no install, no account, works offline once saved", "Errors marked on the line they come from", "Reset to the original code in one click", "MicroPython for Raspberry Pi Pico projects"],
            cta=("Edit a sketch", "projects/knight-rider-595/#code-edit"), examples=ex(("Button counter", "projects/button-counter-7seg/#code-edit"), ("Pico PWM fade (MicroPython)", "projects/pico-pwm-led-fade/#code-edit"))),
        "blocks": dict(
            what="Switch the code panel to Blocks and build the program from draggable blocks. The Your circuit category holds blocks named after the parts and pins of this project, and the C++ they generate is shown beside them, so blocks lead into real code.",
            who="Beginners who find typing C++ the hard part, and teachers who want a first step between wiring and a text editor.",
            bullets=["Blocks named after your own parts and pins", "The generated C++ is always visible", "Compile and run it in the same simulation", "Some projects also come with a finished blocks version"],
            cta=("Open the blocks editor", "projects/ldr-night-light/#code-edit"), examples=ex(("Doorbell melody", "projects/doorbell-melody/#code-edit"), ("RGB colour mixer", "projects/rgb-colour-mixer/#code-edit"))),
        "debugger": dict(
            what="Open Debug under the code and click a line number to set a breakpoint. The simulation stops there, the 3D scene freezes, and you can Continue, Step over, Step into or Step out. Variables, CPU registers and the call stack update at every stop.",
            who="Learners meeting their first bug, and anyone who has been debugging with Serial.println.",
            bullets=["Breakpoints in the line-number gutter", "Globals, locals, registers and the call stack", "Keyboard shortcuts: F5, F10, F11", "For Arduino Uno, Nano and Mega builds"],
            cta=("Debug a sketch", "projects/knight-rider-595/#code-edit"), examples=ex(("Button counter", "projects/button-counter-7seg/#code-edit"))),
        "instruments": dict(
            what="Open Instruments under a running simulation. The logic analyzer shows the pins you pick and decodes UART, I2C and SPI into bytes, with cursors and a VCD export. The multimeter reads volts and current between any two points, and the oscilloscope measures frequency and duty cycle.",
            who="Anyone learning how buses work, or checking that a shift register or display is being sent what they think.",
            bullets=["UART, I2C and SPI decoders with timing cursors", "Export to a VCD file for other tools", "Multimeter for volts and amps", "Oscilloscope with frequency and duty readings"],
            cta=("See SPI on a logic analyzer", "projects/knight-rider-595/#sim"), examples=ex(("I2C on the weather station", "projects/bme280-oled-weather/#sim"), ("PWM on the RGB mixer", "projects/rgb-colour-mixer/#sim"))),
        "pins": dict(
            what=f"One page per board answers Which pins can I use? Pins are sorted into safe, safe with a condition and avoid, with the datasheet section behind every warning. Filters narrow the list to a job: safe output, safe input, analog in, analog that works with Wi-Fi, PWM, touch.",
            who="Anyone choosing pins for a new build, above all on ESP32 and RP2040 boards where some pins are not what they seem.",
            bullets=[f"{stats['boards']} boards", "Boot, flash and input-only traps named and sourced", "Combine filters, or highlight instead of hide", "Links to wiring guides for parts on that board"],
            cta=("Choose a board", "pins/"), examples=[("ESP32-DevKitC", "pins/esp32-devkitc/"), ("Arduino Uno R3", "pins/arduino-uno-r3/"), ("Raspberry Pi Pico", "pins/raspberry-pi-pico/")]),
        "compare": dict(
            what="Boards side by side, built from the same data as their pin guides: chip, logic level, pin counts, current limits and the traps each one has. Families covered include ESP32 variants, Uno R3 against R4, Pico against Pico 2, Nano and XIAO.",
            who="Anyone deciding which board to buy, or moving a project from one board to another.",
            bullets=[f"{stats['compare']} comparisons", "Counts chip pins, not header holes", "Every spec traced to a source", "Jump to each board's pin guide and 3D model"],
            cta=("Compare boards", "compare/"), examples=[("ESP32 vs Raspberry Pi Pico", "compare/esp32-vs-raspberry-pi-pico/"), ("Uno R3 vs R4", "compare/arduino-uno-r3-vs-r4/")]),
        "wiring": dict(
            what="A guide for a part on a particular board lists every wire, marks each one as checked, and shows the hookup in 2D and 3D with the code that goes with it. Guides come from the guided projects, so each hookup has been built and run through the checker.",
            who="Someone who has the part and the board in front of them and wants to know which wire goes where.",
            bullets=[f"{stats['pairs']} checked hookups", "2D and 3D wiring with the code", "Open any of them in the Builder", "Pin traps of the part and the board in one place"],
            cta=("Browse wiring guides", "wire/"), examples=[("OLED on an ESP32", "wire/adafruit-oled-128x32-i2c-with-esp32-devkitc/")]),
        "plan": dict(
            what="Choose a board and add parts. The planner assigns pins (I2C and SPI on the board's own pins, analog on ADC pins, boot and flash pins avoided), you can change any of them, every connection is checked as you go, and you get a starter sketch to paste.",
            who="Makers starting a project with several parts, who want a pin plan that will not bite them later.",
            bullets=["Automatic and hand pin assignment", "The same wiring rules as the Builder", "Filters for safe pins by job", "A starter sketch with the pin names in it"],
            cta=("Plan a build", "plan/"), examples=[("ESP32 with a BME280, servo and ultrasonic sensor", "plan/?board=esp32-devkitc&parts=bme280,servo-sg90,hc-sr04")]),
        "compat": dict(
            what="Pick a board and one part. The answer is the one the build's checker would give: supply voltage, logic levels, outputs that would overload a pin, and the hookup in a few lines. It also lists every board that takes the part directly.",
            who="Anyone about to buy or connect a part, especially a 5 V part on a 3.3 V board.",
            bullets=["Works directly, or needs care, in plain words", "What to add: a divider, a level shifter, a resistor", "Every board that connects directly", "Same rules as the build checks"],
            cta=("Check a part", "compat/"), examples=[("5 V ultrasonic sensor on an ESP32", "compat/?board=esp32-devkitc&part=hc-sr04")]),
        "embed": dict(
            what="Every part, project and Builder circuit has an Embed button that gives an iframe snippet for a lightweight interactive view with no menus. It sets no cookies and asks for no sign-in. The part data behind the site is also published as open JSON, one file per part, with its licence and credit line.",
            who="Teachers, bloggers and course authors who want a live 3D pinout or a runnable circuit in their own page, and developers who want the data.",
            bullets=["An iframe you can paste anywhere", "Part, project or shared-circuit views", "JSON for every part and board (api/parts.json, api/boards.json)", "Content is CC BY-SA 4.0: credit IoT Visualized"],
            cta=("Preview an embed", "embed/?project=bme280-oled-weather"), examples=[("The parts index (JSON)", "api/parts.json"), ("One part (JSON)", "api/parts/bme280.json")]),
        "offline": dict(
            what="Pages you open are saved automatically. Use Download for offline use in the footer to add the Builder, the simulator, the in-browser compiler and the projects you pick, so a workshop, a classroom or a plane works with no signal. It installs as an app on a phone or laptop too.",
            who="Teachers running a class on a bad connection, and anyone who builds on the move.",
            bullets=["Builder, simulator and compiler work offline once saved", "You choose which projects to keep", "Shows its size before it downloads", "Install it from the browser menu"],
            cta=("Open a project and save it", "projects/"), examples=[]),
    }


def hub_page(B, projects, stats):
    data = hub_data(stats, projects)
    up = "../"
    chips = "".join(f'<a href="#{k}">{E(TOOLS[k]["title"])}</a>' for k in TOOLS)
    secs = []
    for i, (k, t) in enumerate(TOOLS.items()):
        d = data[k]
        grp = dict(GROUPS)[t["group"]]
        bl = "".join(f"<li>{E(x)}</li>" for x in d["bullets"])
        exs = "".join(f'<a class="btn" href="{up}{h}">{E(l)}</a>' for l, h in d["examples"])
        cta = f'<a class="btn primary" href="{up}{d["cta"][1]}">{E(d["cta"][0])}</a>'
        code = ""
        if k == "embed":
            code = ('<pre class="snip"><code>&lt;iframe src="' + B.SITE_URL + 'embed/?project=bme280-oled-weather" width="720" height="460" '
                    'style="border:0;border-radius:12px;max-width:100%" loading="lazy" allowfullscreen&gt;&lt;/iframe&gt;</code></pre>')
        secs.append(
            f'<section class="tsec{" flip" if i % 2 else ""}" id="{k}"><div class="tmedia">{img(up, k, "(max-width:900px) 100vw, 620px", eager=(i == 0))}</div>'
            f'<div class="ttext"><div class="eyebrow"><b>●</b> {E(grp)}</div><h2>{E(t["title"])}</h2><p class="tlead">{E(t["short"])}</p>'
            f'<p>{E(d["what"])}</p><h3>Who it is for</h3><p>{E(d["who"])}</p><ul class="tlist">{bl}</ul>{code}'
            f'<div class="tbtns">{cta}{exs}</div></div></section>')
    title = "Tools: Circuit Builder, simulator, debugger, pin guides and more · IoT Visualized"
    desc = ("Every tool on IoT Visualized with a screenshot: the 3D Circuit Builder, in-browser simulation, edit-and-run code, blocks, step debugger, "
            "logic analyzer, pin guides, board comparisons, wiring guides and a build planner.")
    page = B.head(title, desc, 1, path="tools/", image=B.SITE_URL + "assets/tools/builder-1600.webp")
    page += (f'<body>{B.bar(1)}<main class="wrap tool wide hubpage"><div class="crumbs"><a href="../">Home</a> / Tools</div>'
             f'<div class="eyebrow"><b>●</b> The workbench</div><h1>Tools</h1>'
             f'<p class="lead">IoT Visualized started as a catalogue of 3D pinouts. It is also a workbench: wire a circuit, run it, change the code, '
             f'step through it, and check the pins, all in the page and free. Here is each tool, in action.</p>'
             f'<nav class="subnav" aria-label="Tools">{chips}</nav>{"".join(secs)}</main>{B.FOOT}</body></html>')
    d = B.SITE / "tools"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")


# ------------------------------------------------------------------------------------------ in-page action bars

def project_bar(pid, pj, boardname):
    """Simulate / Edit the code / Open in Builder / Embed, near the top of a project page (wired up by the script below)."""
    return (f'<div class="actbar" role="group" aria-label="What you can do with this project">'
            f'<button type="button" class="act primary" data-act="sim"><i>▶</i><span><b>Simulate</b><small>Run it in 3D</small></span></button>'
            f'<button type="button" class="act" data-act="code"><i>{{ }}</i><span><b>Edit the code</b><small>Compile in your browser</small></span></button>'
            f'<a class="act" href="../../build/?project={E(pid)}"><i>◫</i><span><b>Open in Builder</b><small>Edit the circuit</small></span></a>'
            f'<button type="button" class="act" data-act="embed"><i>&lt;/&gt;</i><span><b>Embed</b><small>Put it in your page</small></span></button></div>')


PROJECT_JS = r"""<script>
(()=>{const bar=document.querySelector('.actbar'),sec=document.querySelector('.wiring-views');if(!bar||!sec)return;
const $=(s,r=document)=>r.querySelector(s),pid=location.pathname.replace(/\/index\.html$/,'/').split('/').filter(Boolean).pop();
const until=(f,ms)=>new Promise(r=>{const t=Date.now();(function p(){const v=f();if(v||Date.now()-t>ms)return r(v);setTimeout(p,150)})()});
const to=e=>e.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'});
async function run(go){const w=$('.wview[data-v="3d"]',sec);if(w.hidden)$('.vtabs [data-v="3d"]',sec).click();to(sec);
 const b=await until(()=>$('.simbar button.primary',sec),20000);if(!b)return;
 if(/Simulate this build/.test(b.textContent)&&!b.disabled)b.click();
 if(go==='code'){const p=await until(()=>$('.codepanel'),60000);if(p){if(p.tagName==='DETAILS')p.open=true;to(p)}}}
bar.querySelectorAll('[data-act]').forEach(b=>b.onclick=()=>{const a=b.dataset.act;
 if(a==='embed'){const e=document.getElementById('embed-btn');e?e.click():window.open('../../embed/?project='+pid,'_blank','noopener')}else run(a)});
fetch('../../sim/index.json').then(r=>r.json()).then(d=>{const e=d[pid];
 if(!e||!e.file){const s=$('[data-act=sim]',bar),c=$('[data-act=code]',bar);c&&c.remove();document.querySelectorAll('[data-go]').forEach(a=>a.remove());
  if(s){const a=document.createElement('a');a.className='act primary';a.href='#simulate';a.innerHTML='<i>▶</i><span><b>Simulate</b><small>Export to Wokwi</small></span>';s.replaceWith(a)}}
 else if(e.mcu!=='avr'&&e.mcu!=='rp2040'){$('[data-act=code]',bar)?.remove()}
 else if(e.mcu==='rp2040'){const c=$('[data-act=code] b',bar);if(c)c.textContent='Edit the script'}}).catch(()=>{});
document.querySelectorAll('[data-go]').forEach(a=>a.addEventListener('click',()=>{if(a.dataset.go)run(a.dataset.go)}));
const hs={'#sim':'sim','#code-edit':'code'};if(hs[location.hash])setTimeout(()=>run(hs[location.hash]),400);
})();
</script>"""


def part_links(c, B, G):
    """Cards near the top of a part or board page: Use in Builder, pin guide, comparisons, 'will it work'."""
    cid, up, cards = c["id"], "../../", []

    def card(shot, title, line, href, primary=False):
        cards.append(f'<a class="qcard{" primary" if primary else ""}" href="{href}"><img src="{up}assets/tools/{shot}-320.webp" alt="" width="96" height="60" loading="lazy" decoding="async">'
                     f'<span><b>{E(title)}</b><small>{E(line)}</small></span></a>')
    card("builder", "Use it in the Builder", f"Add the {c['name']} to a 3D circuit and wire it", f"{up}build/?add={cid}", True)
    S = G.S
    if c["category"] == "board":
        if cid in S.get("boards_with_pins", ()):
            card("pins", "Which pins can I use?", "Safe pins, pins to avoid, filters by job", f"{up}pins/{cid}/")
            for slug_, title, ids in S.get("compare", []):
                if cid in ids:
                    card("compare", "Compare it", title, f"{up}compare/{slug_}/")
                    break
        card("plan", "Plan a build on it", "Pick parts, get checked pins and a sketch", f"{up}plan/?board={cid}")
    else:
        card("compat", "Will it work with my board?", "Voltage, logic level and what to change", f"{up}compat/?part={cid}")
        bs = S.get("by_part", {}).get(cid, [])
        if bs:
            card("wiring", "Wiring guide", f"With the {S['by_id'][bs[0]]['name']}: every wire checked", f"{up}wire/{S['slug'](cid, bs[0])}/")
        card("plan", "Plan a build with it", "Pick a board, get pins and a sketch", f"{up}plan/?parts={cid}")
    return f'<nav class="qlinks" aria-label="Next steps">{"".join(cards)}</nav>'
