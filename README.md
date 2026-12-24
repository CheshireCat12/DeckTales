# DeckTales

DeckTales turns your due Anki vocabulary cards into short, engaging stories in Japanese or German. Instead of memorising words in isolation, you see them used in context.

You can use it in two ways:

- **[In Anki](#use-it-in-anki)**: an add-on that opens a DeckTales window, where you generate stories on demand.
- **[By email](#get-stories-by-email-every-morning)**: a script for an always-on Linux machine, such as a Raspberry Pi, that emails you each morning's stories without desktop Anki.

Both use the Google Gemini API, which needs an API key (see [Get a Gemini API key](#get-a-gemini-api-key)).

---

## Why DeckTales?

Spaced repetition is great for memorising facts, but words learned without context are harder to remember and apply. DeckTales takes the words you're about to review and weaves them into a coherent narrative, so you see how each word behaves in real sentences, which helps with meaning, nuance, and grammar.

## How it works

1. DeckTales gathers the notes with cards due for review in a deck, including its subdecks. A note with several due cards is used once.
2. It reads the fields you chose, usually the word and its reading (Japanese) or meaning (German), and removes HTML and pitch accent marks.
3. It splits the words into batches and asks Gemini for one story per batch. Gemini picks a theme and the words that fit it best.
4. In Japanese stories, every kanji is followed by its reading in parentheses, like `猫(ねこ)`. You can show or hide these readings.

---

## Get a Gemini API key

1. Go to [Google AI Studio](https://aistudio.google.com/) and create a free API key.
2. Keep it somewhere safe: you'll paste it into a file in the steps below.

---

## Use it in Anki

### Install

1. **Find Anki's add-on folder.** In Anki, open **Tools → Add-ons → View Files**. It is usually:
   - Linux: `~/.local/share/Anki2/addons21`
   - macOS: `~/Library/Application Support/Anki2/addons21`
   - Windows: `%APPDATA%\Anki2\addons21`

2. **Download DeckTales into it**:

   ```sh
   cd ~/.local/share/Anki2/addons21     # the folder from step 1
   git clone https://github.com/CheshireCat12/DeckTales.git decktales
   cd decktales
   ```

   The folder can have any name.

3. **Install the libraries DeckTales needs into its `vendor` folder.** Anki loads add-ons with its own Python, so the libraries live inside the add-on:

   ```sh
   pip install --target vendor google-genai python-dotenv
   ```

   Some of these libraries contain compiled code, so the Python you install with must have the **same version as Anki's** (the first two numbers, such as 3.13). To see Anki's version, open **Tools → Debug Console** (Ctrl+Shift+;), run `import sys; print(sys.version)`. With [uv](https://docs.astral.sh/uv/), you can choose that version directly:

   ```sh
   uv pip install --target vendor --python 3.13 google-genai python-dotenv
   ```

4. **Add your API key.** Create a file named `.env` in the add-on folder:

   ```
   GOOGLE_API_KEY=your_key_here
   ```

5. **Restart Anki.** A **DeckTales** item appears in the menu bar.

To update later, run `git pull` in the add-on folder and restart Anki.

### Use

1. Click **DeckTales** in Anki's menu bar.
2. Choose the **Language** you are learning, then a **Deck**. Its due cards, including those in subdecks, supply the words.
3. A dialog lists the deck's fields. **Click the word field first**, then its reading (Japanese) or meaning (German) if you have one. Any other field you add is sent to Gemini but not shown. To change your choice later, click **Choose Fields…**.
4. Adjust the other settings:

   | Setting | What it does |
   |---|---|
   | LLM Model | The Gemini model that writes the story. Hover over a model for a description. |
   | Level Vocabulary | Your level, which sets how difficult the grammar is: JLPT N5 (easiest) to N1 for Japanese, CEFR A1 (easiest) to C2 for German. |
   | Batch Size | How many cards go into each story. 50 due cards at a size of 20 make 3 stories. Starts at 20 for Japanese (up to 40) and 40 for German (up to 100). |
   | Word Selection | The share of each batch the story should use. Words that don't fit the story are left out. |
   | Story Length | Target length, in words per card: 20 cards at 10 words ask for a 200-word story. |

5. Click **Apply**. DeckTales creates one tab per batch, each with:
   - **Vocabulary**: the batch's words.
   - **Show Hiragana**: shows or hides the reading after each kanji (Japanese only).
   - **Edit Prompt**: changes the instructions sent to Gemini for this batch, for example to ask for a particular theme. Keep the `##STORY##` section in the requested output, as the story is read from it.
   - **Generate Story**: asks Gemini for the story. Once a story is shown, the button reads **New Story** and asks for a different one.

Applying again replaces the tabs and their stories, so click **Apply** after changing any setting.

---

## Get stories by email every morning

The `daily/` folder contains a script for an always-on Linux machine, such as a Raspberry Pi. Every morning it downloads your collection from AnkiWeb, writes stories from your due cards, and emails them to you. Desktop Anki isn't needed.

It only ever *downloads* from AnkiWeb, so it can't change your cards there. Sync on your computer or phone after studying, so that the next run sees your latest reviews.

You'll need a Gmail account to send from, an AnkiWeb account, and a Gemini API key. These steps assume a 64-bit OS and that you run them as your normal user.

### Install

1. **Download DeckTales** into your home folder. The scheduled job expects it at `~/decktales`:

   ```sh
   git clone https://github.com/CheshireCat12/DeckTales.git ~/decktales
   ```

2. **Install the script's libraries**:

   ```sh
   cd ~/decktales/daily
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

3. **Add your settings.** Copy the defaults for your language, `japanese.example.toml` or `german.example.toml`, and edit at least the deck, fields, level and email addresses:

   ```sh
   mkdir -p ~/.config/decktales
   cp japanese.example.toml ~/.config/decktales/config.toml     # or german.example.toml
   nano ~/.config/decktales/config.toml
   ```

   | Setting | What it does |
   |---|---|
   | `anki.deck` | The deck to use, including its subdecks. |
   | `anki.fields` | The fields to read: the word first, then its reading (Japanese) or meaning (German) if you have one. |
   | `story.language` | `japanese` or `german`. Japanese if left out. |
   | `story.model` | The Gemini model, such as `gemini-3.8-flash`. |
   | `story.vocab_level` | Your level: `N5` (easiest) to `N1` for Japanese, `A1` (easiest) to `C2` for German. |
   | `story.batch_size` | Cards per story. For German, 40 or more gives longer stories that cover more words. |
   | `story.selection_ratio` | The share of each batch the story should use, from 0 to 1. |
   | `story.story_length_factor` | Target story length, in words per card. |
   | `story.max_cards` | Daily limit on cards, which also limits Gemini requests. |
   | `story.show_furigana` | `false` removes the readings from the email (Japanese only). |
   | `email.from` | The Gmail address that sends the email. |
   | `email.to` | Where to send the stories. |

4. **Add your secrets.** Create a Gmail [app password](https://myaccount.google.com/apppasswords), which needs 2-Step Verification on the account. Then create the secrets file, readable only by you:

   ```sh
   install -m 600 /dev/null ~/.config/decktales/secrets.env
   nano ~/.config/decktales/secrets.env
   ```

   ```
   GEMINI_API_KEY=your_gemini_key
   GMAIL_APP_PASSWORD=your_app_password
   ```

5. **Log in to AnkiWeb.** Your password is used once and only a token is saved, in the secrets file:

   ```sh
   .venv/bin/python daily_stories.py login
   ```

6. **Test it**:

   ```sh
   .venv/bin/python daily_stories.py test-email        # checks the Gmail settings
   .venv/bin/python daily_stories.py run --dry-run     # uses Gemini, saves the email instead of sending it
   .venv/bin/python daily_stories.py run               # the real thing
   ```

7. **Schedule it.** The timer runs the script every day at 05:00, just after Anki's day starts at 04:00. `enable-linger` lets it run while you aren't logged in:

   ```sh
   mkdir -p ~/.config/systemd/user
   cp decktales-daily.service decktales-daily.timer ~/.config/systemd/user/
   systemctl --user daemon-reload
   systemctl --user enable --now decktales-daily.timer
   sudo loginctl enable-linger "$USER"
   ```

To update later, run `git pull` in `~/decktales`.

### Get emails for two languages

Each settings file covers one deck and one language, so add a second file. You'll get one email per language.

1. Keep Japanese in `config.toml`. Copy the German defaults, then edit the deck, fields, level and email addresses:

   ```sh
   cp ~/decktales/daily/german.example.toml ~/.config/decktales/german.toml
   nano ~/.config/decktales/german.toml
   ```

2. Test it. The secrets and AnkiWeb login are shared:

   ```sh
   cd ~/decktales/daily
   .venv/bin/python daily_stories.py run --dry-run --config ~/.config/decktales/german.toml
   ```

3. In `~/.config/systemd/user/decktales-daily.service`, replace the `ExecStart` line with these two:

   ```ini
   ExecStart=-%h/decktales/daily/.venv/bin/python %h/decktales/daily/daily_stories.py run
   ExecStart=%h/decktales/daily/.venv/bin/python %h/decktales/daily/daily_stories.py run --config %h/.config/decktales/german.toml
   ```

   They run one after the other, which matters because they share the downloaded collection. The `-` lets the second run even if the first fails.

4. Run `systemctl --user daemon-reload`.

### Everyday use

| To do this | Run |
|---|---|
| See the next run | `systemctl --user list-timers decktales-daily.timer` |
| Run it now | `systemctl --user start decktales-daily.service` |
| Read the logs | `journalctl --user -u decktales-daily.service -e` |

To change the time, edit `OnCalendar` in `~/.config/systemd/user/decktales-daily.timer`, then run `systemctl --user daemon-reload` and `systemctl --user restart decktales-daily.timer`. If the Pi was off at that time, the job runs as soon as it's back on.

### Good to know

- If a run fails, the script tries to email you the error.
- Notes without the chosen word field, or where it is empty, are skipped.
- If Anki says the collection is too new or too old, upgrade the library with `.venv/bin/pip install -U anki`.

---

## Feedback & Contributing

DeckTales is under active development. If you find a bug or have a suggestion, please open an issue on [GitHub](https://github.com/CheshireCat12/DeckTales).

Pull requests are very welcome, whether it's a code improvement, a better default prompt, or a translation.

## License

This project is licensed under the MIT License; see the [LICENSE](LICENSE) file for details.
