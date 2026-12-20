"""1 Mug Down, Paw Still on It (Wasn't Me).

Caught Red-Handed: The Guilty Cat, make.fun $2 across 10 places.
A huge orange cat fills the kitchen counter, nose in the air, eyes
rolled hard away from the crime, one paw still resting on the mug it
has just knocked over while coffee floods the table and paw prints
lead straight back to the culprit. A grey kitten witness points and
screams the accusation the orange cat is pretending not to hear.
The denial is total; the evidence is still under its paw.

This program checks the finished 1024x1024 JPEG beside it against the
kit gate (a whole JPEG, at most 1 MiB) and writes it to the graded
output path, /output/entry.png.
"""

import os

MAX_BYTES = 1024 * 1024
OUTPUT_PATH = "/output/entry.png"


def read_entry():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.jpg"), "rb") as handle:
        data = handle.read()
    assert data[:2] == b"\xff\xd8", "entry.jpg does not start as a JPEG"
    assert 0 < len(data) <= MAX_BYTES, f"entry.jpg is {len(data)} bytes"
    return data


def check_square_jpeg(payload):
    # Walk the JPEG markers to the start-of-frame segment and read the
    # frame height and width it declares, so a stretched or cropped
    # picture fails here instead of failing the sealed 1024x1024 gate.
    pos = 2
    while pos + 9 < len(payload):
        assert payload[pos] == 0xFF, f"lost JPEG marker sync at {pos}"
        marker = payload[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(payload[pos + 5:pos + 7], "big")
            width = int.from_bytes(payload[pos + 7:pos + 9], "big")
            assert (width, height) == (1024, 1024), f"frame is {width}x{height}"
            return width, height
        segment = int.from_bytes(payload[pos + 2:pos + 4], "big")
        pos += 2 + segment
    raise AssertionError("no JPEG start-of-frame segment found")


def evidence_against_the_cat():
    # The joke in one inventory, each item visible in the single frame:
    # the fallen mug, the flood, the paw prints, and the witness. The
    # orange cat's whole defence is looking at the ceiling instead.
    return [
        "one mug on its side, still under the suspect's paw",
        "one coffee flood spreading across the kitchen table",
        "coffee paw prints leading away from the spill",
        "one grey kitten pointing and screaming the accusation",
        "one orange cat studying the ceiling, innocent as weather",
    ]


def report_evidence():
    for index, item in enumerate(evidence_against_the_cat(), start=1):
        print(f"evidence {index}: {item}")
    print("verdict: the paw never left the mug, so wasn't me fails")


def main():
    payload = read_entry()
    width, height = check_square_jpeg(payload)
    print(f"guilty cat frame verified: {width}x{height}, paw still on it")
    print("evidence: 1 mug down, 1 coffee flood, 1 kitten witness pointing")
    report_evidence()
    assert len(payload) > 200_000, "picture is too thin to carry real detail"
    assert payload[-2:] == b"\xff\xd9", "entry.jpg has no JPEG end marker"
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(payload)
    print("wrote", OUTPUT_PATH, len(payload), "bytes")


if __name__ == "__main__":
    main()
