# Learn Latvian

A free, minimal web app for learning Latvian, made for expats, students and anyone new to Latvia.

**Live:** https://latvian.rositirus.com/

- 187 modules, from the alphabet and greetings through *Settling in* (documents, registering your address, bank, healthcare) to a full grammar course
- 2,728 words and 635 example sentences, every one with audio
- **Course**: a structured course by CEFR level (A0 and A1.1 to C2.2; 129 lessons grouped in modules: explanation, grammar tables, words, dialogues with audio, practice, and a test per level). Content in `content/course*.txt` (a level can continue in another file with just `## A1.1`)
- Tabs (same order as German Drill): **Shuffle** (random cards on a split-flap flip board: Words or Sentences, Latvian→English or English→Latvian, Flip or Type), **Grammar** (67 modules from A1 to C2, each with rules, tables and examples), **Topics** (vocabulary), **Reading** (152 texts in three levels, read aloud sentence by sentence, 🐢 slow, show English, tap a word for its meaning), **Dictation** (hear a sentence, write it, 🐢 slow replay), **Speaking** (156 topics: questions, useful words, sentence starters and a sample answer)
- Daily streak, voice mute toggle and flip sound toggle
- **Modules**: Learn (list + audio), Cards, Quiz, Build (arrange words into a sentence), Write (with a Latvian letter keyboard)
- Spaced repetition: correct answers come back after 1, 3, 7, 16 and 35 days. Progress is stored in the browser (localStorage).

No framework, no build step on Vercel: it's a static site.

## Project structure

```
content/curriculum.txt      ← all vocabulary and sentences (edit this)
content/reading.txt         ← Reading texts ("# Level | Title | English", then "Latvian | English" lines, "--" = new paragraph)
content/reading_words.txt   ← tap-a-word glossary for Reading ("word=meaning")
content/speaking.txt        ← Speaking topics (? question, + word, > starter, = sample answer)
scripts/template.html       ← the app (HTML/CSS/JS)
scripts/build.py            ← builds index.html from the two above
scripts/generate_audio.py   ← creates missing MP3s in audio/
index.html                  ← built app (committed, served by Vercel)
audio/*.mp3                 ← one clip per word/sentence, named by a hash of the text
vercel.json                 ← long-term caching for audio
```

## Editing content

The format of `content/curriculum.txt`:

```
## Group name          ← groups starting with "Grammar" go in the Grammar tab (e.g. "Grammar B1 · Intermediate")
# Module name
latvian word = English meaning
> Latvian sentence. = English translation.
! A grammar rule note (shown above the list in Learn)
|# Table heading
| | col | col |
| row | cell | cell |
Ā ā = long "aa" — māja (house) {say: ā. māja}   ← optional custom audio text
```

After editing:

```bash
pip install -r requirements.txt
python scripts/generate_audio.py   # only creates clips for new/changed text
python scripts/build.py
```

Then commit and push. Vercel redeploys automatically. Audio for changed text gets a new file name; you can delete the old, unused clips (the audio script lists how many there are).

## Run locally

```bash
python3 -m http.server 8000
# open http://localhost:8000/
```

## Deploying on Vercel

Import the repo in Vercel with the **Other** framework preset, no build command, and the project root as the output directory. Add `latvian.rositirus.com` under *Settings → Domains*, then create the DNS record Vercel shows you (a `CNAME` for `latvian` pointing to `cname.vercel-dns.com`) at your domain provider.

## Audio

Audio is generated with Microsoft's Latvian neural voice *Everita* (`lv-LV-EveritaNeural`) through the [`edge-tts`](https://github.com/rany2/edge-tts) package. For a commercial or high-traffic setup, consider regenerating the clips through the official [Azure AI Speech](https://azure.microsoft.com/products/ai-services/text-to-speech) service, which offers the same voice.

## License

Code and content: [MIT](LICENSE) © Rosi Tirus
