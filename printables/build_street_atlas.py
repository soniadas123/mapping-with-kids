"""Build the Science in the Neighbourhood booklet.

Part 1, My Street Atlas: children make five maps of their own street.
Part 2, Follow the Journey: they follow water, rubbish, electricity and food.

Writes street-atlas.html (12 pages) and prints it to a PDF with Microsoft Edge.

Run from the project folder:
    python printables/build_street_atlas.py

To change the words, edit MAPS, JOURNEYS or the page functions and run again.
"""

import subprocess
from pathlib import Path

HERE = Path(__file__).parent
HTML = HERE / "street-atlas.html"
PDF = HERE.parent / "docs" / "downloads" / "science-in-the-neighbourhood.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Small line drawings (drawn on a 24 x 24 grid)
ICONS = {
    "home": "<path d='M3 12l9-8 9 8M5 10.5V20h14v-9.5M10 20v-5h4v5'/>",
    "sound": "<path d='M4 9.5h3.5L12 5.5v13l-4.500-4H4zM15 9.500a4 4 0 0 1 0 5M17.500 7a8 8 0 0 1 0 10'/>",
    "tree": "<circle cx='12' cy='9' r='6'/><path d='M12 9v12M12 13l3-2.500'/>",
    "water": "<path d='M12 3C12 3 5 11 5 15a7 7 0 0 0 14 0C19 11 12 3 12 3z'/>",
    "shade": "<circle cx='12' cy='12' r='4'/><path d='M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2'/>",
    "rubbish": "<path d='M5 7h14M9 7V4h6v3M6.5 7l1 14h9l1-14M10 11v6M14 11v6'/>",
    "electricity": "<path d='M13 2L4 14h7l-1 8 10-13h-7l1-7z'/>",
    "food": "<circle cx='12' cy='14' r='7.500'/><path d='M12 7V3M12 7l-4-2M12 7l4-2'/>",
    # Used only as starting pictures on the journey pages
    "tap": "<path d='M3 8h11a4 4 0 0 1 4 4v2h-4v-1.500a1 1 0 0 0-1-1H3zM9 8V4.500M6 4.500h6M16 17v1M16 20v1'/>",
    "switch": "<rect x='5' y='3' width='14' height='18' rx='2'/><rect x='9' y='7' width='6' height='10' rx='1'/><path d='M9 12h6'/>",
}

# Part 1: title, icon, idea, steps, science question
MAPS = [
    ("1. My street map", "home",
     "A map shows a place from above, the way a bird sees it.",
     "Draw your home first and write \"My home\", not your address. Then add the road, the buildings and the places "
     "you know. Find out where the sun rises: that is <b>east</b>. Facing "
     "east, <b>north</b> is on your left. Draw a north arrow.",
     "What does a bird see that you cannot see from the ground?"),
    ("2. Sound map", "sound",
     "A map can show things you cannot see.",
     "Stand or sit in one safe spot. Stay quiet for two minutes and listen. "
     "You are in the middle. Draw a small picture for each sound, on the "
     "side it came from. Loud and near goes close to you, faint and far goes "
     "near the edge.",
     "Which sounds come from nature, and which come from people?"),
    ("3. Tree map", "tree",
     "Trees give shade, food and homes to many living things.",
     "Draw your street again, then draw a circle for every tree: a big "
     "circle for a big tree, a small one for a small tree. Add an F for "
     "flowers or fruit, and an N for a nest.",
     "Who lives in, eats from or visits the biggest tree?"),
    ("4. Water map", "water",
     "Rain always runs downhill, even on a street that looks flat.",
     "Draw your street again. Mark water tanks, taps, drains and places "
     "where puddles form. Then draw arrows to show which way the rain runs.",
     "Where is the lowest place on your street? How do you know?"),
    ("5. Shade map", "shade",
     "Shadows move during the day because the Earth is turning.",
     "Draw your street again. Go out in the morning, at noon and in the "
     "evening. Each time, colour the shady places with the colour in the "
     "key.",
     "When is the shade smallest? Where would you plant a new tree?"),
]
MAP_KEYS = {
    "home": ["", "", "", ""],
    "tree": ["Big tree", "Small tree", "F: flowers or fruit", "N: nest"],
    "water": ["Tank or tap", "Drain", "Puddle", "Arrow: rain runs this way"],
    "shade": ["Morning: yellow", "Noon: orange", "Evening: purple"],
}

# Part 2: title, how to follow it, starting picture, start box, six questions
JOURNEYS = [
    ("6. The journey of water", "tap", 3,
     "Start at the tap in box 3. Work <b>back</b> to box 1 to find where the "
     "water came from. Then go <b>on</b> to box 6 to find where it goes.",
     ["Where was the water first?", "How did it get to your home?",
      "Your tap", "What do you use it for?",
      "Where does the drain take it?", "Where does it end up?"]),
    ("7. The journey of rubbish", "rubbish", 1,
     "Start at the bin in box 1 and follow the rubbish, step by step.",
     ["Your bin", "Who takes it away?", "Where do they take it?",
      "How is it sorted?", "What can it turn into?",
      "What happens to the rest?"]),
    ("8. The journey of electricity", "switch", 1,
     "Start at the switch in box 1 and follow the wires <b>back</b>, all the "
     "way to the place where electricity is made.",
     ["Your switch", "Where do the wires enter your building?",
      "What carries the wires along your street?",
      "Where do those wires come from?",
      "What carries electricity over a long way?",
      "Where is it made, and from what?"]),
    ("9. The journey of food", "food", 1,
     "Choose one vegetable or fruit from your kitchen. Follow it "
     "<b>back</b> to the place where it grew.",
     ["My food is:", "Who sold it to you?", "Where did they buy it?",
      "How did it travel?", "Where did it grow?",
      "What did the plant need to grow?"]),
]


# Added to the footer of every page that shows the child's own street
PRIVATE = " &middot; <b>Private: keep this map at home</b>"


def icon(name, size=8):
    return (f"<svg style='width:{size}mm;height:{size}mm' viewBox='0 0 24 24' "
            "fill='none' stroke='#111' stroke-width='1.5' "
            "stroke-linecap='round' stroke-linejoin='round'>"
            f"{ICONS[name]}</svg>")


def page(part, body):
    return (f"<div class='page'>{body}"
            f"<p class='footer'>Science in the Neighbourhood &middot; {part}"
            "</p></div>")


def heading(title, name):
    return f"<div class='head'><h1>{title}</h1>{icon(name, 13)}</div>"


def key_box(labels):
    rows = "".join(f"<div class='keyrow'><span class='swatch'></span>"
                   f"<span class='label'>{label}</span></div>"
                   for label in labels)
    return f"<div class='key'><b>Key</b>{rows}</div>"


def first_page():
    maps = "".join(f"<li>{m[0].split('. ')[1]}</li>" for m in MAPS)
    journeys = "".join(f"<li>{j[0].split('. ')[1]}</li>" for j in JOURNEYS)
    return page("Mapping with Kids", f"""
      <h1 class='title'>Science in the Neighbourhood</h1>
      <p class='sub'>Map your street, then follow where things come from and
      where they go. Ages 8+.</p>
      <p>This book belongs to <span class='line'></span> (first name only)</p>
      <div class='box'>
        <h2>Part 1: My Street Atlas</h2>
        <p>An atlas is a book of maps. Make five maps of your own street.</p>
        <ol>{maps}</ol>
      </div>
      <div class='box'>
        <h2>Part 2: Follow the Journey</h2>
        <p>Pick something on your street. Where did it come from? Where does
        it go next? Then put every journey on one big map.</p>
        <ol start='6'>{journeys}<li>My big journey map</li></ol>
      </div>
      <div class='box'>
        <h2>How to use this book</h2>
        <p><b>You need</b> a pencil, colour pencils and a grown-up to explore
        with.</p>
        <p><b>Take your time.</b> One page a day, or one page a week, is
        fine.</p>
        <p><b>Guess first.</b> Scientists make a guess, then look for the
        answer. A wrong guess is a good start.</p>
      </div>
      <div class='box private'>
        <h2>Keep it private</h2>
        <p>Your home address and your school's name and address are
        <b>personal information</b>. Do not write them on your maps: write
        "My home" and "My school" instead. Leave out house numbers, phone
        numbers and full names. Keep your maps at home, and never post them
        online or give them to someone you do not know.</p>
      </div>
      <div class='box'>
        <h2>Stay safe</h2>
        <p>Always explore with a grown-up. Look, but do not touch drains,
        wires, electric poles or rubbish. Keep away from traffic. Never look
        straight at the sun.</p>
      </div>""")


def map_page(title, name, idea, steps, question):
    if name == "sound":
        # Rings for near, further and far, with the child in the middle
        inside = """<svg class='rings' viewBox='0 0 180 150' fill='none'
          stroke='#555' stroke-width='0.5' stroke-dasharray='2 1.500'>
          <circle cx='90' cy='75' r='24'/><circle cx='90' cy='75' r='47'/>
          <circle cx='90' cy='75' r='70'/>
          <circle cx='90' cy='75' r='6.500' stroke='#111'
            stroke-dasharray='none'/>
          <g fill='#111' stroke='none' font-size='4' text-anchor='middle'>
            <text x='90' y='76.400'>Me</text>
            <text x='90' y='55.500'>near</text>
            <text x='90' y='32.500'>further</text>
            <text x='90' y='9.500'>far</text></g></svg>"""
    else:
        inside = key_box(MAP_KEYS[name])
    return page("Part 1: My Street Atlas" + PRIVATE, f"""
      {heading(title, name)}
      <p class='sub'>{idea}</p>
      <p>{steps}</p>
      <div class='frame'>{inside}</div>
      <div class='box'><p><b>Think like a scientist:</b> {question}</p>
      <p class='write'></p></div>""")


def journey_page(title, name, start, steps, questions):
    boxes = []
    for number, question in enumerate(questions, start=1):
        is_start = number == start
        picture = icon(name, 24) if is_start else ""
        tag = "<span class='start'>Start here</span>" if is_start else ""
        boxes.append(f"<div class='step{' first' if is_start else ''}'>"
                     f"<p><b>{number}.</b> {question}</p>{tag}"
                     f"<div class='picture'>{picture}</div></div>")
    arrow = "<div class='arrow'>&#8594;</div>"
    return page("Part 2: Follow the Journey", f"""
      {heading(title, name if name in ('rubbish', 'food') else
               {'tap': 'water', 'switch': 'electricity'}[name])}
      <p>{steps} Draw a picture in each empty box.</p>
      <div class='steps'>{arrow.join(boxes[:3])}</div>
      <div class='turn'><span>&#8595;</span> Go on to box 4</div>
      <div class='steps'>{arrow.join(boxes[3:])}</div>
      <div class='box'>
        <p><b>My guess.</b> The step I am least sure about is:</p>
        <p class='write'></p>
      </div>
      <div class='box'>
        <p><b>I found out</b> (ask a grown-up, look in a book, or go and
        look):</p>
        <p class='write'></p><p class='write'></p>
      </div>""")


def big_map_page():
    return page("Part 2: Follow the Journey" + PRIVATE, f"""
      {heading('10. My big journey map', 'home')}
      <p class='sub'>Now put all four journeys on one map.</p>
      <p>Your home is in the middle. Draw the places from your journeys
      around it: near places close to home, far places near the edge. Join
      them to your home with arrows. Use one colour for each journey, and
      colour the key to match.</p>
      <div class='frame'>
        <div class='centre'>{icon('home', 20)}<br>My home</div>
        {key_box(['Water', 'Rubbish', 'Electricity', 'Food'])}
      </div>
      <div class='box'><p><b>Think like a scientist:</b> Which journey is the
      longest? Do any of them meet?</p><p class='write'></p></div>""")


def grown_ups_page():
    return page("Mapping with Kids", """
      <h1>For grown-ups</h1>
      <p class='sub'>Answers differ from place to place, so treat these as a
      guide and find out together.</p>
      <div class='box private'><h2>Keep the maps private</h2>
        <p>Please do not post or send photos of these maps. Together, the
        street, home and school can show where a child lives.</p>
      </div>
      <div class='box'><h2>The journeys</h2>
        <p><b>Water:</b> often a river, lake or borewell, then a treatment
        plant or tanker, a tank and pipes. Used water goes through drains to
        a treatment plant or a septic tank, and may later reach a lake or
        river.</p>
        <p><b>Rubbish:</b> a collector takes it to be sorted. Food scraps can
        become compost. Paper, metal, glass and some plastic can be recycled.
        The rest often goes to a landfill.</p>
        <p><b>Electricity:</b> meter, street poles or underground cables,
        transformer, substation, tall towers, power station. It may be made
        from coal, water, wind, sunlight or nuclear energy.</p>
        <p><b>Food:</b> shop or cart, wholesale market, truck or train, farm.
        Plants need sunlight, water, air and nutrients from the soil.</p>
      </div>
      <div class='box'><h2>The maps</h2>
        <p><b>Water map:</b> watch the street during or just after rain, from
        a safe place. Puddles form in the low spots.</p>
        <p><b>Shade map:</b> shadows are shortest around noon, when the sun
        is highest, and longer in the morning and evening.</p>
      </div>
      <div class='box'><h2>Ways to find out more</h2>
        <p>Talk to the people who know: the vegetable seller, the waste
        collector, or whoever looks after your building's water tank. Then
        look up a place from the journey on an online map together.</p>
      </div>
      <div class='box'><h2>More from Mapping with Kids</h2>
        <p>Free activities and courses:
        <b>soniadas123.github.io/mapping-with-kids</b></p>
        <p>Questions or ideas? Write to <b>sonia.geoai@gmail.com</b></p>
        <p>Free to print and share for personal and classroom use.</p>
      </div>""")


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Nunito Sans', 'Segoe UI', Arial, sans-serif;
       color: #111; }
.page { width: 210mm; height: 297mm; padding: 13mm 14mm 9mm;
        page-break-after: always; overflow: hidden;
        display: flex; flex-direction: column; }
.page:last-child { page-break-after: auto; }
h1 { font-size: 22pt; margin: 0 0 1mm; }
h1.title { font-size: 28pt; }
h2 { font-size: 13pt; margin: 0 0 1mm; }
p, li { font-size: 11.5pt; line-height: 1.4; margin: 1mm 0; }
ol { margin: 0; padding-left: 8mm; }
.sub { font-size: 13pt; margin: 0 0 2mm; }
.head { display: flex; justify-content: space-between; align-items: center; }
.box { border: 1.5px solid #111; border-radius: 4mm; padding: 3mm 5mm;
       margin-top: 4mm; }
.private { border-width: 3px; }
.footer { margin-top: auto; padding-top: 3mm; font-size: 9pt; color: #444; }
.line { display: inline-block; border-bottom: 1.2px solid #111;
        width: 90mm; height: 1em; vertical-align: bottom; }
.write { border-bottom: 1px solid #111; height: 7mm; }
.frame { flex: 1; border: 2px solid #111; border-radius: 3mm;
         position: relative; margin-top: 3mm; }
.rings { position: absolute; inset: 3mm; width: calc(100% - 6mm);
         height: calc(100% - 6mm); }
.key { position: absolute; left: 3mm; bottom: 3mm; width: 62mm;
       background: #fff; border: 1.2px solid #111; border-radius: 2mm;
       padding: 2mm 3mm; font-size: 11pt; }
.keyrow { display: flex; align-items: center; gap: 2mm; margin-top: 1.5mm; }
.swatch { width: 9mm; height: 6mm; border: 1.2px solid #111; flex: none; }
.label { flex: 1; font-size: 10pt; min-height: 6mm; line-height: 6mm;
         border-bottom: 1px dotted #777; }
.centre { position: absolute; left: 50%; top: 45%; text-align: center;
          transform: translate(-50%, -50%); font-size: 11pt; }
.steps { display: flex; align-items: stretch; height: 72mm; margin-top: 3mm; }
.step { flex: 1; border: 1.5px solid #111; border-radius: 3mm;
        padding: 2mm 3mm; display: flex; flex-direction: column; }
.step.first { border-width: 3px; }
.step p { font-size: 10.5pt; line-height: 1.25; margin: 0; }
.start { font-size: 9pt; font-style: italic; }
.picture { flex: 1; display: flex; align-items: center;
           justify-content: center; }
.arrow { width: 9mm; display: flex; align-items: center;
         justify-content: center; font-size: 18pt; }
.turn { font-size: 10pt; margin-top: 2mm; }
.turn span { font-size: 16pt; }
"""


def main():
    pages = [first_page()]
    pages += [map_page(*m) for m in MAPS]
    pages += [journey_page(*j) for j in JOURNEYS]
    pages += [big_map_page(), grown_ups_page()]
    HTML.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<title>Science in the Neighbourhood</title>"
        f"<style>{CSS}</style></head><body>{''.join(pages)}</body></html>",
        encoding="utf-8")
    PDF.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([EDGE, "--headless", "--disable-gpu",
                    "--no-pdf-header-footer", f"--print-to-pdf={PDF}",
                    HTML.resolve().as_uri()], check=True)
    print(f"Wrote {PDF}")


if __name__ == "__main__":
    main()
