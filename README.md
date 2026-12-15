# Cheffy: conversational prototype

Cheffy is a voice-guided cooking assistant for independent home cooks aged 65+. This repository holds the **interactive web prototype of Cheffy's conversational flow**, used for scenario walkthroughs with our three personas (Martha: reduced vision, Erik: reduced hearing, Lin: memory lapses).

**Design question:** How can Cheffy support safer cooking without disrupting the user's cookflow or reducing their independence?

Group project, Tampere University. Team: Khanh Dinh, Yue (Dora) Du, Lisa Thanh Thanh Lam, Manh Nguyen, Andrea Ochoa Torres.

## Try it

- **Live demo:** https://tinythu.github.io/cheffy-prototype/
- **claude.ai version (with AI recipes):** https://claude.ai/artifact/FqgR5VdEtDEQeYjo6UhV7d (currently the mic feature and AI feature doesn't work with claude artifact unless you are on claude team plan)
- **Locally:** download or clone the repo and open `index.html` in Chrome. No install or build step is needed.

Talk to Cheffy with the big touch buttons, or type what the user says in the **test console** on the right. The console also lets you mute the voice (Erik's noisy kitchen), switch to extra-large text (Martha), simulate a doorbell interruption (Lin), turn on hands-free listening, speed up timers, turn [AI recipes](#ai-written-recipes-claudeai-only) on or off, and copy the transcript.

## The conversation flow

1. **Start**: "Hey Cheffy, I'd like to cook today", or Cheffy opens.
2. **Ingredients**: the user lists what they have, or Cheffy asks.
3. **Time and difficulty**: Cheffy asks how much time the user has and whether it should be easy, medium or hard.
4. **Recipe selection**: Cheffy suggests the best matches and the user chooses.
5. **Walkthrough**: preheat checks, "Did you put in the chicken? OK, starting the timer for 5 minutes", flip reminders, and burner-off checks.
6. **End**: a final double-check that the stove and oven are off.

If the user names foods Cheffy has no recipes for, Cheffy says so and leaves them out: *"Sorry, my ingredient list is limited for now, so I don't have recipes with pasta or tomatoes yet. I'll leave them out."* The Ingredients screen lists them too. In the claude.ai version, the user can instead [ask Claude to write a recipe](#ai-written-recipes-claudeai-only).

At any point, **Pause** triggers a hob safety check, and coming back gives a **recap** of the last confirmed step.

**Start over:** tap **Start over** at the top of the tablet, or say "start over" or "another recipe". Cheffy asks first: *Keep cooking*, *Choose another recipe* (keeps the ingredients) or *Start from the beginning*. If a burner or the oven is still on, Cheffy asks the user to confirm it is off before it stops the recipe.

### Design hypotheses it tests

| | Hypothesis | In the prototype |
|---|---|---|
| H1 Vision | Large step text and spoken readback support accurate timing. | Large text, "I heard: …" readback, spoken quantities |
| H2 Hearing | Persistent visual alerts complement voice reminders. | Named on-screen timers, yellow alert banner and chime, voice-off mode |
| H3 Memory | A step recap supports recovery after interruptions. | Last-confirmed-step recap, Review / Not sure / Continue |
| H4 Balance | Brief, timely safety reminders protect users while keeping them in control. | No auto-advance, silence confirms nothing, explicit stove checks |

## AI-written recipes (claude.ai only)

Cheffy's own six recipes were written and checked for the prototype. When the user has ingredients those recipes don't use, the claude.ai version can ask Claude to write a new recipe for what they have.

**How to try it:** AI recipes need Claude, so they only work when `index.html` is opened as a **claude.ai artifact**: [open the claude.ai version](https://claude.ai/artifact/FqgR5VdEtDEQeYjo6UhV7d). They do **not** work on the GitHub Pages demo or from a local file (the console's **AI recipes** setting then reads "claude.ai only"). In the claude.ai version, name what you have (e.g. "I have pasta and tomatoes"), then tap **Ask Claude for a recipe** or say "Ask Claude". The button appears on the Ingredients screen as soon as you have named any food, and on the Recipe ideas screen.

**What the user is told:** an AI recipe is never presented as a reviewed one.
- The preview shows a yellow **⚠ Not reviewed** box, and Cheffy says it aloud: *"This recipe was written by AI just now and has not been reviewed by the Cheffy team. Cooking times and temperatures may not be right. Check that meat, fish and eggs are cooked all the way through."*
- Every step screen is labelled **AI recipe, not reviewed**.
- The button itself is subtitled "Written by AI, not reviewed".

**Safety checks that still apply:** Claude must reply in Cheffy's own step format, and Cheffy checks the reply before using it.
- Preheat checks, timers started after "yes", flip reminders and burner-off checks work as in Cheffy's own recipes.
- Only the front burner, back burner and oven are allowed, and timers are limited to sensible lengths.
- If Claude leaves a burner or the oven on, Cheffy adds a step to turn it off.
- The final stove check always runs, even for a recipe that uses no heat.
- If Claude fails or sends back something unusable, Cheffy says *"Sorry, I couldn't get a recipe from Claude right now"* and the user can try again or pick one of Cheffy's recipes.

**Turning it off:** the **AI recipes** toggle in the test console hides the option, so sessions can be run with or without it.

**A design trade-off to discuss:** the first prototype offered only reviewed recipes on purpose, which fits the design question about safer cooking. AI recipes make Cheffy far more flexible, but their cooking times and temperatures have not been checked by anyone. We present this as a trade-off between flexibility and safety, not a settled feature.

## Repository layout

```
index.html              the whole prototype (HTML + CSS + JS, no dependencies)
CLAUDE.md               developer guide: flow, design rules, code map, recipe format
tests/walkthrough.py    scripted persona walkthroughs (Playwright)
```

## Testing

```bash
pip install playwright && playwright install chromium
python3 tests/walkthrough.py          # all scenarios
python3 tests/walkthrough.py lin      # one scenario
```

The scenarios cover the three personas, voice input (`voice_tap_to_talk`, `voice_hands_free`, `voice_safety_confirm`, with a fake microphone), "show all recipes", foods without recipes (`unknown_ingredients`) and AI recipes (`ai_recipe`, `ai_recipe_no_heat`). The AI scenarios use a fake Claude that returns a fixed recipe, so they run locally; they check Cheffy's handling of the recipe, not the quality of real Claude recipes.

## Notes

- Cheffy's own recipes are sample content written for the prototype and have not been reviewed by a dietitian. AI-written recipes have not been reviewed at all.
- **Voice input** works on claude.ai (Claude's dictation) and, anywhere else, in Chrome or Edge (the browser's own speech recognition, which sends audio to Google: mention this in consent information for user tests). Firefox and most Safari versions have no voice input; use the buttons or type.
  - **Tap and speak**: tap the mic button before each sentence.
  - **Hands-free listening** (test console, off by default and off again after each reload): the mic stays on whenever Cheffy is not talking, so Lin can say "Pause" without touching the screen. The mic button shows it is on and turns it off with one tap. Speech Cheffy doesn't understand gets no spoken reply.
  - **Spoken yes to a safety question is checked once more.** Background talk with words like "sure" or "it is" can sound like yes. So when the answer to "Is the pan hot?", "Is the burner off now?" or the final stove check comes by voice, Cheffy shows what it heard and asks again: *"I heard “what a lovely day it is”. Just to check: Is the pan hot? Say yes, or tap Yes."* A tap, or a clear statement like "I turned it off", needs no second check.
- Cheffy's Claude voice, the Claude intent check and AI recipes work only when the page is opened as a published claude.ai artifact. Opened anywhere else, Cheffy speaks with the browser's built-in voice.
- The emergency number shown is 112 (Finland).
