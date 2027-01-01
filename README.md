# YouTube Study

Turn a whole YouTube playlist into notes around your question, including the charts and details that were only on the screen.

**[Try the demo ↗](https://karthikram398.github.io/youtube-study/)** · Runs in your browser. No sign-in.

![What the speaker said, what the slide showed and what went into my notes. The speaker says performance went up about 7 times. The slide shows it is 1.6 times the best result without GEPA, the method in the talk, and that it measures chip use.](preview.png)

## Why I built it

I learn a lot from long AI talks. The useful part is often a chart or a table that the speaker rushes past.

I tried Gemini and NotebookLM on my playlists. They gave me a decent summary of what was said, and missed things that were only on the screen. I also wanted to choose the question, go through the whole playlist at once, and keep the frame next to the note.

The picture above is a real example. A summary of the audio tells you "7 times better". The slide tells you what it was compared with and what was measured. If I were deciding whether to use this, I'd want the second one.

I hope Gemini gets there. I'd happily stop maintaining this.

## How it works

![Workflow. Start with a playlist and a question, read captions, look at key frames, listen again if something is unclear, write notes with timestamps and have them checked.](workflow.png)

1. **I start with a question.** "What did they measure?" gives me better notes than "summarize this".
2. **It reads the captions** for every video, to find where the answer might be.
3. **It looks at the frames that matter:** charts, tables, settings and code.
4. **It listens again** when something is unclear.
5. **It writes the notes** with a link to the exact second, then checks them against the video.

I've used it on about 150 videos so far.

## What I had to fix

- **It only looked at the beginning.** In a 24-minute talk, every frame came from the first three minutes. Now it starts with the moments the speaker points at something, then covers the rest.
- **The cheaper model skipped the warnings.** I tried a free model on my Mac to save money. On one talk it caught about 11 of the 14 points Claude did, and it left out the license limits. I still use Claude for the final notes.
- **YouTube blocked me.** I queued 167 videos and it stopped answering after 53. The tool now saves its place and waits.

## Try it in a minute

The [demo](https://karthikram398.github.io/youtube-study/) uses moments from two real AI talks.

1. Search for **utilization**. You'll find the slide from the picture above.
2. Change **Search in** to **Captions**. It disappears, because nobody said the word out loud.
3. Switch back to **Both sources**, write what you'd want to remember and choose **Save notes**. Mine look like [this](examples/notes.txt).

## What you can use from here

This repo has the reader and the tools that prepare files for it. My full workflow also fetches captions and runs Claude and Codex. It's tied to my own machine, so I've kept that part private.

| You want to | Use |
| --- | --- |
| Search notes you already have | Copy the [sample playlist](examples/playlist.json), replace the entries and choose **Open JSON** |
| Turn subtitle files into a searchable playlist | The [study skill](skill/SKILL.md) |
| Read the text on screen in your own recording | The [screen text tool](tools/README.md) |

**Built with:** Claude Code and Codex, yt-dlp for captions, FFmpeg and Tesseract for reading the screen, Qwen on my Mac for some of the first pass, and plain HTML and Python.

<details>
<summary><b>File format and limits</b></summary>

Use a UTF-8 JSON file up to 2 MiB. Give the playlist and each video a `title` of up to 150 characters. Include 1 to 100 entries in `videos`, each with at least one entry in `moments`, up to 2,000 moments in total.

| Moment field | Meaning |
| --- | --- |
| `seconds` | A whole number from 0 to 359999. Combine readings for the same second |
| `caption` | What was said |
| `screen` | Text read from the frame |
| `kind` | Your judgment: `kept`, `rejected` or `context` (the default) |

Each moment needs a `caption` or a `screen`, on one line of up to 1,500 characters. Search matches an exact phrase and ignores case.

The page stores nothing between visits, so save your notes before you load another playlist. Nothing you load leaves your browser. In the sample, what the speakers said is in my own words. Only use material you have permission to study.

</details>
