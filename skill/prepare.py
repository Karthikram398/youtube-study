"""Turn caption and optional on-screen text tracks into offline study data."""
import argparse
from bisect import bisect_left, bisect_right
import html
import json
import os
from pathlib import Path
import re
import stat
import sys

LIMIT = 2 * 1024 * 1024
STAMP = r"(?:(?:[0-9]{1,2}):)?[0-5][0-9]:[0-5][0-9][.,][0-9]{3}"
TIMING = re.compile(rf"({STAMP})[ \t]+-->[ \t]+({STAMP})(?:[ \t].*)?")
MARKUP = re.compile(
    r"</?(?:b|i|u|ruby|rt|c|v|lang)(?:[. ][^<>]*)?>|<" + STAMP + r">", re.I
)


def millis(stamp):
    parts = [int(t) for t in re.split(r"[:.,]", stamp)]
    hours, minutes, seconds, fraction = ([0] + parts)[-4:]
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + fraction


def clean(value, limit):
    value = " ".join(value.split())
    if (not value or len(value.encode("utf-16-le")) // 2 > limit or
            any(not c.isprintable() for c in value)):
        raise ValueError("Blank, oversized or non-printable title or cue.")
    return value


def cues(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    blocks = re.split(r"\n(?:[ \t]*\n)+", text)
    if len(blocks) > 5000:
        raise ValueError("Split the track into smaller sections.")
    for number, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if not lines:
            continue
        if number == 1 and lines[0].split()[:1] == ["WEBVTT"]:
            if "-->" in block:
                raise ValueError("Leave a blank line after the VTT header.")
            continue
        if lines[0] in ("STYLE", "REGION", "NOTE") or lines[0].startswith("NOTE "):
            continue
        index = 0 if "-->" in lines[0] else 1
        timing = TIMING.fullmatch(lines[index].strip()) if index < len(lines) else None
        if not timing or millis(timing[1]) >= millis(timing[2]):
            raise ValueError(f"Check the timing in block {number}.")
        content = " ".join(lines[index + 1:])
        if "-->" in content:
            raise ValueError(f"Separate cues with a blank line near block {number}.")
        yield millis(timing[1]), millis(timing[2]), clean(html.unescape(MARKUP.sub("", content)), 1500)


def read_track(filename):
    path = Path(filename)
    if path.suffix.lower() not in (".vtt", ".srt") or path.is_symlink() or not path.is_file():
        raise ValueError("Choose a regular VTT or SRT file.")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    flags |= getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("Only regular files are supported.")
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("Each track must fit in 2 MiB.")
    return data.decode("utf-8-sig")


def align(moments, captions, screens, budget):
    """Enrich a caption only when one screen cue covers its whole interval."""
    if not screens:
        return budget
    screens.sort()
    starts = [start for start, _, _ in screens]
    ends = sorted(end for _, end, _ in screens)
    furthest = []
    for cue in screens:
        furthest.append(cue if not furthest or cue[1] > furthest[-1][1] else furthest[-1])
    for second, (start, end) in captions.items():
        # Half-open intervals. Endpoints alone do not imply overlap.
        stop = bisect_left(starts, end)
        overlaps = stop - bisect_right(ends, start)
        row = moments[second]
        if not overlaps and 'screen' not in row:
            continue
        if overlaps == 1:
            left, right, text = furthest[stop - 1]
            if left <= start and right >= end and row.get('screen', text) == text:
                if 'screen' not in row:
                    budget -= len(text.encode('utf-8'))
                    if budget < 0:
                        raise ValueError("Split the playlist into smaller files.")
                    row['screen'] = text
                continue
        row['checkTiming'] = True
    return budget


def prepare(title, groups):
    if not 1 <= len(groups) <= 100:
        raise ValueError("Use 1 to 100 videos.")
    playlist = {"title": clean(title, 150), "videos": []}
    remaining = 2000
    text_budget = LIMIT
    for group in groups:
        if len(group) not in (2, 3) or (group[1] == "-" and len(group) != 3):
            raise ValueError("Give a video title, a caption track and optionally a screen track.")
        moments, captions, screens = {}, {}, []
        for key, filename in zip(("caption", "screen"), group[1:]):
            if filename == "-" and key == "caption":
                continue
            found = False
            for start, end, value in cues(read_track(filename)):
                second = start // 1000
                if key == "caption":
                    lo, hi = captions.get(second, (start, end))
                    captions[second] = min(lo, start), max(hi, end)
                else:
                    screens.append((start, end, value))
                found = True
                if second not in moments:
                    if remaining == 0:
                        raise ValueError("Split the playlist at 2,000 distinct moments.")
                    remaining -= 1
                    moments[second] = {"seconds": second, "kind": "context"}
                row = moments[second]
                text_budget -= len(value.encode("utf-8"))
                if text_budget < 0:
                    raise ValueError("Split the playlist into smaller files.")
                row[key] = clean(row.get(key, "") + " " + value, 1500)
            if not found:
                raise ValueError("No cues found in a supplied track.")
        text_budget = align(moments, captions, screens, text_budget)
        playlist["videos"].append({"title": clean(group[0], 150),
                                   "moments": [moments[s] for s in sorted(moments)]})
    output = (json.dumps(playlist, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(output) > LIMIT:
        raise ValueError("Split the playlist to fit the 2 MiB import limit.")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", default="My study playlist")
    parser.add_argument("--video", nargs="+", action="append", required=True,
                        help="TITLE CAPTIONS [SCREEN]. Repeat per video. Use - for no captions.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".json":
            raise ValueError("Choose a new JSON file.")
        data = prepare(args.title, args.video)
        with os.fdopen(os.open(args.output, os.O_CREAT | os.O_EXCL | os.O_WRONLY |
                               getattr(os, "O_BINARY", 0), 0o600), "wb") as stream:
            stream.write(data)
        print(f"Prepared {len(args.video)} video(s). Review the output before sharing.")
    except FileExistsError:
        parser.error("Choose a new output name. Existing files are never replaced.")
    except UnicodeError:
        parser.error("Use UTF-8 text.")
    except OSError:
        parser.error("Could not read or write the selected files.")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
