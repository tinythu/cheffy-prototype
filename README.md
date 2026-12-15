# Cheffy: conversational prototype

Cheffy is a voice-guided cooking assistant for independent home cooks aged 65+. This repository holds the **interactive web prototype of Cheffy's conversational flow**, used for scenario walkthroughs with our three personas (Martha: reduced vision, Erik: reduced hearing, Lin: memory lapses).

**Design question:** How can Cheffy support safer cooking without disrupting the user's cookflow or reducing their independence?

Group project, Tampere University. Team: Khanh Dinh, Yue (Dora) Du, Lisa Thanh Thanh Lam, Manh Nguyen, Andrea Ochoa Torres.

## Try it

- **Live demo:** https://tinythu.github.io/cheffy-prototype/
- **Locally:** download or clone the repo and open `index.html` in Chrome. No install or build step is needed.

Talk to Cheffy with the big touch buttons, or type what the user says in the **test console** on the right. The console also lets you mute the voice (Erik's noisy kitchen), switch to extra-large text (Martha), simulate a doorbell interruption (Lin), speed up timers, and copy the transcript.

## The conversation flow

1. **Start**: "Hey Cheffy, I'd like to cook today", or Cheffy opens.
2. **Ingredients**: the user lists what they have, or Cheffy asks.
3. **Time and difficulty**: Cheffy asks how much time the user has and whether it should be easy, medium or hard.
4. **Recipe selection**: Cheffy suggests the best matches and the user chooses.
5. **Walkthrough**: preheat checks, "Did you put in the chicken? OK, starting the timer for 5 minutes", flip reminders, and burner-off checks.
6. **End**: a final double-check that the stove and oven are off.

If the user names foods Cheffy has no recipes for, Cheffy apologises that its ingredient list is limited and leaves them out. In the claude.ai version, the user can instead **ask Claude to write a recipe** for what they have. Such recipes are clearly marked as written by AI and not reviewed, and they keep all of Cheffy's safety checks.

At any point, **Pause** triggers a hob safety check, and coming back gives a **recap** of the last confirmed step.

### Design hypotheses it tests

| | Hypothesis | In the prototype |
|---|---|---|
| H1 Vision | Large step text and spoken readback support accurate timing. | Large text, "I heard: …" readback, spoken quantities |
| H2 Hearing | Persistent visual alerts complement voice reminders. | Named on-screen timers, yellow alert banner and chime, voice-off mode |
| H3 Memory | A step recap supports recovery after interruptions. | Last-confirmed-step recap, Review / Not sure / Continue |
| H4 Balance | Brief, timely safety reminders protect users while keeping them in control. | No auto-advance, silence confirms nothing, explicit stove checks |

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

## Notes

- Recipes are sample content written for the prototype and have not been reviewed by a dietitian.
- Voice input, Cheffy's Claude voice and the Claude intent check work only when the page is opened as a published claude.ai artifact. Opened anywhere else, Cheffy speaks with the browser's built-in voice and you interact by buttons or typing.
- The emergency number shown is 112 (Finland).
