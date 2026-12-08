#!/usr/bin/env python3
"""Count CLIP tokens of prompts for Stable Diffusion 1.5 (limit: 75 tokens + BOS/EOS = 77).

Backends:
  hf      : transformers.CLIPTokenizer from 'stable-diffusion-v1-5/stable-diffusion-v1-5' (subfolder tokenizer)
  bundled : offline re-implementation of OpenAI CLIP's BPE tokenizer using the vocab file shipped in
            scripts/_clip_bpe/ (same 49408-token BPE as SD 1.5's tokenizer; needs `pip install ftfy regex`)
  auto    : try hf, fall back to bundled (default)

Usage:
  python scripts/count_clip_tokens.py "2D digital art of an astronaut ..." "another prompt"
  python scripts/count_clip_tokens.py --file prompts.txt          # one prompt per line ('#' = comment)
  python scripts/count_clip_tokens.py --show-tokens "a prompt"
Exit code 1 if any prompt exceeds 75 tokens.
"""
from __future__ import annotations

import argparse
import gzip
import html
import os
import sys
from functools import lru_cache

LIMIT = 75
HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB = os.path.join(HERE, "_clip_bpe", "bpe_simple_vocab_16e6.txt.gz")


# ---------------------------------------------------------------- bundled tokenizer (port of OpenAI CLIP, MIT)
@lru_cache()
def _bytes_to_unicode():
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(2 ** 8):
        if b not in bs:
            bs.append(b)
            cs.append(2 ** 8 + n)
            n += 1
    return dict(zip(bs, [chr(c) for c in cs]))


def _get_pairs(word):
    pairs = set()
    prev = word[0]
    for ch in word[1:]:
        pairs.add((prev, ch))
        prev = ch
    return pairs


class BundledCLIPTokenizer:
    name = "bundled-openai-clip-bpe"

    def __init__(self, bpe_path: str = VOCAB):
        import ftfy  # noqa: F401  (required for identical cleaning)
        import regex as re
        self._re = re
        self.byte_encoder = _bytes_to_unicode()
        merges = gzip.open(bpe_path).read().decode("utf-8").split("\n")
        merges = merges[1: 49152 - 256 - 2 + 1]
        merges = [tuple(m.split()) for m in merges]
        vocab = list(_bytes_to_unicode().values())
        vocab = vocab + [v + "</w>" for v in vocab]
        for merge in merges:
            vocab.append("".join(merge))
        vocab.extend(["<|startoftext|>", "<|endoftext|>"])
        self.encoder = dict(zip(vocab, range(len(vocab))))
        self.decoder = {v: k for k, v in self.encoder.items()}
        self.bpe_ranks = dict(zip(merges, range(len(merges))))
        self.cache = {"<|startoftext|>": "<|startoftext|>", "<|endoftext|>": "<|endoftext|>"}
        self.pat = re.compile(
            r"""<\|startoftext\|>|<\|endoftext\|>|'s|'t|'re|'ve|'m|'ll|'d|[\p{L}]+|[\p{N}]|[^\s\p{L}\p{N}]+""",
            re.IGNORECASE)

    def _bpe(self, token):
        if token in self.cache:
            return self.cache[token]
        word = tuple(token[:-1]) + (token[-1] + "</w>",)
        pairs = _get_pairs(word)
        if not pairs:
            return token + "</w>"
        while True:
            bigram = min(pairs, key=lambda pair: self.bpe_ranks.get(pair, float("inf")))
            if bigram not in self.bpe_ranks:
                break
            first, second = bigram
            new_word = []
            i = 0
            while i < len(word):
                try:
                    j = word.index(first, i)
                    new_word.extend(word[i:j])
                    i = j
                except ValueError:
                    new_word.extend(word[i:])
                    break
                if word[i] == first and i < len(word) - 1 and word[i + 1] == second:
                    new_word.append(first + second)
                    i += 2
                else:
                    new_word.append(word[i])
                    i += 1
            word = tuple(new_word)
            if len(word) == 1:
                break
            pairs = _get_pairs(word)
        out = " ".join(word)
        self.cache[token] = out
        return out

    @staticmethod
    def _clean(text):
        import ftfy
        text = ftfy.fix_text(text)
        text = html.unescape(html.unescape(text))
        text = " ".join(text.split())
        return text.strip().lower()

    def encode(self, text):
        ids = []
        for token in self._re.findall(self.pat, self._clean(text)):
            token = "".join(self.byte_encoder[b] for b in token.encode("utf-8"))
            ids.extend(self.encoder[t] for t in self._bpe(token).split(" "))
        return ids

    def tokens(self, text):
        return [self.decoder[i] for i in self.encode(text)]


class HFTokenizer:
    name = "hf-stable-diffusion-v1-5"

    def __init__(self):
        from transformers import CLIPTokenizer
        self.tok = CLIPTokenizer.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", subfolder="tokenizer")

    def encode(self, text):
        return self.tok(text, add_special_tokens=False, truncation=False)["input_ids"]

    def tokens(self, text):
        return self.tok.convert_ids_to_tokens(self.encode(text))


def get_tokenizer(backend: str):
    errors = []
    if backend in ("auto", "hf"):
        try:
            return HFTokenizer()
        except Exception as e:  # noqa: BLE001
            errors.append(f"hf: {type(e).__name__}: {str(e)[:120]}")
            if backend == "hf":
                raise
    try:
        return BundledCLIPTokenizer()
    except Exception as e:  # noqa: BLE001
        errors.append(f"bundled: {type(e).__name__}: {e}")
    raise SystemExit("Tidak ada tokenizer yang bisa dipakai:\n  " + "\n  ".join(errors) +
                     "\nInstall: pip install ftfy regex   (atau: pip install transformers)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompts", nargs="*")
    ap.add_argument("--file")
    ap.add_argument("--backend", choices=["auto", "hf", "bundled"], default="auto")
    ap.add_argument("--show-tokens", action="store_true")
    a = ap.parse_args()
    prompts = list(a.prompts)
    if a.file:
        with open(a.file, encoding="utf-8") as f:
            prompts += [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]
    if not prompts:
        ap.error("berikan minimal satu prompt atau --file")
    tok = get_tokenizer(a.backend)
    print(f"tokenizer: {tok.name} | batas: {LIMIT} token (tanpa BOS/EOS)")
    over = 0
    for p in prompts:
        n = len(tok.encode(p))
        status = "OK  " if n <= LIMIT else "OVER"
        over += n > LIMIT
        print(f"[{status}] {n:3d} | {p}")
        if a.show_tokens or n > LIMIT:
            toks = tok.tokens(p)
            if n > LIMIT:
                cut = "".join(toks[LIMIT:]).replace("</w>", " ").strip()
                print(f"        TERPOTONG (hilang): ...{cut}")
            if a.show_tokens:
                print("        " + " | ".join(t.replace("</w>", "_") for t in toks))
    return 1 if over else 0


if __name__ == "__main__":
    raise SystemExit(main())
