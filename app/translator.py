"""Darija <-> French translation with our fine-tuned NLLB model (small int8 version)."""
import re

import ctranslate2
from tokenizers import Tokenizer

from phrases import lookup

DARIJA, FRENCH = "ary_Arab", "fra_Latn"

# Arabizi (Darija in Latin letters) -> Arabic letters. Longest groups first.
GROUPS = [
    ("tch", "تش"), ("sch", "ش"), ("ch", "ش"), ("sh", "ش"), ("kh", "خ"), ("gh", "غ"), ("ou", "و"), ("th", "ت"),
    ("dh", "د"), ("aa", "ا"), ("ee", "ي"), ("ii", "ي"), ("oo", "و"), ("uu", "و"),
    ("2", "أ"), ("3", "ع"), ("5", "خ"), ("7", "ح"), ("8", "غ"), ("9", "ق"),
    ("b", "ب"), ("p", "ب"), ("t", "ت"), ("j", "ج"), ("d", "د"), ("r", "ر"), ("z", "ز"), ("s", "س"), ("x", "ش"),
    ("f", "ف"), ("v", "ف"), ("q", "ق"), ("k", "ك"), ("c", "ك"), ("g", "ڭ"), ("l", "ل"), ("m", "م"), ("n", "ن"),
    ("h", "ه"), ("w", "و"), ("o", "و"), ("u", "و"), ("y", "ي"), ("i", "ي"), ("a", "ا"), ("e", ""),
]


def arabizi_word(word):
    out, i = "", 0
    while i < len(word):
        if i + 1 < len(word) and word[i] == word[i + 1] and word[i] not in "aeiou":
            i += 1            # double consonant -> one letter
            continue
        for latin, arabic in GROUPS:
            if word.startswith(latin, i):
                out += arabic
                i += len(latin)
                break
        else:
            out += word[i]
            i += 1
    return out


def is_arabizi(text):
    latin = len(re.findall(r"[A-Za-z]", text))
    arabic = len(re.findall(r"[\u0600-\u06FF]", text))
    return latin > arabic


def arabizi_to_arabic(text):
    return re.sub(r"[A-Za-z0-9]+", lambda m: m[0] if m[0].isdigit() else arabizi_word(m[0].lower()), text)


# Very common words where the simple rules give a wrong letter (7 written "h", ص written "s", ط written "t"...)
COMMON = {
    "chhal": "شحال", "ch7al": "شحال", "safi": "صافي", "sba7": "صباح", "sbah": "صباح", "sa7bi": "صاحبي", "sahbi": "صاحبي",
    "sa7": "صح", "sehha": "صحة", "se7a": "صحة", "bsa7": "بصاح", "l7a9": "لحق", "hit": "حيت", "7it": "حيت", "hna": "حنا",
    "hta": "حتا", "7ta": "حتا", "bhal": "بحال", "b7al": "بحال", "mezyan": "مزيان", "mzyan": "مزيان", "mzn": "مزيان",
    "slm": "سلام", "hmd": "الحمد لله", "hamdollah": "الحمد لله", "nchallah": "إن شاء الله", "inchallah": "إن شاء الله",
    "lyoum": "ليوم", "tomobil": "طوموبيل", "tonobil": "طوموبيل", "tri9": "طريق", "kho": "خويا", "khti": "ختي",
    "db": "دابا", "hchouma": "حشومة", "7chouma": "حشومة", "bsa7tek": "بصحتك", "bsehtek": "بصحتك", "bsahtek": "بصحتك",
    "labas": "لاباس", "3yana": "عيانة", "yallah": "يالاه", "yalah": "يالاه", "fink": "فينك", "mabrouk": "مبروك", "bzf": "بزاف", "wlh": "والله", "allah": "الله", "ana": "أنا",
}


def to_arabic(text):
    def word(m):
        w = m[0].lower()
        return m[0] if w.isdigit() else COMMON.get(w) or arabizi_word(w)
    return re.sub(r"[A-Za-z0-9]+", word, text)


class DarijaTranslator:
    def __init__(self, model_dir, tokenizer_file):
        self.tokenizer = Tokenizer.from_file(tokenizer_file)
        self.model = ctranslate2.Translator(model_dir, device="cpu", compute_type="int8", intra_threads=2)

    def _translate_lines(self, lines, src, tgt):
        tokens = [[src] + self.tokenizer.encode(l, add_special_tokens=False).tokens[:126] + ["</s>"] for l in lines]
        output = self.model.translate_batch(tokens, target_prefix=[[tgt]] * len(lines), beam_size=4,
                                            max_batch_size=4, max_decoding_length=128)
        ids = [[self.tokenizer.token_to_id(t) for t in o.hypotheses[0][1:]] for o in output]
        return [self.tokenizer.decode(i, skip_special_tokens=True).strip() for i in ids]

    def translate(self, text, to_french=True):
        """Return the translation and, for Darija in Latin letters, how we read it."""
        text, read_as = text.strip(), ""
        if to_french and is_arabizi(text):
            text = read_as = to_arabic(text)
        known = lookup(text, to_french)
        if known:
            return known, read_as
        call = re.match(r"توحشتك( بزاف)? (?:أ|ا|يا) (.+)", text)      # "توحشتك أ ماما" -> "Tu me manques, maman"
        if to_french and call:
            name = self.translate(call[2])[0]
            return f"Tu me manques{' beaucoup' if call[1] else ''}, {name[:1].lower() + name[1:]}", read_as
        text = re.sub(r"(?<!\w)(?:ال|ل)?بيسي(?!\w)", "لپيسي", text)             # PC
        text = text.replace("؟", "?").replace("،", ",")
        # the model was trained on short sentences: translate one sentence at a time
        parts = [p for p in re.split(r"(?<=[.!?])\s+|\n+", text) if re.search(r"\w", p)]
        if not parts:
            return "", read_as
        src, tgt = (DARIJA, FRENCH) if to_french else (FRENCH, DARIJA)
        result = " ".join(self._translate_lines(parts, src, tgt))
        if not to_french:
            result = result.replace("?", "؟").replace(",", "،")
        else:
            result = result[:1].upper() + result[1:]
        return result, read_as
