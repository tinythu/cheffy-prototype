"""Scripted walkthroughs of the Cheffy prototype.

Run:  python3 tests/walkthrough.py            (all scenarios)
      python3 tests/walkthrough.py lin        (one scenario by name)
Needs: pip install playwright && playwright install chromium

Each line in a scenario is something the user types. Special lines:
  FAST<f>   move running timers forward (FAST0.4 keeps 40% of remaining time, FAST0 finishes them)
  SHOT      save a screenshot to tests/shots/
  EXPECT <state>   fail if the session is not in that state (e.g. EXPECT done, EXPECT step/ask)
  WAIT      give an async reply (the fake Claude) time to arrive
  CLICK <css>      click an element (e.g. CLICK #mic, CLICK #tHands)
  VOICE <text>     wait until the (fake) microphone is listening, then speak <text>
  LISTENING / NOT_LISTENING   fail unless the microphone is / is not listening right now
Scenarios listed in VOICE run with a fake browser speech recognizer and a speech synthesizer that
finishes after 300 ms, so the microphone and hands-free code paths can be tested without a mic.
Scenarios listed in MOCK_CLAUDE run with a fake claude.ai `sample` capability that returns AI_RECIPE.
"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").as_uri()
SHOTS = ROOT / "tests" / "shots"

SCENARIOS = {
  "martha_easy_chicken": [
    "Hey Cheffy, I'd like to cook today", "Chicken, potatoes, an onion and eggs", "No eggs actually",
    "That's all", "About half an hour", "Something easy", "EXPECT suggest", "The first one",
    "How much oil?", "I'm ready", "Next", "Next", "EXPECT step/pre", "Not yet", "Yes, it's hot",
    "EXPECT step/ask", "Yes, it's in", "EXPECT step/do", "FAST0.45", "Got it", "Next", "Next",
    "EXPECT step/off", "I've turned it off", "Next", "EXPECT finish", "Yes, everything is off", "EXPECT done"],
  "lin_interrupted": [
    "start", "I have chicken and potatoes", "That's all", "No rush", "Something easy", "1", "I'm ready",
    "Next", "Next", "Yes", "Yes", "Hang on, someone is at the door", "EXPECT safety",
    "I've turned it off", "EXPECT paused", "I'm back", "EXPECT recap", "I'm not sure",
    "Carry on", "EXPECT step/do", "FAST0", "Got it", "Next", "Yes it's off", "Next", "Yes", "EXPECT done"],
  "voice_tap_to_talk": [
    "NOT_LISTENING", "CLICK #mic", "VOICE Hey Cheffy, I'd like to cook today", "EXPECT pantry",
    "NOT_LISTENING", "CLICK #mic", "VOICE I have chicken and potatoes", "EXPECT pantry"],
  "voice_hands_free": [
    "CLICK #tHands", "VOICE start", "EXPECT pantry", "NOT_LISTENING",
    "VOICE I have chicken and potatoes", "VOICE that's all", "VOICE no rush", "VOICE something easy",
    "VOICE the first one", "VOICE I'm ready", "VOICE next", "VOICE next", "EXPECT step/pre",
    "VOICE what a lovely day it is", "EXPECT step/pre", "VOICE no", "EXPECT step/pre",
    "VOICE yes", "EXPECT step/pre", "VOICE yes", "EXPECT step/ask", "VOICE yes", "EXPECT step/do",
    "VOICE the weather is nice today", "EXPECT step/do", "EXPECT step/do",
    "VOICE pause someone is at the door", "EXPECT safety", "VOICE I turned it off", "EXPECT paused",
    "VOICE I'm back", "EXPECT recap", "CLICK #mic", "NOT_LISTENING"],
  "voice_safety_confirm": [
    "CLICK #tHands", "start", "I have chicken and potatoes", "That's all", "No rush", "Something easy", "1",
    "I'm ready", "Next", "Next", "EXPECT step/pre", "VOICE yes", "EXPECT step/pre", "VOICE yes",
    "EXPECT step/ask", "Yes", "EXPECT step/do", "FAST0", "Got it", "Next", "Next", "EXPECT step/off",
    "VOICE yes", "EXPECT step/off", "VOICE no", "EXPECT step/off", "VOICE yes", "VOICE yes",
    "EXPECT step/do", "Next", "EXPECT finish", "VOICE okay", "EXPECT finish", "VOICE yes", "EXPECT done"],
  "erik_hard_two_burners": [
    "I have chicken, potatoes, onion, rice, carrots and soy sauce", "That's all", "No rush", "Make it hard",
    "The stir fry", "I'm ready", "Next", "Yes", "Yes, the lid is on", "Next", "Next", "Pause",
    "I'm staying here", "I'm back", "Show me that step again", "Next", "Yes, it's hot", "Yes",
    "Next", "I don't need a timer", "Next", "EXPECT step/off", "Yes, both off", "Next", "Next",
    "EXPECT finish", "Yes, everything is off", "EXPECT done"],
  "show_all_medium": [
    "start", "Just show me everything", "45 minutes", "Medium is fine", "SHOT", "2", "I'm ready",
    "Next", "Next", "Next", "Not yet", "Yes it is", "Yes", "FAST0.4", "Got it", "Next", "Next",
    "Yes", "FAST0", "Got it", "Next", "Yes it's off", "Next", "Yes", "EXPECT done"],
  "ai_recipe": [
    "start", "I have pasta and tomatoes", "That's all", "EXPECT time", "20 minutes", "Easy", "WAIT", "EXPECT suggest", "The first one", "WAIT",
    "EXPECT preview", "SHOT", "I'm ready", "EXPECT step/do", "Next", "EXPECT step/pre", "Yes", "Yes", "EXPECT step/do",
    "FAST0", "Got it", "Next", "EXPECT step/off", "Yes it's off", "Next", "Next", "Next", "EXPECT step/off",
    "Yes it's off", "Next", "EXPECT finish", "Yes, everything is off", "EXPECT done"],
  "ai_recipe_no_heat": [
    "start", "I have tomatoes", "Ask Claude", "EXPECT time", "30 minutes", "Easy", "WAIT", "EXPECT suggest", "The first one", "EXPECT preview", "I'm ready", "Next", "Pause", "I'm back",
    "Carry on", "EXPECT finish", "Not yet", "EXPECT finish", "Yes, everything is off", "EXPECT done"],
  # Start over mid-cook: Cheffy asks first, "Keep cooking" returns to the step, and with a burner on
  # it waits for an explicit burner-off answer before clearing the recipe.
  "restart_while_cooking": [
    "start", "I have chicken and potatoes", "That's all", "No rush", "Something easy", "1", "I'm ready",
    "Next", "Next", "Yes", "EXPECT step/ask", "Start over", "EXPECT restart", "Never mind, keep cooking",
    "EXPECT step/ask", "CLICK #restartBtn", "EXPECT restart", "Another recipe", "EXPECT restart", "SHOT",
    "Mmm", "EXPECT restart", "Not yet", "EXPECT restart", "I've turned it off", "EXPECT suggest",
    "Let's start again", "EXPECT restart", "Yes", "EXPECT pantry"],
  # A spoken yes to the start-over burner-off question is checked once more before the recipe is cleared.
  "restart_voice_check": [
    "CLICK #tHands", "start", "I have chicken and potatoes", "That's all", "No rush", "Something easy", "1",
    "I'm ready", "Next", "Next", "Yes", "EXPECT step/ask", "Another recipe", "EXPECT restart",
    "VOICE yes", "EXPECT restart", "VOICE no", "EXPECT restart", "VOICE yes", "EXPECT restart",
    "VOICE yes", "EXPECT suggest"],
  "restart_before_cooking": [
    "start", "I have chicken", "Start over", "EXPECT restart", "No", "EXPECT pantry",
    "That's all", "45 minutes", "Start from the beginning", "Yes", "EXPECT pantry"],
  "ai_recipe_known_foods": [
    "start", "I have chicken and potatoes", "Ask Claude", "EXPECT time", "30 minutes", "Easy", "WAIT", "EXPECT suggest", "The first one", "EXPECT preview"],
  "unknown_ingredients": [
    "start", "I have beef and broccoli", "EXPECT pantry", "That's all", "EXPECT pantry",
    "I have pasta, tomatoes and chicken", "No garlic", "SHOT", "That's all", "EXPECT time",
    "No rush", "Something easy", "EXPECT suggest"],
  # Foods not on any list are named back, and two-word foods are not read as one of Cheffy's ingredients.
  "compound_and_unlisted": [
    "start", "I have peanut butter, coconut milk and breadcrumbs", "EXPECT pantry",
    "I have mango and chicken thighs", "No kohlrabi", "I have chicken stock", "SHOT",
    "That's all", "EXPECT time"],
}

# A recipe as Claude might return it. It leaves the front burner on and puts a burner-off inside a
# timer step, so the test also checks that Cheffy adds and splits out the burner-off checks itself.
AI_RECIPE = {
  "name": "Pasta with tomatoes", "serves": 2, "mins": 20, "lvl": 1, "icon": "pot",
  "ings": [{"name": "pasta", "qty": "200 g"}, {"name": "tomatoes", "qty": "3"}],
  "safety": ["Drain the pasta away from you."],
  "steps": [
    {"b": "Fill a pot with water. Turn the back burner to high.", "m": "Use a big pot.", "c": "the water boils",
     "done": "put the water on", "heat": "High heat.", "on": "Back burner"},
    {"b": "Put in the pasta.", "m": "Stir once.", "c": "the pasta is soft", "done": "cooked the pasta", "pre": "Is the water boiling?",
     "t": {"n": "Pasta", "m": 10, "ask": "Is the pasta in?", "end": "Taste a piece."}, "off": ["Back burner"]},
    {"b": "Warm the chopped tomatoes in a pan on the front burner.", "m": "Medium heat.", "c": "they are soft",
     "done": "warmed the tomatoes", "heat": "Medium heat.", "on": "Front burner"},
    {"b": "Mix the pasta and tomatoes.", "m": "Stir well.", "c": "it is mixed", "done": "mixed everything"}]}
# A recipe with no heat at all: the final stove check must still work.
AI_SALAD = {"name": "Tomato salad", "serves": 1, "mins": 10, "lvl": 1, "icon": "pot",
  "ings": [{"name": "tomatoes", "qty": "2"}], "safety": [],
  "steps": [{"b": "Slice the tomatoes.", "c": "they are sliced", "done": "sliced the tomatoes"},
            {"b": "Add salt and oil.", "c": "it is mixed", "done": "seasoned the salad"}]}
VOICE = {"voice_tap_to_talk", "voice_hands_free", "voice_safety_confirm", "restart_voice_check"}
FAKE_SR = """(()=>{let cur=null;window.__sr={starts:0,listening:()=>!!cur};
class F{start(){if(this.on)throw new Error('busy');this.on=1;__sr.starts++;setTimeout(()=>{cur=this;this.onstart&&this.onstart()},20)}
 stop(){if(cur===this){cur=null;setTimeout(()=>this.onend&&this.onend(),10)}}}
window.SpeechRecognition=window.webkitSpeechRecognition=F;
window.__voice=t=>{const r=cur;if(!r)return false;const res=[[{transcript:t}]];res[0].isFinal=true;
 r.onresult({results:res});cur=null;setTimeout(()=>r.onend&&r.onend(),10);return true};
speechSynthesis.speak=u=>{setTimeout(()=>u.onstart&&u.onstart(),10);setTimeout(()=>u.onend&&u.onend(),300)};
speechSynthesis.cancel=()=>{};})();"""
MOCK_CLAUDE = {"ai_recipe": AI_RECIPE, "ai_recipe_no_heat": AI_SALAD, "ai_recipe_known_foods": dict(AI_SALAD, name="Potato slices", ings=[{"name":"potatoes","qty":"2"}], steps=[{"b":"Wash potatoes."},{"b":"Slice potatoes."}])}
FAKE_CLAUDE = """window.claude={use:n=>Promise.resolve(n==='sample'?{json:async()=>{await new Promise(r=>setTimeout(r,200));return %s}}:null)}"""

def state(pg):
    return pg.evaluate('(()=>{const S=__cheffy.S;return S.state+(S.state==="step"?"/"+S.phase:"")})()')

def run(name, lines, browser):
    pg = browser.new_page(viewport={"width": 1200, "height": 1000})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    if name in MOCK_CLAUDE:
        pg.add_init_script(FAKE_CLAUDE % json.dumps(MOCK_CLAUDE[name]))
    if name in VOICE:
        pg.add_init_script(FAKE_SR)
    pg.goto(PAGE)
    pg.evaluate("localStorage.clear()"); pg.reload()
    ok = True
    print(f"\n=== {name} ===")
    for n, l in enumerate(lines):
        if l.startswith("FAST"):
            f = float(l[4:])
            pg.evaluate(f"__cheffy.S.timers.forEach(t=>{{if(t.running)t.end=Date.now()+(t.end-Date.now())*{f}}})")
            pg.wait_for_timeout(400)
            alert = pg.inner_text("#alertT").replace("\n", " / ") if pg.is_visible("#alert") else "(no alert)"
            print(f"   [timers {l}] alert: {alert}")
        elif l == "WAIT":
            pg.wait_for_timeout(600)
            print(f"   [waited] {state(pg):16} | {pg.inner_text('#capt')[:110]}")
        elif l == "SHOT":
            SHOTS.mkdir(parents=True, exist_ok=True)
            p = SHOTS / f"{name}_{n}_{state(pg).replace('/', '-')}.png"
            pg.screenshot(path=str(p)); print(f"   [screenshot] {p}")
        elif l.startswith("CLICK "):
            pg.click(l[6:]); pg.wait_for_timeout(100)
            print(f"   [click {l[6:]}] mic: {pg.inner_text('#mic')!r}")
        elif l.startswith("VOICE "):
            try:
                pg.wait_for_function("__sr.listening()", timeout=5000)
            except Exception:
                ok = False; print(f"   !! microphone never started listening before {l[6:]!r}", pg.evaluate("[__sr.starts,__cheffy.S.state,document.querySelector('#mic').innerText]")); continue
            pg.evaluate("t=>__voice(t)", l[6:]); pg.wait_for_timeout(150)
            print(f"{'(voice) '+l[6:]!r:46} -> {state(pg):16} | {pg.inner_text('#capt')[:110]}")
        elif l in ("LISTENING", "NOT_LISTENING"):
            if pg.evaluate("__sr.listening()") != (l == "LISTENING"):
                ok = False; print(f"   !! expected {l}")
        elif l.startswith("EXPECT "):
            want, got = l[7:], state(pg)
            if not got.startswith(want):
                ok = False; print(f"   !! expected {want}, got {got}")
        else:
            pg.fill("#sayI", l); pg.press("#sayI", "Enter"); pg.wait_for_timeout(100)
            print(f"{l!r:46} -> {state(pg):16} | {pg.inner_text('#capt')[:110]}")
    if errs: ok = False; print("   !! JS errors:", errs)
    print("PASS" if ok else "FAIL")
    pg.close()
    return ok

if __name__ == "__main__":
    pick = sys.argv[1:] or list(SCENARIOS)
    with sync_playwright() as p:
        import os
        b = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
        results = {k: run(k, SCENARIOS[k], b) for k in SCENARIOS if any(x in k for x in pick)}
        b.close()
    print("\nSummary:", ", ".join(f"{k}: {'PASS' if v else 'FAIL'}" for k, v in results.items()))
    sys.exit(0 if all(results.values()) else 1)
