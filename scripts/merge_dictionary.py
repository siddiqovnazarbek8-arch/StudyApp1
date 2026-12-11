import glob
import os

BASE_DICT_PATH = os.environ.get("BASE_DICT_PATH", "StudyApp/app/src/main/assets/dictionary.txt")
EXTRA_GLOB = os.environ.get("EXTRA_GLOB", "extra_words/*.txt")
OUTPUT_DICT_PATH = os.environ.get("OUTPUT_DICT_PATH", "StudyApp/app/src/main/assets/dictionary.txt")


def clean_text(text: str) -> str:
    return " ".join(text.strip().lower().split())


def meaning_key(line: str) -> tuple[str, str]:
    parts = line.split("|")
    uz = clean_text(parts[3]) if len(parts) > 3 else ""
    en_def = clean_text(parts[4]) if len(parts) > 4 else ""
    return uz, en_def


def load_lines(lines: list[str], order: list[str], words: dict):
    current = None

    for raw in lines:
        line = raw.rstrip("\r\n")
        if not line.strip():
            continue

        if line.startswith("="):
            word_name = clean_text(line[1:].split("|", 1)[0])
            if not word_name:
                current = None
                continue

            if word_name not in words:
                words[word_name] = {
                    "header": line,
                    "meanings": [],
                    "keys": set(),
                    "phrases": [],
                }
                order.append(word_name)

            current = words[word_name]

        elif line.startswith(">"):
            if current is not None and line not in words[current]["phrases"]:
                words[current]["phrases"].append(line)

        else:
            if current is not None:
                entry = words[current]
                key = meaning_key(line)
                # Bir xil ma'no bo'lsa tashlab ketiladi; boshqa ma'no bo'lsa qo'shiladi
                if key not in entry["keys"] and line not in entry["meanings"]:
                    entry["keys"].add(key)
                    entry["meanings"].append(line)


def main():
    order: list[str] = []
    words: dict = {}

    if os.path.exists(BASE_DICT_PATH):
        with open(BASE_DICT_PATH, "r", encoding="utf-8") as f:
            load_lines(f.readlines(), order, words)

    for path in sorted(glob.glob(EXTRA_GLOB)):
        if os.path.abspath(path) == os.path.abspath(OUTPUT_DICT_PATH):
            continue
        with open(path, "r", encoding="utf-8") as f:
            load_lines(f.readlines(), order, words)

    out_dir = os.path.dirname(os.path.abspath(OUTPUT_DICT_PATH))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    result: list[str] = []
    for word_name in order:
        entry = words[word_name]
        result.append(entry["header"])
        result.extend(entry["meanings"])
        result.extend(entry["phrases"])

    with open(OUTPUT_DICT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(result) + ("\n" if result else ""))

    print(f"Tayyor: jami {len(order)} ta noyob so'z -> {OUTPUT_DICT_PATH}")


if __name__ == "__main__":
    main()
  
