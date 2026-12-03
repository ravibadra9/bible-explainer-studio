"""Layout check for a plan BEFORE any image exists (any AI agent can run it). usage: python tools/layout_check.py <folder with plan.json>
Builds the timeline the render app would build (voice timing estimated at the narrator's pace, typical shapes:
characters 1:2, props 1:1) and lists: text/props outside the frame (after the camera crop zoom), overlapping texts,
text or props on faces, props on screen < 0.8 s, 3+ things entering within 0.5 s, empty boards. Fix every ERROR in the plan."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import resolve, layout  # noqa: E402
proj = Path(sys.argv[1])
tl, _ = resolve.resolve(proj, None, fix=False)
iss = layout.check(tl)
err = [i for i in iss if i["level"] == "error"]
for i in iss:
    print(f"{i['level']:5} {i['scene']} {i['t']:6.1f}s {i['kind']:13} {i['msg']}")
print(f"\n{len(err)} errors, {len(iss) - len(err)} warnings" + ("  -> fix the errors in plan.json and run again" if err else "  -> layout OK"))
