# Cheffy: conversational prototype

Cheffy is a voice-guided cooking assistant for independent home cooks aged 65+. This repository holds the **interactive web prototype of Cheffy's conversational flow**, used for scenario walkthroughs with our three personas (Martha: reduced vision, Erik: reduced hearing, Lin: memory lapses).

**Design question:** How can Cheffy support safer cooking without disrupting the user's cookflow or reducing their independence?

Group project, Tampere University. Team: Khanh Dinh, Yue (Dora) Du, Lisa Thanh Thanh Lam, Manh Nguyen, Andrea Ochoa Torres.

**For simulated walkthroughs only.** Timers run at 20× speed by default. Cheffy cannot sense a stove or verify cooking instructions. See [known limitations](#known-limitations) before testing.

## Choose a demo

| Version | What to expect |
|---|---|
| [GitHub Pages](https://tinythu.github.io/cheffy-prototype/) or local `index.html` | Six built-in recipes, touch, typed input and browser speech where supported. Pages needs a separate backend for AI recipes. |
| [Local combined demo](#run-the-combined-demo) | Browser speech plus AI recipes through a server-side provider key. No Claude account required. |
| [Original Claude artifact](https://claude.ai/artifact/FqgR5VdEtDEQeYjo6UhV7d) | Separate shared version. Access, microphone and AI capabilities depend on the Claude workspace and plan. This repository does not update the artifact. |

## Run the combined demo

Use Node.js 22+ and Chrome or Edge. No npm dependencies are required. From the repository root, copy the example without overwriting existing settings.

```sh
cp -n .env.example .env
```

Create a [Groq API key](https://console.groq.com/keys). Open `.env` and fill in the first value. The example uses the configuration tested with Cheffy.

```dotenv
LLM_API_KEY=your_private_key_here
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b
```

Start the local server and keep the terminal open.

```sh
node --env-file=.env server.mjs
```

Open http://localhost:8000, grant microphone access and check that **AI recipes** shows **On**. Tap **Start cooking**, choose potatoes, rice, butter and dill, then **That's all**, **45 min** and **Medium**. Tap the microphone and say “the first one” to preview a match. Say “I'm ready” to begin. Hands-free listening is optional. Timers default to 20× for demonstration.

The server uses the OpenAI Chat Completions format. To switch providers, replace the key and change `LLM_BASE_URL` (including the API version prefix) and `LLM_MODEL`. The provider must accept JSON object mode and `max_completion_tokens`. Restart the server after changing settings. Never put secrets in HTML, commits or frontend build variables. Opening index.html directly still supports built-in recipes and browser speech.

## Hosting from GitHub

- **One deployment** — Import this repo into a Node serverless host such as Vercel with the repository root as the project root, no build command and no framework. Set the three LLM variables in the host's environment settings. The frontend calls `/api/recipe` on the same origin. Check that GET /api/recipe returns `{"enabled":true}` and run the example above. This flag checks key presence only.
- **Keep GitHub Pages** — Deploy the API separately, set its `FRONTEND_ORIGIN` to `https://tinythu.github.io` (no path or trailing slash), and set `recipeAPI` in index.html to the deployed HTTPS endpoint including `/api/recipe`. Publish the frontend to Pages. GitHub Pages cannot run the server function. Never publish .env.
- **Before public use** — Set provider spending limits and host-level access controls or rate limits. The endpoint is unauthenticated. Its 12 calls per minute limit is per running process. CORS does not prevent non-browser clients from using your quota.

## The conversation flow

1. **Start**: "Hey Cheffy, I'd like to cook today", or Cheffy opens.
2. **Ingredients**: the user lists what they have, or Cheffy asks.
3. **Time and difficulty**: Cheffy asks how much time the user has and whether it should be easy, medium or hard.
4. **Recipe selection**: Cheffy suggests the best matches and the user chooses.
5. **Walkthrough**: preheat checks, "Did you put in the chicken? OK, starting the timer for 5 minutes", flip reminders, and burner-off checks.
6. **End**: a final double-check that the stove and oven are off.

With AI enabled, foods outside the button list can be spoken or typed. Review the readback and correct mistakes before continuing. The built-in matcher requires all mandatory ingredients and respects time and difficulty. **Show all recipes** deliberately bypasses pantry filtering.

During a step, **Pause** asks about the hob if Cheffy tracks an active heat source. Returning gives a **recap** of the last confirmed step.

**Start over:** tap **Start over** at the top of the tablet, or say "start over" or "another recipe". Cheffy asks first: *Keep cooking*, *Choose another recipe* (keeps the ingredients) or *Start from the beginning*. If a burner or the oven is still on, Cheffy asks the user to confirm it is off before it stops the recipe.

### Design hypotheses it tests

| | Hypothesis | In the prototype |
|---|---|---|
| H1 Vision | Large step text and spoken readback support accurate timing. | Large text, "I heard: …" readback, spoken quantities |
| H2 Hearing | Persistent visual alerts complement voice reminders. | Named on-screen timers, yellow alert banner and chime, voice-off mode |
| H3 Memory | A step recap supports recovery after interruptions. | Last-confirmed-step recap, Review / Not sure / Continue |
| H4 Balance | Brief, timely safety reminders protect users while keeping them in control. | No auto-advance, silence confirms nothing, explicit stove checks |

## AI recipe behavior

With AI enabled and a pantry selected, Cheffy requests one new recipe after difficulty selection and offers it alongside matching built-in recipes. The model receives ingredient names, time and difficulty. Browser speech recognition handles microphone audio separately. Voice commands, step transitions, timers and confirmations stay in the browser. The original Claude artifact adapter remains optional.

Cheffy checks the returned ingredient list against the pantry plus oil, salt, pepper and water. It checks time and level, limits timers and adds missing heat-off checks. It cannot certify free-text instructions, quantities, temperatures or food safety. AI recipes carry a visible and spoken warning. Review them before use. If generation fails, built-in matches remain available. Try AI again or adjust the pantry.

## Known limitations

- **Speech and safety.** The local parser can mistake “I have not turned it off” for confirmation. “Okay” can advance a preheat check. Resuming after a pause or reload can skip an unfinished check. The stove indicator reflects software state only.
- **Generated instructions.** Even a matching ingredient list can accompany unsafe hints, steps in the wrong order or undeclared ingredients in the text. Use fictional scenarios and keep appliances off.
- **Alerts.** An unrelated command can clear a timer banner. A later timer can replace an earlier alert.
- **No matching recipe.** A provider error, unexpected JSON shape or failed ingredient, time or difficulty check can produce the same message. There is no automatic retry or recipe cache. Try **Try AI recipe** again. For a fallback without AI, choose chicken, 30 minutes and Easy.
- **Privacy.** Browser speech recognition may send audio to an external service. The recipe endpoint sends the pantry, time and difficulty to the configured model provider. The browser stores session progress and preferences locally. Use sample data and explain this to participants.

## Repository layout

```
index.html              the browser interface and cooking logic (HTML + CSS + JS, no dependencies)
CLAUDE.md               developer guide: flow, design rules, code map, recipe format
api/recipe.mjs          server-side recipe endpoint
server.mjs              local web server
tests/walkthrough.py    scripted persona walkthroughs (Playwright)
tests/recipe_service.py  full browser-to-backend test with a mock model
```

## Testing

```bash
pip install playwright && playwright install chromium
python3 tests/walkthrough.py          # all scenarios
python3 tests/walkthrough.py lin      # one scenario
python3 tests/recipe_service.py       # requires Node.js
# Set BROWSER_CHANNEL=chrome to use installed Chrome instead of bundled Chromium
```

The walkthroughs cover the three personas, voice commands, restart, pantry handling and the optional Claude adapter. The service test runs a real local Node server against a mock provider and checks ingredient rejection and spoken selection. Both suites simulate microphone input and require no live API key. They do not measure real speech accuracy or validate the safety of generated recipes.

## Voice controls

- **Tap and speak** starts listening for one utterance. Allow microphone access when prompted. Use localhost or HTTPS for the browser demo.
- **Hands-free listening** is optional and resets to off on reload. It restarts the mic between spoken responses. Tap the mic to stop.
- **Touch and text** remain available if speech is unsupported. Browser voices vary by device. The test console also supports muted speech, dark mode and larger text.
- The prototype displays 112 for emergencies in Finland.
