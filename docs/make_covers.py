#!/usr/bin/env python3
"""
make_covers.py - draws the cover of every tool, all in the same style

On the left name and purpose, on the right a real picture, the real answer of
the program, or the chain of its key steps. If I change a sentence in covers.json
I just run this again.

Author: Dino Baldi - MIT license
"""
import json
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH, HEIGHT, SPLIT = 1280, 420, 640
COLOURS = {"1-capture": "#ffb454", "2-live": "#ff7a90", "3-prepare": "#7fd1ae", "4-process": "#c79bff",
           "5-measure": "#6cb6ff", "6-present": "#ffd86b", "7-sky": "#8fd3ff"}
ITALIAN = {"1-capture": "riprese", "2-live": "diretta", "3-prepare": "preparazione", "4-process": "elaborazione",
           "5-measure": "misure", "6-present": "presentazione", "7-sky": "cielo"}
SANS = ("/System/Library/Fonts/Avenir Next.ttc", "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
MONO = ("/System/Library/Fonts/Menlo.ttc", "C:/Windows/Fonts/consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")


def font(size, family=SANS):
    for path in family:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def wrap(draw, text, letters, width):
    lines, line = [], ""
    for word in text.split():
        longer = f"{line} {word}".strip()
        if draw.textlength(longer, font=letters) > width and line:
            lines.append(line)
            line = word
        else:
            line = longer
    return lines + [line]


def background(name):
    """Night blue with a few stars; the seed is the name, so it never changes."""
    image = Image.new("RGB", (WIDTH, HEIGHT), "#0d1220")
    draw, sky = ImageDraw.Draw(image), random.Random(name)
    for _ in range(130):
        x, y, light = sky.randrange(WIDTH), sky.randrange(HEIGHT), sky.randrange(35, 120)
        r = sky.choice((0, 0, 0, 1))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(light, light, light + 25))
    return image


def panel_picture(image, path):
    """The picture fills the right half, keeping its proportions."""
    picture = Image.open(path).convert("RGB")
    box = (WIDTH - SPLIT, HEIGHT)
    if picture.width / picture.height > 1.25:       # wide: show it whole
        zoom = min((box[0] - 40) / picture.width, (box[1] - 40) / picture.height)
    else:                                           # tall: fill the width a little, cut above and below
        zoom = max(box[1] / picture.height, 400 / picture.width)
    picture = picture.resize((round(picture.width * zoom), round(picture.height * zoom)), Image.LANCZOS)
    if picture.height > box[1]:
        top = (picture.height - box[1]) // 2
        picture = picture.crop((0, top, picture.width, top + box[1]))
    image.paste(picture, (SPLIT + (box[0] - picture.width) // 2, (box[1] - picture.height) // 2))


def panel_terminal(draw, lines):
    left, top, right, bottom = SPLIT + 10, 34, WIDTH - 24, HEIGHT - 34
    draw.rounded_rectangle((left, top, right, bottom), 12, fill="#05070c", outline="#2a3348", width=2)
    for i, colour in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        draw.ellipse((left + 16 + i * 20, top + 14, left + 27 + i * 20, top + 25), fill=colour)
    size = 17
    while size > 9 and max(draw.textlength(t, font=font(size, MONO)) for t in lines) > right - left - 32:
        size -= 1
    space = min(size * 1.7, (bottom - top - 60) / len(lines))
    for i, line in enumerate(lines):
        draw.text((left + 16, top + 42 + i * space), line, font=font(size, MONO),
                  fill="#8ff0a4" if line.startswith("$") else "#d5dbe8")


def panel_steps(draw, steps, colour):
    left, right, gap = SPLIT + 30, WIDTH - 40, 12
    tall = (HEIGHT - 60 - gap * (len(steps) - 1)) / len(steps)
    letters = font(min(24, int(tall * 0.42)))
    for i, step in enumerate(steps):
        y = 30 + i * (tall + gap)
        draw.rounded_rectangle((left, y, right, y + tall), 10, fill="#161e31", outline="#2f3b57", width=2)
        middle = y + tall / 2
        draw.ellipse((left + 14, middle - 15, left + 44, middle + 15), fill=colour)
        draw.text((left + 29, middle), str(i + 1), font=font(18), fill="#0d1220", anchor="mm")
        draw.text((left + 60, middle), step, font=letters, fill="#e8ecf5", anchor="lm")


def make(tool, data, italian=False):
    group, name = tool.split("/")
    label = ITALIAN[group] if italian else group.split("-", 1)[1]
    if italian:
        data = {**data, **data["it"]}       # the output of the programs stays in English
    colour = COLOURS[group]
    image = background(tool)
    draw = ImageDraw.Draw(image)
    if "steps" in data:
        panel_steps(draw, data["steps"], colour)
    elif "terminal" in data:
        panel_terminal(draw, data["terminal"])
    else:
        panel_picture(image, os.path.join(HERE, "samples", name + ".jpg"))
        draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 8, HEIGHT), fill=colour)
    draw.text((48, 58), label.upper(), font=font(20), fill=colour)
    size = 58
    while draw.textlength(name, font=font(size)) > SPLIT - 90:
        size -= 2
    draw.text((46, 92), name, font=font(size), fill="#ffffff")
    for i, line in enumerate(wrap(draw, data["tagline"], font(26), SPLIT - 100)):
        draw.text((48, 188 + i * 36), line, font=font(26), fill="#c3cbdc")
    draw.text((48, HEIGHT - 52), "smart-telescope-scripts  ·  Dino Baldi", font=font(17), fill="#7f8aa3")
    image.save(os.path.join(HERE, "covers", *["it"] * italian, name + ".png"), optimize=True)


def collection(names, italian=False):
    """The cover of the main page: a wall with the covers of all the tools."""
    image = background("collection")
    draw = ImageDraw.Draw(image)
    columns, wide = 5, 126
    tall = round(wide * HEIGHT / WIDTH)
    for i, name in enumerate(names):
        with Image.open(os.path.join(HERE, "covers", *["it"] * italian, name + ".png")) as cover:
            small = cover.convert("RGB").resize((wide, tall), Image.LANCZOS)
        image.paste(small, (WIDTH - columns * (wide + 6) - 8 + i % columns * (wide + 6), 46 + i // columns * (tall + 6)))
    for i, word in enumerate(("smart", "telescope", "scripts")):
        draw.text((46, 40 + i * 68), word, font=font(62), fill="#ffffff")
    text = "strumenti per sfruttare di più le tue notti" if italian else "tools to get more out of your nights"
    draw.text((48, 266), f"{len(names)} {text}", font=font(25), fill="#c3cbdc")
    draw.text((48, HEIGHT - 52), "Dino Baldi  ·  " + ("licenza MIT" if italian else "MIT license"), font=font(17), fill="#7f8aa3")
    image.save(os.path.join(HERE, "covers", *["it"] * italian, "collection.png"), optimize=True)


if __name__ == "__main__":
    with open(os.path.join(HERE, "covers.json"), encoding="utf-8") as f:
        covers = json.load(f)
    os.makedirs(os.path.join(HERE, "covers", "it"), exist_ok=True)
    for italian in (False, True):
        for tool, data in covers.items():
            make(tool, data, italian)
        collection([tool.split("/")[1] for tool in covers], italian)
    print(2 * (len(covers) + 1), "covers")
