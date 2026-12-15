"""Scripted walkthroughs of the Cheffy prototype.

Run:  python3 tests/walkthrough.py            (all scenarios)
      python3 tests/walkthrough.py lin        (one scenario by name)
Needs: pip install playwright && playwright install chromium

Each line in a scenario is something the user types. Special lines:
  FAST<f>   move running timers forward (FAST0.4 keeps 40% of remaining time, FAST0 finishes them)
  SHOT      save a screenshot to tests/shots/
  EXPECT <state>   fail if the session is not in that state (e.g. EXPECT done, EXPECT step/ask)
"""
import sys, pathlib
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
  "erik_hard_two_burners": [
    "I have chicken, potatoes, rice, carrots and soy sauce", "That's all", "No rush", "Make it hard",
    "The stir fry", "I'm ready", "Next", "Yes", "Yes, the lid is on", "Next", "Next", "Pause",
    "I'm staying here", "I'm back", "Show me that step again", "Next", "Yes, it's hot", "Yes",
    "Next", "I don't need a timer", "Next", "EXPECT step/off", "Yes, both off", "Next", "Next",
    "EXPECT finish", "Yes, everything is off", "EXPECT done"],
  "show_all_medium": [
    "start", "Just show me everything", "45 minutes", "Medium is fine", "SHOT", "2", "I'm ready",
    "Next", "Next", "Next", "Not yet", "Yes it is", "Yes", "FAST0.4", "Got it", "Next", "Next",
    "Yes", "FAST0", "Got it", "Next", "Yes it's off", "Next", "Yes", "EXPECT done"],
  "unknown_ingredients": [
    "start", "I have beef and broccoli", "EXPECT pantry", "That's all", "EXPECT pantry",
    "I have pasta, tomatoes and chicken", "No garlic", "SHOT", "That's all", "EXPECT time",
    "No rush", "Something easy", "EXPECT suggest"],
}

def state(pg):
    return pg.evaluate('(()=>{const S=__cheffy.S;return S.state+(S.state==="step"?"/"+S.phase:"")})()')

def run(name, lines, browser):
    pg = browser.new_page(viewport={"width": 1200, "height": 1000})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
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
        elif l == "SHOT":
            SHOTS.mkdir(parents=True, exist_ok=True)
            p = SHOTS / f"{name}_{n}_{state(pg).replace('/', '-')}.png"
            pg.screenshot(path=str(p)); print(f"   [screenshot] {p}")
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
        b = p.chromium.launch()
        results = {k: run(k, SCENARIOS[k], b) for k in SCENARIOS if any(x in k for x in pick)}
        b.close()
    print("\nSummary:", ", ".join(f"{k}: {'PASS' if v else 'FAIL'}" for k, v in results.items()))
    sys.exit(0 if all(results.values()) else 1)
