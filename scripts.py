#!/usr/bin/env python3
import os
import re
import socket
from collections import Counter
from pathlib import Path


DATA_DIR = Path("/home/data")
OUT_DIR = DATA_DIR / "output"
OUT_FILE = OUT_DIR / "result.txt"

IF_FILE = DATA_DIR / "IF.txt"
ARUTW_FILE = DATA_DIR / "AlwaysRememberUsThisWay.txt"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def tokenize_basic(text: str) -> list[str]:
    # Words = sequences of letters/numbers plus optional internal apostrophes
    # e.g., "don't" stays as one token here
    return re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?", text.lower())


def tokenize_split_contractions(text: str) -> list[str]:
    # Split on apostrophes so contractions break into parts:
    # "i'm" -> ["i","m"], "can't" -> ["can","t"]
    text = text.lower().replace("’", "'")  # normalize curly apostrophe
    raw = re.findall(r"[A-Za-z0-9']+", text)
    tokens: list[str] = []
    for tok in raw:
        parts = [p for p in tok.split("'") if p]
        tokens.extend(parts)
    return tokens


def top_k(counter: Counter, k: int = 3) -> list[tuple[str, int]]:
    # Deterministic tie-break: sort by count desc, then word asc
    return sorted(counter.items(), key=lambda x: (-x[1], x[0]))[:k]


def get_container_ip() -> str:
    # Common lightweight way: resolve hostname to an IP inside the container network
    hostname = socket.gethostname()
    try:
        return socket.gethostbyname(hostname)
    except Exception:
        return "UNKNOWN"


def main() -> None:
    # Ensure paths exist
    if not IF_FILE.exists():
        raise FileNotFoundError(f"Missing {IF_FILE}")
    if not ARUTW_FILE.exists():
        raise FileNotFoundError(f"Missing {ARUTW_FILE}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if_text = read_text(IF_FILE)
    ar_text = read_text(ARUTW_FILE)

    # a) total words in each file
    if_tokens = tokenize_basic(if_text)
    ar_tokens_basic = tokenize_basic(ar_text)

    if_word_count = len(if_tokens)
    ar_word_count = len(ar_tokens_basic)

    # b) grand total
    grand_total = if_word_count + ar_word_count

    # c) top 3 in IF.txt
    if_top3 = top_k(Counter(if_tokens), 3)

    # d) contractions split in AlwaysRememberUsThisWay.txt, then top 3
    ar_tokens_split = tokenize_split_contractions(ar_text)
    ar_top3 = top_k(Counter(ar_tokens_split), 3)

    # e) container IP
    ip_addr = get_container_ip()

    # f) write result.txt and print it
    lines = []
    lines.append("Word Count Results")
    lines.append("===================")
    lines.append(f"IF.txt total words: {if_word_count}")
    lines.append(f"AlwaysRememberUsThisWay.txt total words: {ar_word_count}")
    lines.append(f"Grand total words (both files): {grand_total}")
    lines.append("")
    lines.append("Top 3 most frequent words in IF.txt")
    lines.append("----------------------------------")
    for w, c in if_top3:
        lines.append(f"{w}: {c}")
    lines.append("")
    lines.append("Top 3 most frequent words in AlwaysRememberUsThisWay.txt (contractions split)")
    lines.append("--------------------------------------------------------------------------")
    for w, c in ar_top3:
        lines.append(f"{w}: {c}")
    lines.append("")
    lines.append(f"Container IP address: {ip_addr}")
    lines.append("")

    OUT_FILE.write_text("\n".join(lines), encoding="utf-8")

    # print the contents of result.txt
    print(OUT_FILE.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()