"""Saves the app as plain web pages, so that everybody can open it without installing anything.

Run it with: python -m scripts.build_demo some/folder
The pages show the recorded runs. A free web space for files cannot run an AI model.
"""

import sys
from pathlib import Path

from opslens import model, reviews, web


def page_name(path: str) -> str:
    """Turn an address of the app into the name of a file, for example INC-001.html."""
    return "index.html" if path == "/" else f"{path.rsplit('/', 1)[1]}.html"


def build(folder: Path) -> None:
    web.app.jinja_env.globals["demo"] = True
    # My own notes and my own computer have no place on a public page.
    reviews.load = lambda incident_id: []
    model.is_ready = lambda: False

    paths = ["/", "/results", *(f"/incident/{i}" for i in web.DRAFTS | web.HELD_OUT)]
    browser = web.app.test_client()
    folder.mkdir(parents=True, exist_ok=True)
    for path in paths:
        text = browser.get(path).text
        for target in paths:
            text = text.replace(f'href="{target}"', f'href="{page_name(target)}"')
        text = text.replace('href="/static/style.css"', 'href="style.css"')
        (folder / page_name(path)).write_text(text, encoding="utf-8")
    style = Path(web.app.static_folder) / "style.css"
    (folder / "style.css").write_text(style.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"{len(paths)} pages in {folder}")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
