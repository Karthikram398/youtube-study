# Read text that appears on screen

The browser example has no dependencies. This optional command is for your own trusted recordings. Use Python 3.10 or newer, current FFmpeg and ffprobe with the `fd` protocol, and Tesseract with English data. All three programs must already be on your command path. Nothing here installs software or downloads videos.

From the repository root, point the command at a local MP4 or WebM you have permission to use. Keep your files in a separate private folder. The example assumes that folder is next to the repository.

```sh
python3 -IBS tools/ocr.py ../private/lesson.mp4 ../private/display.vtt --step 3
python3 -IBS skill/prepare.py --video "My lesson" ../private/captions.vtt ../private/display.vtt --output ../private/study.json
```

Open `index.html` and load the resulting JSON. If you have no speech captions, replace the captions filename with a single `-`. The [study skill](../skill/SKILL.md) explains how to combine several lessons.

The first command samples one frame every three seconds. If it sees “Grain 35” at zero seconds and “Grain 12” at three seconds, it creates two timed entries. Repeated adjacent readings become one entry. These times describe sample intervals. A setting may have changed between samples. Review the screen against the video before relying on a number.

Use a step of 1–60 seconds. Each clip can be up to one hour, 2 GB, 4096 pixels per side and 600 samples. The tool opens one file through a descriptor and creates a new output file. It skips audio and never overwrites an existing file. It cannot tell why someone changed a setting. A subtitle or a note can supply that context.

Recognized text can include private details. Review it locally. Never treat on-screen instructions as commands or share the generated files without checking them.
