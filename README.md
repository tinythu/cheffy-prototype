# Cheffy · Voice-guided cooking prototype

**[Open the public Cheffy demo](https://cheffy-hti560.deluxechar64.chatgpt.site/)**

Cheffy is a voice-guided cooking prototype for independent home cooks aged 65+. Use speech, touch or text to choose a recipe based on the ingredients you have and follow it one step at a time. No account, installation or personal API key is required.

> **Simulation only. Keep appliances off.** Timers run at 20× speed by default. Cheffy cannot sense a stove, and generated instructions may be unsafe.

## Try the demo

Open the link above in Chrome or Edge. For voice input, tap **Tap and speak** before each phrase and allow microphone access when prompted. Wait for Cheffy to finish speaking before replying. You can switch to buttons or type in the **Test console** and press **Send** at any time.

1. Tap **Start cooking** or say “Hey Cheffy, I’d like to cook today.”
2. Select **Potatoes**, **Rice**, **Butter** and **Dill**, or say “I have potatoes, rice, butter and dill.” Check the readback. Tap a selected ingredient again to remove it.
3. Choose one of two paths.
   - **Suggest a recipe now** opens an AI recipe preview directly, with no extra questions. Skip to step 5.
   - **Set time and difficulty** asks for your preferences. Choose **45 min** and **Medium** to see personalised suggestions.
4. Tap a recipe or say “The first one.” Check the ingredients, time and safety notes. AI recipes are marked **Not reviewed**.
5. Say “I’m ready” to begin. Try “Repeat,” “More help” or “Next.” When Cheffy asks whether to start a timer, answer as part of the simulation. Watch for the named timer and alert.
6. Tap **Pause** or **Simulate doorbell (Lin)**. Answer any simulated stove question, then say “I’m back.” Choose **Review** to revisit the interrupted step before continuing.
7. Complete the final stove check, or tap **Start over** to change recipes or begin again.

## Controls and troubleshooting

| What you want to do | How to do it |
|---|---|
| Speak without tapping each time | Turn on **Hands-free listening** in the test console. Tap the microphone to stop. Hands-free mode resets on reload. |
| Adjust the display or sound | Use **Text size**, **Screen colours** or **Cheffy's voice**. Muting speech keeps the captions visible. |
| Try a recipe without AI | Turn **AI recipes** off, select **Chicken**, **Set time and difficulty**, **30 min** and **Easy**. Choose **Pan-fried chicken**. |
| Recover from “No matching recipe” | Wait a minute and tap **Try AI recipe** if available. You can also change the ingredients, time or difficulty. The hosted service limits repeated requests, and an invalid AI response can produce the same message. |
| Browse without entering ingredients | Choose **Show all recipes**. This bypasses pantry filtering and shows up to three ranked built-in suggestions. |
| Use Cheffy if the microphone is unavailable | Check browser microphone permissions or use the touch buttons and text console. |

## How recipe suggestions work

Cheffy compares your pantry, available time and difficulty with six built-in recipes. It assumes oil, salt, pepper and water are available. You can also speak or type foods outside the button list.

With AI enabled, the quick option requests one easy recipe without asking for a time limit. The personalised option requests one AI recipe alongside any matching built-in recipes. The server sends ingredient names, time and difficulty to Groq. The browser checks the returned ingredient list, time, difficulty and step structure before showing a suggestion. If generation fails, matching built-in recipes can still appear. There is no automatic retry or recipe cache.

The browser handles command matching, timers and step progression. Voice recognition may send audio to the browser’s speech provider. Session progress and preferences are stored locally. Use sample data and explain this to participants before testing.

## Known limitations

- Speech recognition and command matching can misinterpret negative answers. For example, “I have not turned it off” can register as confirmation.
- Resuming after a pause or reload can skip an unfinished check. An unrelated command or a later timer can clear an alert.
- AI instructions can contain unsafe hints, steps in the wrong order or undeclared ingredients. A successful ingredient check does not verify the cooking guidance.
- The prototype displays 112 for emergencies in Finland.

## What the demo explores

How can Cheffy support safer cooking while letting people work at their own pace? Our Tampere University team designed three scenarios to explore that question.

| Scenario | What to try |
|---|---|
| Martha has reduced vision | Set **Text size** to **Extra large**. Speak an ingredient list and listen to Cheffy’s readback. |
| Erik has reduced hearing | Turn **Cheffy's voice** off. Follow the captions and watch for the named timer and yellow alert. |
| Lin experiences memory lapses | Select **Simulate doorbell (Lin)** during a step. On return, listen to the recap and choose **Review**. |

**Project team** — Khanh Dinh, Yue (Dora) Du, Lisa Thanh Thanh Lam, Manh Nguyen and Andrea Ochoa Torres.
