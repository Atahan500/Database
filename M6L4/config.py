from pathlib import Path

env_path = Path(__file__).resolve().parent / ".env"

content = env_path.read_text(encoding="utf-8-sig", errors="replace")

TOKEN = ""



for i, line in enumerate(content.splitlines(), 1):
    key, separator, value = line.partition("=")

    print(
        f"Satır {i}: "
        f"Anahtar={key!r}, "
        f"Eşittir mevcut={bool(separator)}, "
        f"Değer uzunluğu={len(value.strip())}"
    )