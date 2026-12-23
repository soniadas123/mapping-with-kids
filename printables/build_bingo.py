"""Build the Science in the Neighbourhood bingo cards.

Writes science-bingo.html (how to play, Card A, Card B, question journal)
and prints it to a PDF with Microsoft Edge.

Run from the project folder:
    python printables/build_bingo.py

To change a prompt, edit PROMPTS below and run the script again.
"""

import random
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
HTML = HERE / "science-bingo.html"
PDF = HERE.parent / "docs" / "downloads" / "science-in-the-neighbourhood.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Each prompt: (theme, thing to find, question to wonder about)
PROMPTS = [
    ("water", "A water tank on a roof", "Where did this water come from?"),
    ("water", "A storm drain", "Where does the rain go after it falls?"),
    ("water", "A tap", "What is at the other end of the pipe?"),
    ("water", "A borewell or a water tanker", "How deep under the ground is the water?"),
    ("water", "A puddle", "Where does the puddle go when it dries up?"),
    ("water", "A lake or a pond", "Where does its water come from?"),

    ("waste", "A dustbin", "Where does the rubbish go next?"),
    ("waste", "A pile of fallen leaves", "What turns old leaves into soil?"),
    ("waste", "A scrap shop (kabadiwala)", "What will old newspaper become?"),
    ("waste", "A manhole cover", "Where does the water from your bathroom go?"),
    ("waste", "A plastic wrapper on the road", "How long will it stay there?"),

    ("energy", "An electric pole", "Where does the electricity come from?"),
    ("energy", "A solar panel", "How can sunlight make electricity?"),
    ("energy", "A gas cylinder", "What is inside, and where did it come from?"),
    ("energy", "A street light", "What tells it to switch on at night?"),
    ("energy", "A mobile phone tower", "How does your voice travel through the air?"),

    ("living", "A tree with flowers", "Who comes to visit the flowers?"),
    ("living", "A line of ants", "Where are the ants going?"),
    ("living", "A bird's nest", "What did the bird build it with?"),
    ("living", "Moss on a wall", "Why does it grow on this wall and not that one?"),
    ("living", "A butterfly", "What does it eat?"),
    ("living", "A plant growing in a crack", "How did its seed get there?"),

    ("weather", "Your own shadow", "Is it longer in the morning or at noon?"),
    ("weather", "Something moving in the wind", "Which way is the wind blowing?"),
    ("weather", "A crack in a road or wall", "What made it crack?"),
    ("weather", "A slope", "Which way would water run down it?"),
    ("weather", "A cloud with a shape", "Will it rain today? How can you tell?"),
    ("weather", "An interesting stone", "Where did this stone come from?"),

    ("food", "A vegetable cart", "Where did these vegetables grow?"),
    ("food", "A building going up", "What is it made of?"),
    ("food", "A milk packet or milk booth", "How did the milk get here?"),
    ("food", "Something made of wood", "Which tree did it come from?"),
    ("food", "A rusty gate", "Why does iron turn brown?"),
    ("food", "A fruit on a tree", "Is it ripe yet? How can you tell?"),

    ("maps", "A street sign", "Who chooses the names of streets?"),
    ("maps", "The highest place you can walk to", "What can you see from up there?"),
    ("maps", "Where the sun rises", "Which direction is that?"),
    ("maps", "A bus stop", "Where do the buses go?"),
    ("maps", "An old building", "How old is it? How can you tell?"),
    ("maps", "Your home, seen from the street", "Can you draw the way back on a map?"),
]

# One small line drawing for each theme (drawn on a 24 x 24 grid)
ICONS = {
    "water": "<path d='M12 3C12 3 5 11 5 15a7 7 0 0 0 14 0C19 11 12 3 12 3z'/>",
    "waste": "<path d='M5 7h14M9 7V4h6v3M6.5 7l1 14h9l1-14M10 11v6M14 11v6'/>",
    "energy": "<path d='M13 2L4 14h7l-1 8 10-13h-7l1-7z'/>",
    "living": "<path d='M5 19C5 9 12 4 20 4c0 8-5 15-15 15zM5 19l9-9'/>",
    "weather": "<circle cx='12' cy='12' r='4'/><path d='M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2'/>",
    "food": "<path d='M3 11h18a9 8 0 0 1-18 0zM9 7c0-2 2-2 2-4M14 7c0-2 2-2 2-4'/>",
    "maps": "<path d='M12 22s-7-8-7-13a7 7 0 0 1 14 0c0 5-7 13-7 13z'/><circle cx='12' cy='9' r='2.5'/>",
}


def icon(theme):
    return ("<svg class='icon' viewBox='0 0 24 24' fill='none' stroke='#111' "
            "stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'>"
            f"{ICONS[theme]}</svg>")


def pick_cards():
    """Card A and Card B: 24 prompts each, every theme on both cards."""
    rng = random.Random(7)  # fixed seed, so the cards are the same each build
    card_a = []
    for theme in ICONS:
        in_theme = [p for p in PROMPTS if p[0] == theme]
        card_a += rng.sample(in_theme, 3)
    rest = [p for p in PROMPTS if p not in card_a]
    card_a += rng.sample(rest, 24 - len(card_a))

    card_b = [p for p in PROMPTS if p not in card_a]
    card_b += rng.sample(card_a, 24 - len(card_b))
    rng.shuffle(card_a)
    rng.shuffle(card_b)
    return card_a, card_b


def square(prompt):
    theme, find, wonder = prompt
    return (f"<td>{icon(theme)}<div class='find'>{find}</div>"
            f"<div class='wonder'>{wonder}</div><div class='tick'></div></td>")


def card_page(letter, prompts):
    cells = [square(p) for p in prompts]
    centre = ("<td class='free'><div class='find'>FREE</div>"
              "<div class='wonder'>My own question:</div>"
              "<div class='lines'></div><div class='tick'></div></td>")
    cells.insert(12, centre)
    rows = "".join("<tr>" + "".join(cells[r * 5:(r + 1) * 5]) + "</tr>"
                   for r in range(5))
    return f"""
    <div class='page'>
      <div class='head'>
        <h1>Science in the Neighbourhood</h1>
        <div class='card'>Card {letter}</div>
      </div>
      <p class='sub'>Find it. Ask the question. Tick the box.
      Five in a row is BINGO!</p>
      <table class='grid'>{rows}</table>
      <p class='who'>Name <span class='line'></span>
      Started on <span class='line short'></span>
      Finished on <span class='line short'></span></p>
    </div>"""


def how_to_page():
    legend = "".join(f"<span class='legend'>{icon(t)} {label}</span>"
                     for t, label in [("water", "Water"), ("waste", "Waste"),
                                      ("energy", "Energy"),
                                      ("living", "Living things"),
                                      ("weather", "Weather and earth"),
                                      ("food", "Food and materials"),
                                      ("maps", "Maps and places")])
    return f"""
    <div class='page'>
      <h1>Science in the Neighbourhood</h1>
      <p class='sub'>A bingo game for curious explorers, ages 8 and up</p>
      <p>Every street is full of science. Water comes from somewhere and goes
      somewhere. Rubbish goes somewhere. Electricity comes along wires from
      far away. Scientists start by looking closely and asking questions, and
      you can do the same on your own street.</p>

      <div class='box'>
        <h2>How to play</h2>
        <ol>
          <li>Take a card (A or B), a pencil and a grown-up.</li>
          <li>Walk around your street, your building or your park.</li>
          <li>When you find something on the card, stop and ask its
          question. Talk about it, or write a guess in your journal.</li>
          <li>Tick the box only when you have found the thing <b>and</b>
          asked the question.</li>
          <li>Five ticks in a row, across, down or corner to corner, is
          <b>BINGO</b>. Tick every box to become a
          <b>Neighbourhood Scientist</b>.</li>
        </ol>
      </div>

      <div class='box'>
        <h2>Take your time</h2>
        <p>There is no rush. Play over a week or a month. Some things are
        easier to find in the morning, after rain, or on a weekend. Two
        players? One takes Card A, the other takes Card B.</p>
      </div>

      <div class='box'>
        <h2>Stay safe</h2>
        <p>Always explore with a grown-up. Look, but do not touch drains,
        wires, electric poles or rubbish. Keep away from traffic.</p>
      </div>

      <div class='box'>
        <h2>The seven kinds of questions</h2>
        <p class='legends'>{legend}</p>
      </div>

      <p class='footer'>Mapping with Kids &middot;
      soniadas123.github.io/mapping-with-kids</p>
    </div>"""


def journal_page():
    entry = """
      <div class='entry'>
        <div class='entry-text'>
          <p>I saw <span class='line long'></span></p>
          <p>I wondered <span class='line long'></span></p>
          <p class='blank'><span class='line full'></span></p>
          <p>I found out <span class='line long'></span></p>
          <p class='blank'><span class='line full'></span></p>
        </div>
        <div class='draw'>Draw it</div>
      </div>"""
    return f"""
    <div class='page'>
      <h1>My Question Journal</h1>
      <p class='sub'>Pick three squares you wondered about most. To find out
      more, ask a grown-up, look in a book, or go back and look closer.</p>
      {entry * 3}
      <div class='box map'>
        <h2>Map it</h2>
        <p>Draw a simple map of your street. Mark where you found each thing
        with its square's picture.</p>
      </div>
    </div>"""


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Nunito Sans', 'Segoe UI', Arial, sans-serif;
       color: #111; }
.page { width: 210mm; height: 297mm; padding: 14mm 14mm;
        page-break-after: always; overflow: hidden;
        display: flex; flex-direction: column; }
h1 { font-size: 22pt; margin: 0 0 1mm; }
h2 { font-size: 13pt; margin: 0 0 1.5mm; }
p, li { font-size: 11.5pt; line-height: 1.45; margin: 1mm 0; }
ol { margin: 0; padding-left: 6mm; }
.sub { font-size: 12pt; margin: 0 0 4mm; }
.box { border: 1.5px solid #111; border-radius: 4mm; padding: 3mm 5mm;
       margin-top: 4mm; }
.legends { display: flex; flex-wrap: wrap; gap: 2mm 6mm; }
.legend { display: inline-flex; align-items: center; gap: 1.5mm;
          font-size: 11pt; }
.legend .icon { width: 6mm; height: 6mm; position: static; }
.footer { margin-top: auto; font-size: 9pt; color: #444; }
.head { display: flex; justify-content: space-between; align-items: center; }
.card { border: 2px solid #111; border-radius: 3mm; padding: 1mm 4mm;
        font-size: 14pt; font-weight: bold; }
.grid { border-collapse: collapse; table-layout: fixed; width: 182mm;
        margin: 0 auto; }
.grid td { border: 1.5px solid #111; width: 36.4mm; height: 45mm;
           vertical-align: top; padding: 2mm; position: relative; }
.grid .icon { width: 7mm; height: 7mm; display: block; margin-bottom: 1mm; }
.find { font-weight: bold; font-size: 10pt; line-height: 1.2; }
.wonder { font-style: italic; font-size: 9pt; line-height: 1.2;
          margin-top: 1.2mm; }
.free .find { font-size: 14pt; margin-top: 2mm; }
.free .lines { border-bottom: 1px solid #111; height: 6mm;
               margin-right: 8mm; }
.tick { position: absolute; right: 2mm; bottom: 2mm; width: 6mm;
        height: 6mm; border: 1.5px solid #111; border-radius: 1mm; }
.who { margin-top: 5mm; font-size: 11pt; }
.line { display: inline-block; border-bottom: 1.2px solid #111;
        width: 60mm; height: 1em; vertical-align: bottom; }
.line.short { width: 32mm; }
.entry { display: flex; gap: 4mm; border: 1.5px solid #111;
         border-radius: 4mm; padding: 3mm 4mm; margin-top: 4mm; }
.entry-text { flex: 1; }
.entry-text p { margin: 2.5mm 0; }
.line.long { width: 85mm; }
.line.full { width: 108mm; }
.draw { width: 55mm; border: 1.2px dashed #555; border-radius: 3mm;
        font-size: 9pt; color: #555; padding: 1.5mm 2mm; }
.box.map { flex: 1; }
"""


def main():
    card_a, card_b = pick_cards()
    pages = [how_to_page(), card_page("A", card_a), card_page("B", card_b),
             journal_page()]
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
