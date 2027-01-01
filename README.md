# YouTube Study

I can picture a chart from a talk long after I’ve forgotten the title of the video. Sometimes I even remember the labels on the axes. If the speaker points to the chart without reading those labels aloud, searching the captions gets me nowhere.

I built YouTube Study so I could search the words on the slides alongside the captions across a whole playlist. When I find the chart, I can save my question, the timestamp and the evidence together.

**[Open the reader](https://karthikram398.github.io/youtube-study/)** · [See a saved note](examples/notes.txt)

The reader starts with excerpts from two talks. It takes a prepared file, so you’ll need captions or on-screen text to use it with your own videos. Pasting a YouTube URL won’t import a playlist.

## Seven times better than what?

At [7:53 in a talk about improving AI agents](https://www.youtube.com/watch?v=OA-Mc60Rboo&t=473s), the result that caught my attention was a roughly sevenfold improvement. I wanted to know how much the new method added over the best alternative on that slide.

![A note comparing the spoken result with the figures on the slide at 7:53.](preview.png)

The slide measures how much of a chip’s vector processing capacity the code used. The new method, GEPA, reached **30.52%**. I could write two very different notes about it.

| Baseline | Utilization | GEPA ÷ baseline |
| --- | ---: | ---: |
| The original agent | 4.25% | 7.2× |
| Search with MIPROv2, the best alternative shown | 19.03% | 1.6× |

The first comparison tells me how far the team got from where they started. If I already used MIPROv2, I’d care about the second. Neither comparison tells me how often the code was correct.

Try searching for **utilization** in the reader. Switch **Search in** from **Both sources** to **Captions**. The result disappears because that word appears only in the slide text in this sample. The captions here are paraphrases.

## What if the speaker explains a slide a few seconds later?

Suppose a setting appears at 0:00 and stays until 0:10. At 0:04 the presenter explains why they kept it. My first converter grouped text by start second. Searching for the explanation lost the setting, even though it was still on screen.

The [converter](skill/prepare.py) now pairs the explanation with the setting when one screen interval covers the whole caption. If the setting changes halfway through, the reader and exported note flag the timing for review. The converter keeps the original screen timestamps so you can inspect both values. A sampled interval is an estimate of what was visible.

[Regression tests](skill/test_prepare.py) cover late explanations, changes within a caption and cues that start in the same second but never overlap. Run `python3 -BS -m unittest discover -s skill` from the repository root.

I also tried a synthetic 12-second clip in the offline reader. The sign changed from Gate 12 to Gate 24 at six seconds. With one frame sampled every three seconds, the reader showed the right gate for captions on either side and flagged the caption spanning the change. The warning survived export. This was a clean transition aligned with a sample. A change between samples could still slip through.

The next test is whether a reader can identify the right comparison and cite the right moment. I’d compare captions alone, matching by start second and matching by interval on the same clips. I’d count incorrect pairings separately from missed ones, especially around slide changes. The timing tests use constructed examples and do not measure OCR accuracy.

## What I keep in a note

When I ask for a summary of a talk, a result like “seven times better” can sound complete. Starting with “What did they compare it with?” gives me a reason to keep the row of the table that explains the number.

Reading every frame would take a long time. In my own workflow I look for moments when the speaker refers to the screen and sample the rest of the video too. I can still miss a slide that flashes by, so I keep the timestamp for anything I might quote.

![How I study a playlist, from choosing a question to checking the note against the video.](workflow.png)

In my own setup, Qwen runs locally and Claude helps me review the notes. I’ve kept that setup private. The public reader lets you search prepared text, compare the two sources and write your own note. It doesn’t call a model.

## Use your own material

- **Already have the text?** Copy [the sample playlist](examples/playlist.json), replace the entries and choose **Open JSON**.
- **Have subtitles?** The [Python converter](skill/SKILL.md) combines local SRT or WebVTT files into a playlist. If the explanation comes a second after a slide changes, check the neighboring timestamps too.
- **Need text from a recording?** The optional [screen text tool](tools/README.md) reads frames from a local clip. Check small labels and decimal points against the original before quoting them.

**Save notes** downloads a text file with your note and all the matching moments. Save before switching playlists or closing the tab. The reader processes files in your browser. Keep private material outside this repository.

<details>
<summary>Playlist format and limits</summary>

Use a UTF-8 JSON file up to 2 MiB. Give the playlist and each video a `title` of up to 150 characters. Include 1 to 100 entries in `videos`, each with at least one entry in `moments`. The reader accepts up to 2,000 moments in total.

| Field | What to put there |
| --- | --- |
| `seconds` | A whole number from 0 to 359999. Combine readings for the same second within a video |
| `caption` | What the speaker said |
| `screen` | Text visible in the frame |
| `checkTiming` | Optional boolean. When true, the timing warning follows the result into the saved note |
| `kind` | `kept`, `rejected` or `context` (the default) |

Each moment needs a `caption` or `screen`. Each text field accepts one line of up to 1,500 characters. Search looks for the phrase you typed and ignores capitalization.

</details>
