# Cheffy · Voice-guided cooking prototype

**[Open the public Cheffy demo](https://cheffy-hti560.deluxechar64.chatgpt.site/)**

Try a cooking conversation using speech, touch or text. The public demo combines browser voice controls with AI recipe suggestions from Groq. No account, installation or personal API key is required.

> **Simulation only. Keep appliances off.** Timers run at 20× speed by default. Cheffy cannot sense a stove, and generated instructions may be unsafe.

## Try a walkthrough

Open the public demo in Chrome or Edge. For voice input, tap **Tap and speak** before each phrase and allow microphone access when prompted. Wait for Cheffy to finish speaking before replying. You can switch to buttons or type in the **Test console** and press **Send** at any time.

1. Tap **Start cooking** or say “Hey Cheffy, I’d like to cook today.”
2. Select **Potatoes**, **Rice**, **Butter** and **Dill**, or say “I have potatoes, rice, butter and dill.” Check the readback. Tap a selected ingredient again to remove it.
3. Choose **That's all**, then **45 min** and **Medium**. With **AI recipes** on, Cheffy automatically requests a recipe. Allow a few seconds. The dish can vary between attempts.
4. Tap a recipe or say “The first one.” Check the ingredients, time and safety notes. AI recipes are marked **Not reviewed**.
5. Say “I’m ready” to begin. Try “Repeat,” “More help” or “Next.” When Cheffy asks whether to start a timer, answer as part of the simulation. Watch for the named timer and alert.
6. Tap **Pause** or **Simulate doorbell (Lin)**. Answer any simulated stove question, then say “I’m back.” Choose **Review** to revisit the interrupted step before continuing.
7. Complete the final stove check, or tap **Start over** to change recipes or begin again.

## Controls and troubleshooting

| What you want to do | How to do it |
|---|---|
| Speak without tapping each time | Turn on **Hands-free listening** in the test console. Tap the microphone to stop. Hands-free mode resets on reload. |
| Adjust the display or sound | Use **Text size**, **Screen colours** or **Cheffy's voice**. Muting speech keeps the captions visible. |
| Try a recipe without AI | Turn **AI recipes** off, select **Chicken**, **That's all**, **30 min** and **Easy**. Choose **Pan-fried chicken**. |
| Recover from “No matching recipe” | Wait a minute and tap **Try AI recipe** if available. You can also change the ingredients, time or difficulty. The hosted service limits repeated requests, and an invalid AI response can produce the same message. |
| Browse without entering ingredients | Choose **Show all recipes**. This bypasses pantry filtering and shows up to three ranked built-in suggestions. |
| Use Cheffy if the microphone is unavailable | Check browser microphone permissions or use the touch buttons and text console. |

## How recipe suggestions work

Cheffy compares your pantry, available time and difficulty with six built-in recipes. It assumes oil, salt, pepper and water are available. You can also speak or type foods outside the button list.

With AI enabled, Cheffy requests one additional recipe. The server sends ingredient names, time and difficulty to Groq. The browser checks the returned ingredient list, time, difficulty and step structure before showing a suggestion. If generation fails, matching built-in recipes can still appear. There is no automatic retry or recipe cache.

The browser handles command matching, timers and step progression. Voice recognition may send audio to the browser’s speech provider. Session progress and preferences are stored locally. Use sample data and explain this to participants before testing.

## Known limitations

- Speech recognition and command matching can misinterpret negative answers. For example, “I have not turned it off” can register as confirmation.
- Resuming after a pause or reload can skip an unfinished check. An unrelated command or a later timer can clear an alert.
- AI instructions can contain unsafe hints, steps in the wrong order or undeclared ingredients. A successful ingredient check does not verify the cooking guidance.
- The prototype displays 112 for emergencies in Finland.

## About the project

Cheffy is a voice-guided cooking assistant for independent home cooks aged 65+. This repository holds the **interactive web prototype of Cheffy's conversational flow**, used for scenario walkthroughs with our three personas (Martha: reduced vision, Erik: reduced hearing, Lin: memory lapses).

**Design question:** How can Cheffy support safer cooking without disrupting the user's cookflow or reducing their independence?

Group project, Tampere University. Team: Khanh Dinh, Yue (Dora) Du, Lisa Thanh Thanh Lam, Manh Nguyen, Andrea Ochoa Torres.

### Design hypotheses it tests

| | Hypothesis | In the prototype |
|---|---|---|
| H1 Vision | Large step text and spoken readback support accurate timing. | Large text, "I heard: …" readback, spoken quantities |
| H2 Hearing | Persistent visual alerts complement voice reminders. | Named on-screen timers, yellow alert banner and chime, voice-off mode |
| H3 Memory | A step recap supports recovery after interruptions. | Last-confirmed-step recap, Review / Not sure / Continue |
| H4 Balance | Brief, timely safety reminders protect users while keeping them in control. | No auto-advance, silence confirms nothing, explicit stove checks |

## Versions and hosting

| Version | Intended use |
|---|---|
| [Public Cheffy demo](https://cheffy-hti560.deluxechar64.chatgpt.site/) | Use this link for presentations and user walkthroughs. ChatGPT Sites hosts the interface and the recipe endpoint together. |
| [GitHub Pages](https://tinythu.github.io/cheffy-prototype/) or local `index.html` | Static version with built-in recipes and browser speech where supported. GitHub Pages cannot run the recipe server. |
| [Local development](#run-locally) | Run this repository with your own provider key to test changes. |
| [Original Claude artifact](https://claude.ai/artifact/FqgR5VdEtDEQeYjo6UhV7d) | Earlier version. Access, microphone and AI capabilities depend on the Claude workspace and plan. |

**For maintainers:** Pushing to GitHub does not update the public ChatGPT Sites deployment. Sync changes to the separate Sites project, rebuild and publish it. The hosted version uses a Worker adapter, a server-side Groq secret, additional request limits and handling for a single recipe wrapped in a list. The local version uses Node.js.

## Run locally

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

Open [localhost:8000](http://localhost:8000) and follow the [walkthrough](#try-a-walkthrough). Restart the server after changing settings. Keep `.env` private.

The server uses the OpenAI Chat Completions format. To switch providers, replace the key and change `LLM_BASE_URL` (including the API version prefix) and `LLM_MODEL`. The provider must accept JSON object mode and `max_completion_tokens`.

The frontend calls `/api/recipe` on the same origin. A GET response of `{"enabled":true}` confirms that a key is configured. Run the walkthrough to verify generation. For separate hosting, set `FRONTEND_ORIGIN` on the server to the exact frontend origin and set `recipeAPI` in `index.html` to the HTTPS endpoint. Keep provider keys server-side. The endpoint is unauthenticated, so apply spending limits and rate controls before exposing a new deployment.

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
