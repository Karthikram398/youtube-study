"""Sample screen text from trusted files. No network requests or model calls."""
import argparse
import html
import json
import math
import os
from pathlib import Path
import subprocess
import unicodedata

FORMATS = {'.mp4': 'mov', '.webm': 'matroska'}


def run(args, stream=None, data=None):
    # Pass a fixed argument vector. Never interpolate filenames or recognized text.
    env = {key: os.environ[key] for key in ('PATH', 'TESSDATA_PREFIX') if key in os.environ}
    return subprocess.run(args, stdin=stream, input=data, capture_output=True,
                          env=env, timeout=30, check=True).stdout


def scan(path, step):
    fmt = FORMATS.get(path.suffix.lower())
    if not fmt or path.is_symlink() or not path.is_file() or not 1 <= step <= 60:
        raise ValueError('Choose a supported regular file and an interval from 1 to 60.')
    if not 0 < path.stat().st_size <= 2_000_000_000:
        raise ValueError('Use a nonempty file up to 2 GB.')
    # Only an already-open descriptor is readable by the media demuxer.
    opts = ['-v', 'error', '-protocol_whitelist', 'fd', '-f', fmt, '-fd', '0']
    with path.open('rb') as stream:
        meta = json.loads(run(['ffprobe', *opts, '-select_streams', 'v:0',
                               '-show_entries', 'format=duration:stream=width,height',
                               '-of', 'json', 'fd:'], stream))
        track = (meta.get('streams') or [{}])[0]
        if not (0 < track.get('width', 0) <= 4096 and 0 < track.get('height', 0) <= 4096):
            raise ValueError('Use a visual track with at most 4096 pixels per side.')
        duration = float(meta.get('format', {}).get('duration', 'nan'))
        if not 0 < duration <= 3600 or math.ceil(duration / step) > 600:
            raise ValueError('Limit the clip to one hour and 600 samples. Increase --step.')
        frames = []
        for t in range(0, math.ceil(duration), step):
            stream.seek(0)
            seek = ['-ss', str(t)] if t else []
            pixels = run(['ffmpeg', '-nostdin', *opts, *seek, '-i', 'fd:', '-map', '0:v:0',
                          '-frames:v', '1', '-vf', "scale='min(1600,iw)':-1",
                          '-f', 'image2pipe', '-vcodec', 'png', 'pipe:1'], stream)
            if not pixels:
                if t and duration - t < 1:
                    break
                raise ValueError('Cannot read a frame.')
            text = run(['tesseract', 'stdin', 'stdout', '-l', 'eng', '--psm', '11'],
                       data=pixels).decode('utf-8')
            words = ' '.join(text.split())
            words = ''.join(c for c in words if not unicodedata.category(c).startswith('C'))
            frames.append((t, words))
    return duration, frames


def save(out, content):
    with open(out, 'x', encoding='utf-8', opener=lambda p, f: os.open(p, f, 0o600)) as target:
        target.write(content)


def clock(millis):
    minutes, ms = divmod(millis, 60000)
    hours, minutes = divmod(minutes, 60)
    return f'{hours:02}:{minutes:02}:{ms // 1000:02}.{ms % 1000:03}'


def render(duration, frames, step):
    cues = []
    for t, text in frames:
        if not text:
            continue
        start = t * 1000
        end = min((t + step) * 1000, math.ceil(duration * 1000))
        if cues and cues[-1][2] == text and cues[-1][1] == start:
            cues[-1][1] = end
        else:
            cues.append([start, end, text])
    if not cues:
        raise ValueError('No text recognized. Inspect the clip and adjust --step.')
    return 'WEBVTT\n\n' + '\n\n'.join(
        f'{clock(a)} --> {clock(b)}\n{html.escape(text)}' for a, b, text in cues) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--step', default=3, type=int)
    args = parser.parse_args()
    if args.output.suffix.lower() != '.vtt' or args.output.exists():
        parser.error('Choose a new .vtt filename.')
    try:
        duration, frames = scan(args.source, args.step)
        save(args.output, render(duration, frames, args.step))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc) if type(exc) is ValueError else 'Check your tools, permissions and media.')
    print('Wrote a local VTT. Check the text and timing before using it.')


if __name__ == '__main__':
    main()
