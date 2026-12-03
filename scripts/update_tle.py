from pathlib import Path
from urllib.request import Request, urlopen
import re

URL = (
    "https://celestrak.org/NORAD/elements/"
    "gp.php?GROUP=active&FORMAT=TLE"
)

OUTPUT = Path("china-constellations.tle")

PATTERNS = [
    re.compile(r"^QIANFAN[- ]", re.I),
    re.compile(
        r"^HULIANWANG (DIGUI|GAOGUI)[- ]",
        re.I,
    ),
    re.compile(
        r"^SATNET(?:[- ]|$)",
        re.I,
    ),
]


def download():
    request = Request(
        URL,
        headers={
            "User-Agent":
                "china-constellation-tle-updater/1.0",
            "Accept": "text/plain",
        },
    )

    with urlopen(
        request,
        timeout=120,
    ) as response:
        return response.read().decode(
            "utf-8",
            errors="replace",
        )


def filter_tle(text):
    lines = [
        line.rstrip()
        for line in text.splitlines()
        if line.strip()
    ]

    output = []
    index = 0

    while index + 2 < len(lines):
        name = lines[index].removeprefix(
            "0 "
        ).strip()

        line1 = lines[index + 1]
        line2 = lines[index + 2]

        if not (
            line1.startswith("1 ")
            and line2.startswith("2 ")
        ):
            index += 1
            continue

        matched = any(
            pattern.search(name)
            for pattern in PATTERNS
        )

        if matched:
            if len(line1) != 69:
                print(
                    f"Warning: Line 1 length "
                    f"{len(line1)} for {name}"
                )

            if len(line2) != 69:
                print(
                    f"Warning: Line 2 length "
                    f"{len(line2)} for {name}"
                )

            output.extend([
                name,
                line1,
                line2,
            ])

        index += 3

    return "\n".join(output) + "\n"


def main():
    source = download()
    filtered = filter_tle(source)

    if not filtered.strip():
        raise RuntimeError(
            "No matching constellation TLE found"
        )

    records = len(
        filtered.strip().splitlines()
    ) // 3

    print(
        f"Writing {records} satellite records"
    )

    OUTPUT.write_text(
        filtered,
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
