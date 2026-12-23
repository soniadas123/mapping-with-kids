"""Make the "Look inside" pictures for the website from the finished PDFs.

Saves every page of each book as a small greyscale picture in
docs/images/previews/<book>/. Run it again after rebuilding a PDF:
    python printables/make_previews.py

If a book gains or loses a page, also update the list of pictures on its page
in docs/activities/.
"""

from pathlib import Path

import pymupdf

DOCS = Path(__file__).parent.parent / "docs"
BOOKS = ["map-skills-colouring-book", "science-in-the-neighbourhood"]
DPI = 100  # an A4 page becomes about 830 x 1170 pixels


def main():
    for book in BOOKS:
        folder = DOCS / "images" / "previews" / book
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("page-*.png"):
            old.unlink()
        with pymupdf.open(DOCS / "downloads" / f"{book}.pdf") as pdf:
            for number, page in enumerate(pdf, start=1):
                picture = page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)
                picture.save(folder / f"page-{number:02d}.png")
            print(f"{book}: {len(pdf)} pictures")


if __name__ == "__main__":
    main()
