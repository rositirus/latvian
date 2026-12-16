# Learn Latvian

A free, minimal web app for learning Latvian, made for expats, students and anyone new to Latvia.

**Live:** https://latvian.rositirus.com/

- 187 modules, from the alphabet and greetings through *Settling in* (documents, registering your address, bank, healthcare) to a full grammar course
- 2,728 words and 635 example sentences, every one with audio
- **Lessons**: a structured course by CEFR level (A0 and A1.1 to C2.2; 154 lessons grouped in modules: explanation, grammar tables, words, dialogues with audio, practice, and a test per level). Content in `content/course*.txt` (a level can continue in another file with just `## A1.1`)
- Tabs: **Guided** (start page for new visitors), **Lessons**, **Shuffle** (random cards from the levels you have reached, on a split-flap flip board), **Library** (Grammar reference: 67 modules A1–C2; Topic vocabulary incl. *Settling in*), **Reading** (152 texts in three levels, read aloud, tap a word for its meaning), **Speaking** (156 topics). Lessons have Learn, Cards, Quiz, Forms (type the right form from a grammar table), Build, Write and Listen (dictation)
- **Guided** (`focus` in the code): made with ADHD learners in mind. Every course lesson, A0 to C2.2, in very small steps: choose your energy, then one thing on the screen with one main button. Stop and continue at any point. It covers everything in the lesson, with dictation, (all words, sentences, explanations, tables, quiz, Reading, Speaking) plus the level tests, and progress is shared with Lessons both ways; some lessons add hand-picked material from `content/focus.txt`
- Daily streak (any learning action in any tab counts), voice mute toggle and flip sound toggle
- **Modules**: Learn (list + audio), Cards, Quiz, Build (arrange words into a sentence), Write (with a Latvian letter keyboard)
- Spaced repetition: correct answers come back after 1, 3, 7, 16 and 35 days. Progress is stored in the browser (localStorage).

No framework, no build step on Vercel: it's a static site.

## Project structure

```
content/course*.txt         ← the course: all lessons, grammar and vocabulary (edit this)
content/reading.txt         ← Reading texts ("# Level | Title | English", then "Latvian | English" lines, "--" = new paragraph)
content/reading_words.txt   ← tap-a-word glossary for Reading ("word=meaning")
content/speaking.txt        ← Speaking topics (? question, + word, > starter, = sample answer)
content/focus.txt           ← hand-picked Guided material (see below)
scripts/template.html       ← the app (HTML/CSS/JS)
scripts/build.py            ← builds index.html from the two above
content/pronunciation.txt   ← respellings for words the voice reads wrong (oga = uoga)
scripts/generate_audio.py   ← creates missing MP3s in audio/
index.html                  ← built app shell (committed, served by Vercel)
data/<hash>.js              ← all content, built; cached forever (new name on every change)
audio/*.mp3                 ← one clip per word/sentence, named md5(text)[:10]; the app computes the name itself
vercel.json                 ← long-term caching for audio
```

## Editing content

The format of `content/course*.txt` (files are read in name order; a level can continue in a later file):

```
## A1.2 | Title | Can-do line     ← a level (later files may repeat just "## A1.2")
### Module name
# Latvian title | English title    ← a lesson
? Explanation paragraph
|# Table heading
| | col | col |
+ latvian word = English meaning
> Latvian sentence. = English translation.
* Question | right answer | wrong | wrong
@ Lesson title                     ← add more lines to an existing lesson (any level)
```

Reading and Speaking headers name the lesson they belong to: `# A1.2 | Latvian title | English title | Course lesson title`. Lessons with more than 30 words are split into parts automatically.

Hand-picked Guided material (`content/focus.txt`, optional per lesson), each with exactly 8 words, 6 phrases, 2 + 2 questions, 3 gap sentences and 3 speaking prompts:

```
# Course lesson title
+ word = meaning          > phrase = meaning
- A: dialogue line = meaning       * listening question | right | wrong | wrong
? Grammar idea | explanation       ~ Gap ___ sentence. (base word) | right | wrong | wrong | English
= reading line = meaning           % reading question | right | wrong | wrong
! speaking situation | sample answer | English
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
