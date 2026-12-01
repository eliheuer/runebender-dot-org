"""Build the Core spacing demo from a RuneBender checkout after `make antigravity`.

Run: python3 scripts/build-antigravity-example.py /path/to/runebender
Requires fontTools and the HarfBuzz hb-shape executable.
"""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


ASSETS = Path(__file__).resolve().parents[1] / "public/examples/antigravity"
FIXTURE = Path("tests/fixtures/core")
WORDS = ("AVATAR", "BAR")


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd)


def write_zip(checkout, target):
    paths = [FIXTURE / name for name in ("Core.designspace", "Core-Regular.ufo", "Core-Bold.ufo")]
    paths.extend([Path("LICENSE-MIT"), Path("LICENSE-APACHE")])
    files = run("git", "ls-tree", "-r", "--name-only", "HEAD", "--", *paths, cwd=checkout)
    with ZipFile(target, "w") as archive:
        for name in files.decode().splitlines():
            path = Path(name)
            relative = path.relative_to(FIXTURE) if path.is_relative_to(FIXTURE) else path
            info = ZipInfo(f"core/{relative.as_posix()}")
            info.external_attr = 0o100644 << 16
            data = run("git", "show", f"HEAD:{name}", cwd=checkout)
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)


def render_font(binary, family, ttf, expected_advances):
    run(binary, "compile", family, "--out", ttf)
    paths = []
    with TTFont(ttf) as font:
        glyphs = font.getGlyphSet(location={"wght": 400})
        for word, baseline, expected in zip(WORDS, (756, 1512), expected_advances, strict=True):
            shaped = json.loads(run("hb-shape", "--variations=wght=400", "-O", "json", ttf, word))
            assert "".join(item["g"] for item in shaped) == word
            assert sum(item["ax"] for item in shaped) == expected, (word, shaped)
            x = 128
            for item in shaped:
                pen = SVGPathPen(glyphs)
                transform = (1, 0, 0, -1, x + item["dx"], baseline - item["dy"])
                glyphs[item["g"]].draw(TransformPen(pen, transform))
                paths.append(f'  <path d="{pen.getCommands()}"/>')
                x += item["ax"]

    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="240" '
             'viewBox="0 0 4224 1584" fill="#303030">', *paths, "</svg>"]
    return "\n".join(lines) + "\n"


def generate(checkout):
    binary = checkout / "output/antigravity/runebender"
    ASSETS.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        work = Path(temp)
        archive = work / "runebender-core.zip"
        write_zip(checkout, archive)
        with ZipFile(archive) as project:
            project.extractall(work)
        family = work / "core/Core.designspace"
        regular = family.parent / "Core-Regular.ufo"

        def call(tool, arguments):
            reply = run(binary, "--json", "agent", "call", tool, "--font", regular,
                        "--args", json.dumps(arguments))
            return json.loads(reply)["result"]

        glyph = call("read_glyph", {"glyph": "A"})
        metrics = ("lsb", "rsb", "advance")
        assert tuple(glyph[key] for key in metrics) == (64, 64, 640)
        working = render_font(binary, family, work / "working.ttf", (3776, 1920))
        task = "spacing-demo"
        call("propose_edits", {
            "task": task, "reason": "Increase only the left sidebearing of A by eight units.",
            "edits": [{"glyph": "A", "expected_revision": glyph["revision"], "operations": [
                {"op": "translate", "dx": 8, "dy": 0},
                {"op": "adjust_width", "delta": 8}
            ]}]
        })
        run(binary, "proposal", "install", regular, "--task", task, "--glyphs", "A")
        glyph = call("read_glyph", {"glyph": "A"})
        assert tuple(glyph[key] for key in metrics) == (72, 64, 648)
        proposal = render_font(binary, family, work / "proposal.ttf", (3800, 1928))

        (ASSETS / archive.name).write_bytes(archive.read_bytes())
        (ASSETS / "core-working.svg").write_text(working, encoding="utf-8")
        (ASSETS / "core-proposal.svg").write_text(proposal, encoding="utf-8")


if __name__ == "__main__":
    generate(Path(sys.argv[1]).resolve())
