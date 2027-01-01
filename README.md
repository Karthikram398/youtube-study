# YouTube Study

I can remember a setting I saw in a video long after I’ve forgotten who showed it. Searching the transcript only helps if someone said the setting out loud.

YouTube Study lets me search a playlist by what people said and what appeared on screen. I can narrow the results to the moments that answer my question, write a note and keep the timestamps so I can check it later.

![Two ISO 800 matches from different videos. The cyclist shot kept the setting that the neon sign shot rejected.](preview.png)

## Try it in a minute

Choose **Code → Download ZIP** on GitHub, unzip it and open `index.html` in a recent browser. The page works offline. You don’t need an account, a model or an installation.

**Which shot worked at ISO 800?** The sample has three fictional photography lessons.

1. Search for **ISO 800**. Two moments match. Change **Search in** to **Captions**. Both disappear.
2. Switch to **Both sources**. Select **00:36** in the first video, then **01:14** in the second. The sign lost detail. The faster shutter froze the cyclist.
3. Choose **Kept** under **Focus** to isolate the cyclist. Switch back to **All moments** to keep the comparison.
4. Write “The cyclist needed a faster shutter.” and choose **Save notes**. Compare your file with the [example output](examples/notes.txt).

Selecting a timestamp changes the excerpt you’re reading. **Save notes** includes every match, so you can compare multiple videos without losing the counterexample.

## Study your own material

- **Already have notes?** Copy the [sample playlist](examples/playlist.json) outside the repository, replace its entries and choose **Open JSON**.
- **Have subtitles?** The [study skill](skill/SKILL.md) prepares a playlist from local caption files and optional timed screen readings.
- **Have a video file?** The [local OCR tool](tools/README.md) samples frames and reads visible text. Review numbers against the original recording, especially when a setting changes quickly.

In my own studies I also check uncertain speech against audio, inspect individual frames and tailor the write-up to a question. This public reader searches prepared evidence. It doesn’t fetch YouTube links, play videos, transcribe audio or generate a summary for you. The sample’s captions, settings and judgments are all invented.

## Input and privacy

Use a UTF-8 JSON file up to 2 MiB. Give the playlist and each video a `title` of up to 150 characters. Include 1–100 entries in `videos`, each with at least one entry in `moments`. The playlist can contain up to 2,000 moments.

| Moment field | Meaning |
| --- | --- |
| `seconds` | A whole number from 0 to 359999. Combine readings for the same second within a video. |
| `caption` | What was said at that moment. |
| `screen` | Text read from the frame. |
| `kind` | Your judgment. Use `kept`, `rejected` or `context`. The default is `context`. |

Supply at least one of `caption` or `screen`. Keep each on a single line of up to 1,500 characters. Lengths use UTF-16 code units. The reader matches a continuous phrase within either field, ignoring case. A label reflects whoever prepared the file. Check the underlying evidence before using it.

The page sends no requests and stores no playlist history. Use files you have permission to study. Downloaded notes include the matching text in plain sight. Keep personal inputs and exports in a private folder outside the checkout. Save your draft before loading another playlist.
