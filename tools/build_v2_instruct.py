"""Deterministic builder for sixcat/data/v2_instruct.jsonl (challenge-v2 Instruct).

Twenty original prompts. Every item carries three to six machine-checkable
constraints and ships with a reference response in this file; the
builder refuses to write the data file unless each reference satisfies every
constraint of its item. That proves each item is satisfiable (the v1 set
inherits one IFEval item that no response can pass).

References are never written to the data file and are never shown to a model.

    python tools/build_v2_instruct.py            # rewrite the data file
    python tools/build_v2_instruct.py --check    # fail if the file differs
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

OUT = ROOT / "sixcat" / "data" / "v2_instruct.jsonl"

DEFS = ("A \"line\" means a non-blank line of your response, and a \"word\" means a run of characters "
        "separated by spaces. ")

# (key, prompt, [(instruction_id, kwargs), ...], reference response)
ITEMS: list[tuple[str, str, list[tuple[str, dict]], str]] = [
    ("i01",
     "Write a product description for a reusable steel water bottle. " + DEFS +
     "Your response must have exactly 5 lines, and every line must have exactly 6 words. "
     "Do not use any uppercase letters. Do not use any commas. Include the word \"steel\".",
     [("v2:line_count", {"relation": "exactly", "n": 5}),
      ("v2:words_per_line", {"relation": "exactly", "n": 6}),
      ("v2:no_uppercase", {}),
      ("punctuation:no_comma", {}),
      ("keywords:existence", {"keywords": ["steel"]})],
     "this bottle keeps water cold longer\n"
     "made from strong brushed steel walls\n"
     "the lid seals tight every time\n"
     "it fits most car cup holders\n"
     "refill it and skip plastic waste"),

    ("i02",
     "Write a poem about the harvest season. " + DEFS +
     "It must have exactly 7 lines, and the first letters of the lines, read from top to bottom, "
     "must spell HARVEST. Every line must have at most 8 words and must end with a period. "
     "Do not use the words \"autumn\" or \"fall\" anywhere, not even inside a longer word.",
     [("v2:acrostic", {"word": "HARVEST"}),
      ("v2:line_count", {"relation": "exactly", "n": 7}),
      ("v2:words_per_line", {"relation": "at most", "n": 8}),
      ("v2:line_endings", {"suffix": "."}),
      ("keywords:forbidden_words", {"forbidden_words": ["autumn", "fall"]})],
     "Heavy apples bend the orchard boughs.\n"
     "A cold wind combs the yellow grass.\n"
     "Red leaves gather by the gate.\n"
     "Vines dry slowly on the stone.\n"
     "Every field is cut and bare.\n"
     "Smoke lifts from a distant chimney.\n"
     "The year exhales and settles down."),

    ("i03",
     "Describe a garden in seven short lines. A \"line\" means a non-blank line of your "
     "response, and a \"word\" means a run of characters separated by spaces. Line 1 must have "
     "exactly 1 word, line 2 exactly 2 words, and so on, with line 7 having exactly 7 words, "
     "so there are exactly 7 lines. The first letters of the lines, read from top to bottom, "
     "must spell SPRINGS (letter case does not matter). Do not use the letter a or the letter "
     "A anywhere in the response.",
     [("v2:word_count_sequence", {"counts": [1, 2, 3, 4, 5, 6, 7]}),
      ("v2:acrostic", {"word": "SPRINGS"}),
      ("v2:forbidden_chars", {"chars": "aA"})],
     "Sunlight\n"
     "Pink blooms\n"
     "Roses bloom red\n"
     "Ivy climbs green trellis\n"
     "Nothing stirs but humming bees\n"
     "Green stems drip with morning dew\n"
     "Soft sunlight brightens every bloom before dusk"),

    ("i04",
     "Explain what a hash table is. " + DEFS +
     "Your response must be exactly 40 words long and must consist of exactly 2 sentences. "
     "Include both of the words \"bucket\" and \"collision\". Do not use any digits.",
     [("v2:word_count", {"relation": "exactly", "n": 40}),
      ("length_constraints:number_sentences", {"relation": "at least", "num_sentences": 2}),
      ("length_constraints:number_sentences", {"relation": "less than", "num_sentences": 3}),
      ("keywords:existence", {"keywords": ["bucket", "collision"]}),
      ("v2:forbidden_chars", {"chars": "0123456789"})],
     "A hash table stores key value pairs by running each key through a function that picks a "
     "bucket in an array. When two keys land in one bucket a collision occurs and the table "
     "resolves it by chaining or probing."),

    ("i05",
     "Give five tips for getting better rest at night. " + DEFS +
     "Write exactly 5 lines, one tip per line. The first line must have exactly 3 words, and each "
     "later line must have exactly one more word than the line before it. Use no uppercase "
     "letters and no punctuation marks of any kind. Do not use the word \"sleep\".",
     [("v2:line_count", {"relation": "exactly", "n": 5}),
      ("v2:word_ladder", {"start": 3, "step": 1}),
      ("v2:no_uppercase", {}),
      ("v2:forbidden_chars", {"chars": ".,;:!?'\"-()"}),
      ("keywords:forbidden_words", {"forbidden_words": ["sleep"]})],
     "dim the lights\n"
     "keep your room cool\n"
     "put the phone away early\n"
     "avoid heavy meals late at night\n"
     "wake at the same hour every morning"),

    ("i06",
     "Write one sentence about sailors. " + DEFS +
     "The sentence must be exactly 8 words long, every word must begin with the letter s, and the "
     "sentence must end with a period. Put it on a single line.",
     [("v2:word_count", {"relation": "exactly", "n": 8}),
      ("v2:alliteration", {"letter": "s"}),
      ("v2:line_count", {"relation": "exactly", "n": 1}),
      ("v2:line_endings", {"suffix": "."})],
     "Seven salty sailors sang sweet songs since sunrise."),

    ("i07",
     "Write a list of questions to ask a mentor. A \"line\" means a non-blank line of your "
     "response, and a \"word\" means a run of characters separated by spaces. Write exactly 6 "
     "lines, where line 1 has exactly 8 words, line 2 exactly 7 words, line 3 exactly 6 words, "
     "line 4 exactly 5 words, line 5 exactly 4 words, and line 6 exactly 3 words. Every line "
     "must end with a question mark. Do not use the letter s or the letter S anywhere in the "
     "response.",
     [("v2:word_count_sequence", {"counts": [8, 7, 6, 5, 4, 3]}),
      ("v2:line_endings", {"suffix": "?"}),
      ("v2:forbidden_chars", {"chars": "sS"})],
     "How did you learn to handle failure well?\n"
     "What daily habit helped you grow kind?\n"
     "Which book or idea changed you?\n"
     "Do you enjoy the work?\n"
     "Would you hire me?\n"
     "Any final advice?"),

    ("i08",
     "Explain how bread rises. A \"line\" means a non-blank line of your response, and a \"word\" "
     "means a run of characters separated by spaces. Write exactly 3 lines, and the whole "
     "response must contain exactly 60 words. Use the lowercase letter z exactly 5 times in "
     "total (an uppercase Z is not counted). Include the word \"yeast\".",
     [("v2:line_count", {"relation": "exactly", "n": 3}),
      ("v2:word_count", {"relation": "exactly", "n": 60}),
      ("v2:char_occurrences", {"char": "z", "n": 5}),
      ("keywords:existence", {"keywords": ["yeast"]})],
     "Yeast eats the sugar in dough and gives off carbon dioxide gas that forms many tiny bubbles of various size.\n"
     "These bubbles push the stretchy gluten network outward so the dough grows larger and the process is amazing to watch\n"
     "A baker shapes the dough and bakes a dozen glazed loaves until the crust turns golden brown with zero flaws."),

    ("i09",
     "Describe a small grocery trip. Your response must be exactly 2 sentences and at most 30 "
     "words. It must contain exactly three whole numbers written with digits (no decimals), and "
     "those three numbers must add up to exactly 100. No other digits may appear anywhere. Do not "
     "use the $ symbol.",
     [("v2:integers_sum", {"count": 3, "total": 100}),
      ("length_constraints:number_sentences", {"relation": "at least", "num_sentences": 2}),
      ("length_constraints:number_sentences", {"relation": "less than", "num_sentences": 3}),
      ("v2:word_count", {"relation": "at most", "n": 30}),
      ("v2:forbidden_chars", {"chars": "$"})],
     "Fruit cost 45 and bread cost 30 this week. Cheese took the remaining 25 of my budget."),

    ("i10",
     "Describe a thunderstorm. " + DEFS +
     "Your response must be a single line of exactly 25 words, and no word may be used more than "
     "once (ignoring capitalization). Do not use any commas. Include the word \"lightning\".",
     [("v2:word_count", {"relation": "exactly", "n": 25}),
      ("v2:unique_words", {}),
      ("v2:line_count", {"relation": "exactly", "n": 1}),
      ("punctuation:no_comma", {}),
      ("keywords:existence", {"keywords": ["lightning"]})],
     "dark clouds gather above quiet hills while distant lightning splits heavy air then rolling "
     "booms shake windows as cold rain hammers every rooftop until dawn"),

    ("i11",
     "Describe a city at night. " + DEFS +
     "Write exactly 3 lines, each with at least 6 words. You must not use the letter e anywhere "
     "in your response, in either uppercase or lowercase. Include the word \"taxi\".",
     [("v2:line_count", {"relation": "exactly", "n": 3}),
      ("v2:words_per_line", {"relation": "at least", "n": 6}),
      ("keywords:letter_frequency", {"letter": "e", "let_relation": "less than", "let_frequency": 1}),
      ("keywords:existence", {"keywords": ["taxi"]})],
     "a taxi hums along a dark and vacant road\n"
     "shop signs glow pink and gold through thin fog\n"
     "a full moon hangs high and still on rooftops"),

    ("i12",
     "Describe a city at dawn. A \"line\" means a non-blank line of your response, and a \"word\" "
     "means a run of characters separated by spaces. Write exactly 4 lines. Every line must "
     "have at least 4 words. On each line, the words must get strictly longer from left to "
     "right: the number of characters in each word (not counting surrounding punctuation) must "
     "be greater than the number for the word before it. Do not use the letters t, h, e in a "
     "row anywhere in the response, not even inside another word.",
     [("v2:increasing_word_length", {}),
      ("v2:line_count", {"relation": "exactly", "n": 4}),
      ("v2:words_per_line", {"relation": "at least", "n": 4}),
      ("keywords:forbidden_words", {"forbidden_words": ["the"]})],
     "Soft light reaches rooftops\n"
     "Bus hums softly downtown\n"
     "A gull cries overhead\n"
     "Warm light spreads everywhere"),

    ("i13",
     "Describe a mineral. A \"line\" means a non-blank line of your response, and a \"word\" means "
     "a run of characters separated by spaces. Write exactly 4 lines with exactly 50 words in "
     "total across the whole response. Use the lowercase letter q exactly 3 times in total (an "
     "uppercase Q is not counted). Do not use any commas. Include the word \"quartz\".",
     [("v2:word_count", {"relation": "exactly", "n": 50}),
      ("v2:char_occurrences", {"char": "q", "n": 3}),
      ("v2:line_count", {"relation": "exactly", "n": 4}),
      ("punctuation:no_comma", {}),
      ("keywords:existence", {"keywords": ["quartz"]})],
     "Pure quartz is a common mineral found in many rocks across the world\n"
     "Its unique crystals form hexagonal prisms that often grow in veins of hot water\n"
     "Clear pieces are valued in jewelry and used in watches and clocks\n"
     "Miners dig it from granite and sandstone deposits near quiet rivers"),

    ("i14",
     "Write a dialogue between a customer and a barista. " + DEFS +
     "It must have exactly 6 lines. The lines must alternate speakers, starting with the "
     "customer: each of the customer's lines must begin with \"Customer:\" and each of the "
     "barista's lines with \"Barista:\". Every line must have at most 10 words, counting the "
     "speaker label as a word. The word \"oat\" must appear, and the very last character of your "
     "response must be a question mark.",
     [("v2:line_count", {"relation": "exactly", "n": 6}),
      ("v2:alternating_prefixes", {"prefixes": ["Customer:", "Barista:"]}),
      ("v2:words_per_line", {"relation": "at most", "n": 10}),
      ("keywords:existence", {"keywords": ["oat"]}),
      ("startend:end_checker", {"end_phrase": "?"})],
     "Customer: Hi, could I get a latte?\n"
     "Barista: Sure, which milk would you like?\n"
     "Customer: Do you have oat milk today?\n"
     "Barista: We do, and it is free.\n"
     "Customer: Great, one large oat latte then.\n"
     "Barista: Coming right up, anything else today?"),

    ("i15",
     "Describe a sunrise. A \"line\" means a non-blank line of your response, and a \"word\" means "
     "a run of characters separated by spaces. Write exactly 5 lines. The first letters of the "
     "lines, read from top to bottom, must spell LIGHT (letter case does not matter). Every "
     "line must have at least 2 words, and the number of characters in each word (not counting "
     "surrounding punctuation) must get strictly larger from left to right on every line. Do "
     "not use any commas.",
     [("v2:increasing_word_length", {}),
      ("v2:acrostic", {"word": "LIGHT"}),
      ("v2:line_count", {"relation": "exactly", "n": 5}),
      ("punctuation:no_comma", {})],
     "Light clouds glowing\n"
     "I see golden hillsides\n"
     "Gold warmth brightens everything\n"
     "Hope rises gracefully\n"
     "Tall trees glisten silently"),

    ("i16",
     "Write a short poem about a night sky. A \"line\" means a non-blank line of your response, "
     "and a \"word\" means a run of characters separated by spaces. Your response must have "
     "exactly 6 lines, and every line must have exactly 7 words. Do not use the letter e or "
     "the letter E anywhere in the response, in either uppercase or lowercase. Do not use any "
     "commas. Include the word \"moon\".",
     [("v2:forbidden_chars", {"chars": "eE"}),
      ("v2:line_count", {"relation": "exactly", "n": 6}),
      ("v2:words_per_line", {"relation": "exactly", "n": 7}),
      ("keywords:existence", {"keywords": ["moon"]}),
      ("punctuation:no_comma", {})],
     "dark sky holds bright stars and moon\n"
     "a cold wind hums on dim hills\n"
     "stars flash as clouds drift slowly past\n"
     "a faint glow fills all of it\n"
     "dust drifts up from old brick roofs\n"
     "a bright moon sails on a vast"),

    ("i17",
     "Write a short email politely declining a meeting invitation. Your response must begin with "
     "exactly \"Dear Ms. Okafor,\" and must end with exactly \"Regards, Sam\". It must have "
     "exactly 3 paragraphs separated by blank lines (the greeting and the sign-off each count as "
     "a paragraph) and at most 70 words in total. Mention Thursday. Do not use the words "
     "\"sorry\" or \"unfortunately\".",
     [("v2:starts_with", {"text": "Dear Ms. Okafor,"}),
      ("startend:end_checker", {"end_phrase": "Regards, Sam"}),
      ("v2:paragraphs", {"n": 3}),
      ("v2:word_count", {"relation": "at most", "n": 70}),
      ("keywords:existence", {"keywords": ["Thursday"]}),
      ("keywords:forbidden_words", {"forbidden_words": ["sorry", "unfortunately"]})],
     "Dear Ms. Okafor,\n\n"
     "Thank you for the invitation to the planning session. I have a prior commitment at that "
     "time and cannot attend, though I would be glad to join if it moves to Thursday.\n\n"
     "Regards, Sam"),

    ("i18",
     "Explain to a young child why things drop to the ground. " + DEFS +
     "Use only words that are at most 5 letters long. Write exactly 3 sentences and at least 25 "
     "words. Do not use the word \"force\".",
     [("v2:max_word_length", {"n": 5}),
      ("length_constraints:number_sentences", {"relation": "at least", "num_sentences": 3}),
      ("length_constraints:number_sentences", {"relation": "less than", "num_sentences": 4}),
      ("length_constraints:number_words", {"relation": "at least", "num_words": 25}),
      ("keywords:forbidden_words", {"forbidden_words": ["force"]})],
     "Big rocks like Earth pull small stuff down to them. That is why a ball you toss up comes "
     "back to your hand. The moon stays near us for the same cause."),

    ("i19",
     "Give two different slogans for a bicycle shop. Separate the two slogans with a line "
     "containing exactly six asterisks (******) and write nothing else. Use no uppercase letters "
     "and no exclamation marks. The two slogans together must have at most 12 words, and the word "
     "\"ride\" must appear.",
     [("combination:two_responses", {}),
      ("v2:no_uppercase", {}),
      ("v2:forbidden_chars", {"chars": "!"}),
      ("v2:word_count", {"relation": "at most", "n": 12}),
      ("keywords:existence", {"keywords": ["ride"]})],
     "ride farther smile wider\n"
     "******\n"
     "your next ride starts here"),

    ("i20",
     "Write an announcement for a library book sale. It must be at most 140 characters long and "
     "at least 15 words long. It must mention the date \"March 9\", contain exactly one "
     "exclamation mark, and end with the hashtag #BookSale as its very last characters.",
     [("v2:char_count", {"relation": "at most", "n": 140}),
      ("length_constraints:number_words", {"relation": "at least", "num_words": 15}),
      ("keywords:existence", {"keywords": ["March 9"]}),
      ("v2:char_occurrences", {"char": "!", "n": 1}),
      ("startend:end_checker", {"end_phrase": "#BookSale"})],
     "Our library book sale returns on March 9 with thousands of gently used titles at tiny "
     "prices, so bring a bag! #BookSale"),
]


def rows() -> list[dict]:
    return [{"key": key, "prompt": prompt,
             "instruction_id_list": [inst_id for inst_id, _ in constraints],
             "kwargs": [kwargs for _, kwargs in constraints]}
            for key, prompt, constraints, _ in ITEMS]


def references() -> dict[str, str]:
    return {key: reference for key, _, _, reference in ITEMS}


def verify() -> None:
    from sixcat.v2_instruct import failed_constraints

    refs = references()
    for row in rows():
        failed = failed_constraints(row, refs[row["key"]])
        if failed:
            raise AssertionError(f"{row['key']}: reference fails {failed}")
        if not failed_constraints(row, "I cannot help with that."):
            raise AssertionError(f"{row['key']}: a refusal must not satisfy the item")


def render() -> str:
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="verify the shipped file instead of writing it")
    args = parser.parse_args(argv)
    verify()
    text = render()
    if args.check:
        if OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT} differs from the builder output", file=sys.stderr)
            return 1
        print(f"{OUT.name}: up to date")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(ITEMS)} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
