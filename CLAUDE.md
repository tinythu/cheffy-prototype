# Cheffy prototype — project guide for Claude Code

Cheffy is a voice-guided cooking assistant for adults aged 65+ (university group project, Tampere University). This folder holds a **clickable web prototype of its conversational flow**, used for scenario walkthroughs with our three personas. It is not the Android app.

Everything lives in **one self-contained file: `index.html`** (HTML + CSS + vanilla JS, no build step, no framework). Keep it that way.

## Running it

- Open `index.html` in Chrome, or serve the folder: `python3 -m http.server 8000` → http://localhost:8000
- Run the automated walkthroughs after every change: `python3 tests/walkthrough.py` (needs `pip install playwright && playwright install chromium`). All scenarios must finish with `ERRORS []` and the expected end state.

## The conversation flow (what the prototype must simulate)

1. **Start**: the user ("Hey Cheffy, I'd like to cook today") or Cheffy opens the conversation.
2. **Ingredients**: the user lists what they have, or Cheffy asks. Taps also work. Cheffy reads the list back.
3. **Time and difficulty**: Cheffy asks how much time the user has, then easy, medium or hard.
4. **Recipe selection**: Cheffy ranks the recipes and offers the top 3 (with anything missing named). The user picks one.
5. **Walkthrough**, one step at a time:
   - preheat checks before food goes in ("Is the pan hot?")
   - Cheffy asks "Did you put in the chicken?" and **starts the timer itself** after a yes
   - flip or stir reminders halfway through a timer
   - burner-off checks whenever a burner is no longer needed
6. **End**: a final double-check that every burner or oven used is off, even if it was confirmed earlier.

Plus, at any point while cooking: **Pause** brings up a safety check (I turned it off / Staying here / Need help). **Coming back** gives a recap: the last confirmed step, then Review / Not sure / Continue.

**Start over** (header button, or "start over" / "another recipe") works from any screen after Start. Cheffy always asks first (Keep cooking / Choose another recipe / Start from the beginning). If anything is still on, it then asks for an explicit burner-off answer before clearing the recipe and its timers (a spoken yes is checked once more, as for every heat-safety question). "Choose another recipe" keeps the ingredients, time and level.

## Design rules (from our research; don't break these)

- **H1 Vision (Martha, 76):** large step text plus spoken readback. Cheffy shows "I heard: …" for every input.
- **H2 Hearing (Erik, 79):** everything spoken is also visible. Timers stay on screen with their names. Alerts are a yellow banner plus a chime that stays until acknowledged.
- **H3 Memory (Lin, 81):** recap on return shows the last *confirmed* step. Graded help: brief cue first, then "More help" gives detail, then a "done when…" check.
- **H4 Balance:** the user sets the pace. **Cheffy never auto-advances, and silence confirms nothing.** Safety questions wait for an explicit answer. Don't repeat the same warning when the user already answered it (e.g. "Staying here" → a shorter warning next time).
- A **spoken** yes (or "okay"/"next" at the final check) to a heat-safety question (preheat, burner-off, final stove check; see `safetyQ()`) is confirmed once more via `S.pending` with `voiceCheck`, showing what was heard. Taps, typed answers and an explicit "it's off" are not re-checked.
- Safety guidance is kept separate from recipe guidance. Every safety question offers **Need help**, which mentions calling 112 (Finland).
- Touch buttons and voice must reach the same intents. Every on-screen choice maps to an intent object.
- Tone: short, warm, plain sentences. One instruction per step.
- **Contrast and size (65+):** text on the tablet screen meets at least 4.5:1 (most of it 7:1) in light and dark mode, and is never smaller than 16px. Button edges and focus rings are at least 3:1. Use the colour tokens, not raw hex: `--hot` is a fill under white text, `--hotTx` is for red text and borders, `--edge` for button borders, `--ok`/`--smute` already switch with `light-dark()`. Don't animate the opacity of anything with text in it.
- **Ageing eyes:** the tablet screen is light by default (warm off-white `--scr`, less glare than pure white); dark mode is an opt-in console toggle (`prefs.dark` → `data-theme`), not the system setting. Pale tinted boxes (`--brand2`) always get a 2px `--edge2` border, because a yellowed lens hides pale lavender against white. Don't put a purple-outlined button next to a red safety button: use the neutral style (`n:1` in `choices()`).

## Code map (`index.html`, sections are marked `/* ---------- name ---------- */` in the script)

| Section | What's there |
|---|---|
| `data` | `CAT` (ingredients the user can have), `STAPLE` (assumed: oil, salt/pepper, water), `OTHER` (common foods Cheffy recognises but has no recipes for: it names them back and leaves them out instead of saying "I didn't catch that"; they are kept in `S.other` and listed on the Ingredients screen; it also holds two-word foods like "peanut butter" so they are not read as Butter), `ALIAS` (two-word names for a `CAT` ingredient, e.g. "chicken stock" → stock), `FILL` (words that are not foods), `RECIPES` (6 recipes), `ICON` (inline SVGs), `RAIL` (the state bar at the top) |
| `state` | `fresh()` is the session shape. `S` is the live session, `prefs` holds the settings. Saved to localStorage under `cheffy-session2` / `cheffy-prefs2` |
| `output` | `say(text)` = log + render + speak. `speak()` uses the claude.ai `tts` capability, else browser `speechSynthesis`. `chime()` |
| `understanding` | `parse(raw)` is a rule-based intent parser using regexes on normalised text (` word ` with spaces around). Also `catScan` (ingredients, with negation via `NEG`; matches whole words only; on the Ingredients screen it names back any other word in a food list, except words right next to a known food like "chicken thighs"), `parseMins`, `parseLvl`, `INTENTS` and `askClaude()` (an LLM fallback) |
| `conversation engine` | `handle(text, via, it?)` → `dispatch(it)` → `FLOW[state](it)`. Also `go(state)` (enter a state and say its opening line), `enterStep`, `doStep`, `doPause`, `needHelp`, `rank()` (recipe scoring), `reheat()` |
| `timers` | `startTimer`, `tick()` every 250 ms (flip reminders, finish alerts, re-chime after 30 s), `left()` scales by `prefs.speed` |
| `view` | `choices()` (the buttons per state/phase), `render()` (builds the tablet screen from `S`), `tries()` (suggested phrases in the test console), `drawTimers`, `renderLog` |
| `events` | Click delegation (`data-c`, `data-pick`, `data-cat`, `data-try`), console toggles, mic/dictation wiring |

### States and phases

`welcome → pantry → time → level → suggest → preview → step → finish → done`, plus `safety` (pause with heat on), `paused`, `recap` and `restart` (the start-over confirmation; `S.rs = {back, how:'all'|'recipe'|null, ph:'ask'|'off'}`, handled by `askRestart`, `doRestart`, `keepGoing`).

While `S.state === 'step'`, `S.phase` is one of:
- `pre`: preheat question (`step.pre`) must be answered yes before the instruction
- `ask`: instruction shown, waiting for "Did you put it in?" (`step.t.ask`); yes → timer starts
- `off`: step turns heat off; waits for confirmation (`step.off`)
- `do`: normal step; Next / Previous / Repeat / More help

`S.heat` is the list of heat sources currently on (`'Front burner'`, `'Back burner'`, `'Oven'`). Steps add to it with `on:` and remove with `off:[…]`. A pause with "I turned it off" moves them into `S.pausedOff`, and `reheat()` reminds the user to turn them back on when they continue.

### Recipe format

```js
key:{name, serves, mins, lvl /*1 easy 2 medium 3 hard*/, icon /*pot|pan|wok|oven|toast*/, kw:[words that pick it],
  ings:[[ingredientId, 'qty shown', 'qty spoken', optional?1:0]],
  safety:['shown in preview', ...],
  steps:[{
    b:'brief instruction', m:'more help', c:'done when … (lowercase clause)', done:'past-tense summary for recap',
    heat:'Medium heat.', on:'Front burner',               // optional
    pre:'Is the pan hot? …', preHow:'how to tell',        // optional preheat check
    t:{n:'Chicken', m:12, ask:'Did you put in the chicken?', wait:'Okay. Tell me when…',
       flip:{at:6, say:'Flip the chicken now.'}, end:'Check the chicken.'},  // optional timer
    off:['Front burner']                                  // optional burner-off check
  }]}
```
Ingredient ids must exist in `CAT` or `STAPLE`. `used` (burners for the final check) is computed automatically.

### AI recipes (claude.ai only)

`askAIRecipe()` asks Claude (via `sample`) to write a recipe for what the user has, in the recipe format above. `cleanAI()` validates it: it keeps only known heat sources, clamps timers, moves burner-off checks into steps of their own and **adds a burner-off step for anything left on**. The result is stored in `S.ai` with `S.recipe = 'ai'` (`R()` handles both). AI recipes are marked `ai:true`; the preview shows and speaks `AI_WARN` (not reviewed), and every step screen is labelled "AI recipe, not reviewed". The offer ("Ask Claude for a recipe") appears on the Ingredients screen once the user has named any food, and on Recipe ideas. It only works in the claude.ai artifact: on GitHub Pages or a local file the console toggle reads "claude.ai only" and a console note (`#aiNote`) explains how to reach it. It can be switched off in the console (`prefs.ai`). This is a deliberate design trade-off against "one reviewed recipe": present it as such.

## Platform notes

- When published as a claude.ai artifact, the page uses these capabilities through `window.claude.use(...)`: `tts` (Cheffy's voice), `dictation` (mic → text) and `sample` (asks Claude to classify phrases the regex parser missed, and writes AI recipes). **Opened locally, none of these exist**: the page falls back to browser speech synthesis, hides the mic button and skips the Claude intent check. Keep every capability call optional (`null`-safe).
- When `dictation` is unavailable, `browserDictation()` wraps the browser's `SpeechRecognition` / `webkitSpeechRecognition` (Chrome, Edge) in the same interface (`start/stop/onPartial/onFinal/onState`, plus `onError`), and `useDict()` wires either one to the mic button.
- **Hands-free listening** (`prefs.hands`, console toggle, reset to off on every load): a 300 ms loop restarts the mic whenever Cheffy is quiet. `speakingUntil` tracks Cheffy's speech, so the mic stays off while Cheffy talks and for 700 ms after (no echo). In hands-free mode, voice input that isn't understood gets no spoken reply. The mic button is the on-screen off switch.
- Always insert user or recipe text with `esc()` or `textContent`, never raw `innerHTML`.
- Timers default to 20× speed for demos (toggle in the console). The recipe minutes shown are real minutes.
- `window.__cheffy` exposes `{S, handle}` for tests.

## When changing things

- Adding a phrase the parser should understand: add it to the right regex in `parse()`. **Order matters**: safety intents (off / needhelp / staying / pause) are checked first, state-specific parsing comes next, then the generic intents. Add the phrase to `tries()` for that state and to a test scenario.
- Adding a state: give it an entry in `FLOW`, `go()` (opening line), `render()` (screen), `choices()` (buttons), `tries()` and `RAIL`.
- After any change: run `python3 tests/walkthrough.py`, then open the page and look at the screen you touched.
