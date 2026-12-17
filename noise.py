"""Add reproducible noise to English text while preserving punctuation."""

import argparse
import random
import re
import sys
from pathlib import Path


KEYS = {
    key: (x + offset, y)
    for y, (row, offset) in enumerate(
        [("qwertyuiop", 0), ("asdfghjkl", 0.25), ("zxcvbnm", 0.75)]
    )
    for x, key in enumerate(row)
}
NEIGHBORS = {
    key: [other for other, (u, v) in KEYS.items()
          if 0 < (x - u) ** 2 + (y - v) ** 2 <= 1.6]
    for key, (x, y) in KEYS.items()
}
WORDS = """banana spaceship violin cactus penguin waterfall trumpet hammock
pineapple telescope rainbow volcano octopus bicycle cinnamon castle
umbrella jellyfish glacier pancake giraffe coconut lantern mushroom
pirate balloon zebra dolphin broccoli comet squirrel harp""".split()


def sample_positions(size, level, rng):
    if not 0 <= level <= 1:
        raise ValueError("level must be between 0 and 1")
    return set(rng.sample(range(size), round(size * level)))


def match_case(word, original):
    if original.isupper():
        return word.upper()
    if original.istitle():
        return word.capitalize()
    return word


def char_noise(text, level, seed):
    """Select a fraction of English letters as edit starts, without overlap."""
    rng = random.Random(seed)
    letters = [m.start() for m in re.finditer("[a-zA-Z]", text)]
    selected = {letters[i] for i in sample_positions(len(letters), level, rng)}
    chars = list(text)
    for i in sorted(selected):
        letter = text[i]
        actions = ["replace", "delete"]
        if (i + 1 < len(text) and i + 1 not in selected
                and text[i + 1].lower() in KEYS and text[i + 1] != letter):
            actions.append("swap")
        action = rng.choice(actions)
        if action == "swap":
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
        elif action == "delete":
            chars[i] = ""
        else:
            chars[i] = match_case(rng.choice(NEIGHBORS[letter.lower()]), letter)
    return "".join(chars)


def word_noise(text, level, seed):
    """Replace sampled runs of English letters, leaving separators intact."""
    rng = random.Random(seed)
    parts = re.split("([a-zA-Z]+)", text)
    for i in sorted(sample_positions(len(parts) // 2, level, rng)):
        pos = 2 * i + 1
        original = parts[pos]
        choices = [word for word in WORDS if word != original.lower()]
        parts[pos] = match_case(rng.choice(choices), original)
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--type", choices=("char", "word"), required=True)
    parser.add_argument("--level", type=float, required=True)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if not 0 <= args.level <= 1:
        parser.error("--level must be between 0 and 1")
    transform = char_noise if args.type == "char" else word_noise
    text = args.file.read_text(encoding="utf-8-sig")
    sys.stdout.write(transform(text, args.level, args.seed))


if __name__ == "__main__":
    main()
