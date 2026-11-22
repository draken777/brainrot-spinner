"""Writes gallery.html: every brainrot's 3D preview (from previews/), in build order, with the
ones not built yet shown as empty cards. Run with plain Python after rendering previews."""
import base64
import io
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "..", "..", "src", "ReplicatedStorage", "Shared", "Config", "Brainrots")
ORDER = ["Secret", "Mythic", "Legendary", "Epic", "Rare", "Common"]  # build order, best first
FIRST = "tung_tung_tung_sahur"  # the test model, built before the numbered ones


def brainrots():
    result = []
    for rarity in ORDER:
        text = open(os.path.join(CONFIG, rarity + ".luau"), encoding="utf-8").read()
        for id_, name in re.findall(r'id = "([^"]+)",\s*displayName = "([^"]+)"', text):
            result.append((id_, name, rarity))
    first = [b for b in result if b[0] == FIRST]
    return first + [b for b in result if b[0] != FIRST]


def picture(id_):
    path = os.path.join(HERE, "previews", id_ + ".png")
    if not os.path.exists(path):
        return None
    image = Image.open(path).convert("RGBA").crop((90, 40, 550, 600)).resize((300, 365))
    flat = Image.new("RGB", image.size, (255, 255, 255))
    flat.paste(image, mask=image.getchannel("A"))
    buffer = io.BytesIO()
    flat.save(buffer, "JPEG", quality=84)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def card(index, id_, name, rarity):
    src = picture(id_)
    number = "Test" if id_ == FIRST else f"{index}/46"
    art = f'<img src="{src}" alt="{name} 3D model" loading="lazy">' if src else '<div class="todo">Not built yet</div>'
    state = "" if src else " pending"
    return (f'<article class="card{state}"><div class="art">{art}</div><div class="meta">'
            f'<span class="num">{number}</span><h2>{name}</h2>'
            f'<span class="chip {rarity.lower()}">{rarity}</span></div></article>')


def main():
    items = brainrots()
    cards, built, index = [], 0, 0
    for id_, name, rarity in items:
        if id_ != FIRST:
            index += 1
        if os.path.exists(os.path.join(HERE, "previews", id_ + ".png")):
            built += 1
        cards.append(card(index, id_, name, rarity))
    template = open(os.path.join(HERE, "gallery_template.html"), encoding="utf-8").read()
    page = (template.replace("{{BUILT}}", str(built)).replace("{{TOTAL}}", str(len(items)))
            .replace("{{CARDS}}", "\n".join(cards)))
    with open(os.path.join(HERE, "gallery.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print(f"gallery.html: {built}/{len(items)} built")


if __name__ == "__main__":
    main()
