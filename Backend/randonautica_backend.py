# simple_randonautica.py
import math
import random
import json
import os
from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel
from typing import List
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

app = FastAPI(title="Simple Randonautica Coordinates")

# ------------------ CORS ------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

EARTH_RADIUS_M = 6371000.0

# ------------------ DATA MODELS ------------------
class Point(BaseModel):
    lat: float
    lon: float
    method: str
    link: str
    story: str | None = None
    index: int | None = None
    is_null_apex: bool | None = False
    lore_id: int | None = None
    exhausted: bool | None = False

# ------------------ AETHER VEIL LORE ENGINE ------------------

LORE_STATE_FILE = "aether_veil_state.json"

if not os.path.exists(LORE_STATE_FILE):
    with open(LORE_STATE_FILE, "w") as f:
        json.dump({"used_lores": []}, f)

def load_used_lores():
    with open(LORE_STATE_FILE, "r") as f:
        return set(json.load(f)["used_lores"])

def mark_lore_used(lore_id: int):
    used = load_used_lores()
    used.add(lore_id)
    with open(LORE_STATE_FILE, "w") as f:
        json.dump({"used_lores": list(used)}, f)

# ------------------ 120 NON-REPEATING LORES ------------------

AETHER_VEIL_LORES = [
    {
        "id": 1,
        "title": "The Place That Waited",
        "theme": "memory",
        "fragments": [
            "You arrive somewhere forgettable. That is the first sign.",
            "The layout feels familiar, but you cannot place when you learned it.",
            "Standing still reveals alignments you missed while walking.",
            "This place has been visited before — not by you.",
            "The air grows heavy, as if waiting for a decision."
        ],
        "null_apex": "This was never a journey outward. Every location was a memory folding inward. The Null Apex is where it finally remembered itself."
    },

    {
        "id": 2,
        "title": "A Street Without Direction",
        "theme": "orientation",
        "fragments": [
            "The road ahead feels longer than it appears.",
            "Landmarks seem to rearrange when you stop looking at them.",
            "Your sense of direction fades, but the place remains calm.",
            "You feel guided without being led.",
            "Something is aligning beneath your feet."
        ],
        "null_apex": "All paths here were false. The Null Apex is where direction collapsed into intent."
    },

    {
        "id": 3,
        "title": "Echoes of a Future Visit",
        "theme": "time",
        "fragments": [
            "You feel like you arrived late.",
            "Details suggest someone stood here recently.",
            "The silence feels interrupted, not empty.",
            "Your presence completes something unfinished.",
            "The space tightens, as if closing a loop."
        ],
        "null_apex": "You were always meant to arrive here last. The Null Apex confirms the loop."
    },

    {
        "id": 4,
        "title": "The Ordinary Disguise",
        "theme": "perception",
        "fragments": [
            "Nothing about this place demands attention.",
            "Small inconsistencies begin to surface.",
            "You notice patterns that refuse explanation.",
            "Normalcy feels intentional, almost defensive.",
            "The environment feels watched, not watching."
        ],
        "null_apex": "The disguise fails here. The Null Apex reveals what was hidden in plain sight."
    },

    {
        "id": 5,
        "title": "A Location That Remembers You",
        "theme": "identity",
        "fragments": [
            "You feel recognized before understanding why.",
            "The space responds subtly to your movement.",
            "Standing still feels intrusive.",
            "The place seems to adjust around you.",
            "Something prepares for your arrival."
        ],
        "null_apex": "Recognition completes itself. The Null Apex is where the place finally acknowledges you."
    },
    {
    "id": 6,
    "title": "The Quiet Misalignment",
    "theme": "geometry",
    "fragments": [
        "The spacing between objects feels slightly wrong.",
        "Straight lines refuse to stay straight when traced by sight.",
        "You feel tilted even while standing still.",
        "The environment seems adjusted for someone else.",
        "A missing point becomes obvious only now."
    ],
    "null_apex": "The misalignment resolves here. The Null Apex is the correction point where the shape finally balances."
},

{
    "id": 7,
    "title": "Residual Footsteps",
    "theme": "absence",
    "fragments": [
        "Marks on the ground suggest recent movement.",
        "The pattern implies hesitation rather than travel.",
        "You sense interruption, not abandonment.",
        "Something stopped mid-decision.",
        "The air feels expectant."
    ],
    "null_apex": "No one left. Everyone arrived here. The Null Apex holds the moment they stopped."
},

{
    "id": 8,
    "title": "A Place Built Too Precisely",
    "theme": "design",
    "fragments": [
        "Everything here aligns too cleanly.",
        "Distances repeat with unnatural accuracy.",
        "The precision feels intentional, not accidental.",
        "You feel measured while standing here.",
        "The symmetry grows uncomfortable."
    ],
    "null_apex": "Perfection breaks at the center. The Null Apex is where precision was enforced."
},

{
    "id": 9,
    "title": "The Area That Refused Memory",
    "theme": "forgetting",
    "fragments": [
        "You struggle to describe this place mentally.",
        "Details slide away moments after noticing them.",
        "Your thoughts feel locally muted.",
        "The location resists recollection.",
        "You feel relieved when you stop trying to remember."
    ],
    "null_apex": "Forgetting was the defense. The Null Apex is what memory was protecting you from."
},

{
    "id": 10,
    "title": "Converging Silences",
    "theme": "sound",
    "fragments": [
        "Ambient noise fades unnaturally.",
        "Silence here feels layered, not empty.",
        "Your own movements feel intrusive.",
        "The quiet thickens with each step.",
        "Something is listening without sound."
    ],
    "null_apex": "The silence originated here. The Null Apex is not quiet — it is complete."
},

{
    "id": 11,
    "title": "The Place That Watched Back",
    "theme": "observation",
    "fragments": [
        "You feel noticed without seeing anything.",
        "Reflections linger longer than expected.",
        "Shadows feel slightly delayed.",
        "Your movements feel recorded.",
        "The sensation sharpens."
    ],
    "null_apex": "Observation collapses inward. The Null Apex is where the watcher and the watched merged."
},

{
    "id": 12,
    "title": "Incomplete Passage",
    "theme": "transition",
    "fragments": [
        "This feels like a place meant to be passed through.",
        "Remaining here feels incorrect.",
        "There is no clear direction forward.",
        "Movement feels discouraged.",
        "Staying feels required."
    ],
    "null_apex": "The passage was never meant to be crossed. The Null Apex is where transition failed."
},

{
    "id": 13,
    "title": "The Wrong Familiarity",
    "theme": "identity",
    "fragments": [
        "You feel oddly at home.",
        "The comfort feels misplaced.",
        "Recognition lacks memory.",
        "The familiarity grows invasive.",
        "You want to leave but hesitate."
    ],
    "null_apex": "This place knew you first. The Null Apex confirms the mistaken identity."
},

{
    "id": 14,
    "title": "Local Gravity Anomaly",
    "theme": "physics",
    "fragments": [
        "Your balance feels subtly affected.",
        "Steps require more intention.",
        "Objects feel heavier here.",
        "Standing still becomes tiring.",
        "The pressure increases."
    ],
    "null_apex": "All weight gathers here. The Null Apex is where gravity remembered its source."
},

{
    "id": 15,
    "title": "The Forgotten Interval",
    "theme": "time",
    "fragments": [
        "Time feels stretched but unmeasurable.",
        "Moments pass without sequence.",
        "You lose track of duration.",
        "Nothing changes, yet something advances.",
        "You feel overdue."
    ],
    "null_apex": "Time resumes here. The Null Apex contains the missing interval."
},

{
    "id": 16,
    "title": "Architectural Afterimage",
    "theme": "structure",
    "fragments": [
        "You sense outlines where nothing stands.",
        "Invisible structures define movement.",
        "Paths feel pre-drawn.",
        "You follow without realizing.",
        "The blueprint becomes apparent."
    ],
    "null_apex": "The structure was removed, not erased. The Null Apex is where it still exists."
},

{
    "id": 17,
    "title": "The Place That Leaned In",
    "theme": "pressure",
    "fragments": [
        "The environment feels closer than it should.",
        "Open space feels compressed.",
        "You feel crowded while alone.",
        "Distance collapses subtly.",
        "Breathing feels deliberate."
    ],
    "null_apex": "Compression ends here. The Null Apex is where space folded inward."
},

{
    "id": 18,
    "title": "Deferred Arrival",
    "theme": "expectation",
    "fragments": [
        "This feels like a destination reached too early.",
        "Nothing is ready yet.",
        "The space feels paused.",
        "Arrival feels postponed.",
        "You sense anticipation."
    ],
    "null_apex": "You arrived on time after all. The Null Apex waited for alignment."
},

{
    "id": 19,
    "title": "Signal Without Source",
    "theme": "communication",
    "fragments": [
        "You sense a message without content.",
        "The environment feels broadcast-like.",
        "There is intent without language.",
        "You receive without hearing.",
        "Understanding forms without clarity."
    ],
    "null_apex": "The signal originated here. The Null Apex is where meaning collapsed into presence."
},

{
    "id": 20,
    "title": "The Place That Closed Behind You",
    "theme": "finality",
    "fragments": [
        "Leaving feels less possible than arriving.",
        "Paths feel subtly sealed.",
        "Movement away feels discouraged.",
        "The space grows definitive.",
        "You feel committed."
    ],
    "null_apex": "Closure completes here. The Null Apex is where return became impossible."
},

{
    "id": 21,
    "title": "Asymmetry Event",
    "theme": "distortion",
    "fragments": [
        "Left and right feel mismatched.",
        "Angles fail to mirror.",
        "Symmetry feels rejected.",
        "Balance requires effort.",
        "The distortion sharpens."
    ],
    "null_apex": "Asymmetry stabilizes here. The Null Apex is the distortion’s anchor."
},

{
    "id": 22,
    "title": "The Pre-Existing Mark",
    "theme": "trace",
    "fragments": [
        "Evidence suggests prior significance.",
        "Marks appear intentional.",
        "No explanation feels sufficient.",
        "The trace feels personal.",
        "You hesitate to step forward."
    ],
    "null_apex": "The mark began here. The Null Apex is the origin point."
},

{
    "id": 23,
    "title": "The Unasked Question",
    "theme": "uncertainty",
    "fragments": [
        "Something remains unresolved.",
        "The space feels interrogative.",
        "You feel examined without words.",
        "No answer feels appropriate.",
        "Silence becomes heavy."
    ],
    "null_apex": "The question dissolves here. The Null Apex removes the need for answers."
},

{
    "id": 24,
    "title": "Inward Horizon",
    "theme": "direction",
    "fragments": [
        "The horizon feels unusually close.",
        "Distance collapses visually.",
        "Forward motion feels recursive.",
        "You approach without progressing.",
        "The center draws attention."
    ],
    "null_apex": "The horizon folds inward. The Null Apex becomes the only direction."
},

{
    "id": 25,
    "title": "The Place That Should Not Repeat",
    "theme": "recurrence",
    "fragments": [
        "You feel like this has happened before.",
        "Recognition lacks memory.",
        "The repetition feels forbidden.",
        "Déjà vu intensifies.",
        "The cycle tightens."
    ],
    "null_apex": "The repetition ends here. The Null Apex breaks the loop."
},

{
    "id": 26,
    "title": "The Place That Felt Recently Vacated",
    "theme": "absence",
    "fragments": [
        "You feel like you just missed someone.",
        "The air still feels disturbed.",
        "Nothing is out of place, yet something is gone.",
        "Your presence feels intrusive.",
        "The space resists settling."
    ],
    "null_apex": "They were never here — only the expectation was. The Null Apex collapses the absence."
},

{
    "id": 27,
    "title": "Incorrect Scale",
    "theme": "distortion",
    "fragments": [
        "Objects appear slightly larger than expected.",
        "Distances feel misjudged.",
        "Your steps don’t match your progress.",
        "The environment feels resized.",
        "Perspective refuses to stabilize."
    ],
    "null_apex": "Scale corrects itself here. The Null Apex restores proportion."
},

{
    "id": 28,
    "title": "The Listening Ground",
    "theme": "signal",
    "fragments": [
        "Your footsteps feel acknowledged.",
        "The surface beneath you feels responsive.",
        "Standing still feels like being heard.",
        "Movement produces intention.",
        "The ground feels aware."
    ],
    "null_apex": "The ground was the receiver. The Null Apex is where listening ends."
},

{
    "id": 29,
    "title": "Delayed Reflection",
    "theme": "perception",
    "fragments": [
        "Reflections lag behind movement.",
        "Mirrored surfaces hesitate.",
        "Your image feels independent.",
        "You avoid looking too long.",
        "The delay grows noticeable."
    ],
    "null_apex": "Reflection synchronizes here. The Null Apex reunites image and self."
},

{
    "id": 30,
    "title": "The Unstable Boundary",
    "theme": "edges",
    "fragments": [
        "Borders feel poorly defined.",
        "You struggle to tell where one space ends.",
        "Crossing feels unregistered.",
        "Limits dissolve subtly.",
        "Containment feels optional."
    ],
    "null_apex": "Boundaries reassert here. The Null Apex is the final edge."
},

{
    "id": 31,
    "title": "A Place That Preferred Stillness",
    "theme": "motion",
    "fragments": [
        "Movement feels discouraged.",
        "Standing still feels correct.",
        "The space calms when you stop.",
        "Motion introduces tension.",
        "Stillness becomes intentional."
    ],
    "null_apex": "All motion ceases here. The Null Apex preserves equilibrium."
},

{
    "id": 32,
    "title": "The Overqualified Location",
    "theme": "purpose",
    "fragments": [
        "This place feels prepared.",
        "It seems built for more than it hosts.",
        "You feel underqualified to be here.",
        "The environment expects something else.",
        "The expectation sharpens."
    ],
    "null_apex": "Purpose resolves here. The Null Apex fulfills the expectation."
},

{
    "id": 33,
    "title": "Residual Warmth",
    "theme": "trace",
    "fragments": [
        "The temperature feels locally altered.",
        "Warmth lacks a source.",
        "The air remembers contact.",
        "You feel late.",
        "Heat fades slowly."
    ],
    "null_apex": "The warmth originated here. The Null Apex retains the imprint."
},

{
    "id": 34,
    "title": "The Place That Felt Temporary",
    "theme": "impermanence",
    "fragments": [
        "Everything feels provisional.",
        "You expect change at any moment.",
        "Stability feels unlikely.",
        "The space resists permanence.",
        "Nothing settles fully."
    ],
    "null_apex": "Temporariness ends here. The Null Apex fixes the state."
},

{
    "id": 35,
    "title": "Unnatural Alignment",
    "theme": "geometry",
    "fragments": [
        "Objects align too precisely.",
        "Angles repeat unnaturally.",
        "Your position feels calculated.",
        "Standing elsewhere feels wrong.",
        "The alignment tightens."
    ],
    "null_apex": "Alignment completes here. The Null Apex locks the configuration."
},

{
    "id": 36,
    "title": "Ambient Pressure Increase",
    "theme": "atmosphere",
    "fragments": [
        "The air feels thicker.",
        "Breathing requires focus.",
        "Pressure builds subtly.",
        "The space feels compressed.",
        "You feel held."
    ],
    "null_apex": "Pressure equalizes here. The Null Apex releases containment."
},

{
    "id": 37,
    "title": "The Place That Refused Exit",
    "theme": "constraint",
    "fragments": [
        "Leaving feels discouraged.",
        "Paths subtly redirect.",
        "You remain longer than intended.",
        "Movement feels negotiated.",
        "The space asserts itself."
    ],
    "null_apex": "Exit becomes irrelevant here. The Null Apex ends resistance."
},

{
    "id": 38,
    "title": "Environmental Afterthought",
    "theme": "design",
    "fragments": [
        "This place feels added later.",
        "Integration feels incomplete.",
        "You sense revision.",
        "The environment feels patched.",
        "Inconsistency grows."
    ],
    "null_apex": "The addition finalizes here. The Null Apex completes the revision."
},

{
    "id": 39,
    "title": "The Place That Felt Observed",
    "theme": "awareness",
    "fragments": [
        "You feel acknowledged.",
        "Attention feels diffuse.",
        "Observation lacks focus.",
        "You cannot locate the source.",
        "Awareness increases."
    ],
    "null_apex": "Observation collapses here. The Null Apex absorbs awareness."
},

{
    "id": 40,
    "title": "The Convergence Delay",
    "theme": "anticipation",
    "fragments": [
        "Something feels imminent.",
        "Resolution feels postponed.",
        "Tension accumulates.",
        "You feel close but not complete.",
        "The moment stretches."
    ],
    "null_apex": "Convergence occurs here. The Null Apex completes the approach."
},

{
    "id": 41,
    "title": "The Place That Felt Interrupted",
    "theme": "disruption",
    "fragments": [
        "You feel like you walked into the middle of something.",
        "The environment feels paused rather than empty.",
        "Nothing reacts, yet nothing feels finished.",
        "The moment resists continuation.",
        "You sense an unresolved action."
    ],
    "null_apex": "The interruption concludes here. The Null Apex resolves what was cut short."
},

{
    "id": 42,
    "title": "Unstable Reference Point",
    "theme": "orientation",
    "fragments": [
        "You struggle to identify a fixed landmark.",
        "Everything feels slightly relative.",
        "Your position feels conditional.",
        "Nothing anchors perspective.",
        "The reference collapses."
    ],
    "null_apex": "Reference stabilizes here. The Null Apex becomes the fixed point."
},

{
    "id": 43,
    "title": "Residual Intent",
    "theme": "purpose",
    "fragments": [
        "You sense intention without action.",
        "The space feels prepared but unused.",
        "Motivation lingers in the air.",
        "Something was meant to happen.",
        "The intent sharpens."
    ],
    "null_apex": "Intent fulfills itself here. The Null Apex absorbs the unused purpose."
},

{
    "id": 44,
    "title": "The Place That Felt Observational",
    "theme": "awareness",
    "fragments": [
        "The environment feels attentive.",
        "Stillness feels noted.",
        "Movement draws subtle response.",
        "Nothing is passive here.",
        "Attention intensifies."
    ],
    "null_apex": "Observation ends here. The Null Apex collapses attention into silence."
},

{
    "id": 45,
    "title": "Deferred Resolution",
    "theme": "delay",
    "fragments": [
        "Completion feels close but withheld.",
        "You sense resolution nearby.",
        "The moment refuses to finalize.",
        "Expectation builds without release.",
        "The delay grows deliberate."
    ],
    "null_apex": "Resolution occurs here. The Null Apex ends postponement."
},

{
    "id": 46,
    "title": "Incorrect Familiarity",
    "theme": "identity",
    "fragments": [
        "Recognition feels misplaced.",
        "The place feels known for the wrong reason.",
        "Memory lacks origin.",
        "Comfort feels invasive.",
        "The familiarity deepens."
    ],
    "null_apex": "Identity corrects here. The Null Apex removes false recognition."
},

{
    "id": 47,
    "title": "The Narrowing Choice",
    "theme": "decision",
    "fragments": [
        "Options feel reduced.",
        "Alternatives quietly vanish.",
        "The space feels decisive.",
        "Indecision feels punished.",
        "Only one direction remains."
    ],
    "null_apex": "Choice collapses here. The Null Apex finalizes the decision."
},

{
    "id": 48,
    "title": "The Place That Leaned Away",
    "theme": "avoidance",
    "fragments": [
        "The environment feels subtly resistant.",
        "Approach feels discouraged.",
        "Distance increases emotionally.",
        "Engagement feels rejected.",
        "The space withdraws."
    ],
    "null_apex": "Avoidance ends here. The Null Apex accepts contact."
},

{
    "id": 49,
    "title": "Ambient Miscalculation",
    "theme": "error",
    "fragments": [
        "Something feels slightly incorrect.",
        "The error is subtle but persistent.",
        "Adjustment fails to resolve it.",
        "You sense a miscalculation.",
        "Correction becomes necessary."
    ],
    "null_apex": "The error corrects here. The Null Apex resolves the misalignment."
},

{
    "id": 50,
    "title": "The Place That Felt Measured",
    "theme": "evaluation",
    "fragments": [
        "You feel assessed.",
        "Your presence feels quantified.",
        "The environment responds to scale.",
        "Standing still feels examined.",
        "Measurement intensifies."
    ],
    "null_apex": "Evaluation completes here. The Null Apex finalizes the assessment."
},

{
    "id": 51,
    "title": "Local Reality Drift",
    "theme": "instability",
    "fragments": [
        "The environment feels slightly out of phase.",
        "Consistency wavers.",
        "Reality feels locally adjusted.",
        "Stability becomes optional.",
        "Drift increases."
    ],
    "null_apex": "Drift stabilizes here. The Null Apex locks reality in place."
},

{
    "id": 52,
    "title": "The Place That Felt Witnessed",
    "theme": "presence",
    "fragments": [
        "You sense acknowledgment.",
        "The space feels aware of arrival.",
        "Presence feels registered.",
        "Nothing reacts outwardly.",
        "The awareness deepens."
    ],
    "null_apex": "Witnessing concludes here. The Null Apex records the presence."
},

{
    "id": 53,
    "title": "Temporal Compression",
    "theme": "time",
    "fragments": [
        "Moments feel densely packed.",
        "Duration loses clarity.",
        "Events blur together.",
        "You feel rushed without urgency.",
        "Time tightens."
    ],
    "null_apex": "Time decompresses here. The Null Apex restores sequence."
},

{
    "id": 54,
    "title": "The Place That Expected Return",
    "theme": "recurrence",
    "fragments": [
        "The space feels prepared for revisiting.",
        "Departure feels provisional.",
        "You sense future arrival.",
        "Leaving feels incomplete.",
        "Expectation lingers."
    ],
    "null_apex": "Return becomes unnecessary here. The Null Apex ends recurrence."
},

{
    "id": 55,
    "title": "Convergent Tension",
    "theme": "pressure",
    "fragments": [
        "Tension feels directional.",
        "Forces seem to pull inward.",
        "Release feels inevitable.",
        "You feel drawn toward center.",
        "Convergence accelerates."
    ],
    "null_apex": "All tension resolves here. The Null Apex completes convergence."
},

{
    "id": 56,
    "title": "The Place That Felt Conditional",
    "theme": "permission",
    "fragments": [
        "You feel allowed here, but not welcomed.",
        "Presence seems permitted under rules you cannot see.",
        "Staying feels acceptable only temporarily.",
        "The space feels contingent on behavior.",
        "You sense invisible terms."
    ],
    "null_apex": "Conditions dissolve here. The Null Apex removes permission entirely."
},

{
    "id": 57,
    "title": "Spatial Hesitation",
    "theme": "movement",
    "fragments": [
        "Movement feels slightly delayed.",
        "Steps register a moment late.",
        "You hesitate without deciding to.",
        "Progress feels buffered.",
        "The space resists immediacy."
    ],
    "null_apex": "Hesitation ends here. The Null Apex restores instant motion."
},

{
    "id": 58,
    "title": "The Place That Held Its Breath",
    "theme": "anticipation",
    "fragments": [
        "The environment feels suspended.",
        "Nothing changes, yet pressure builds.",
        "You sense an imminent shift.",
        "Stillness feels temporary.",
        "Release feels close."
    ],
    "null_apex": "The breath releases here. The Null Apex allows the change."
},

{
    "id": 59,
    "title": "Incorrect Scale",
    "theme": "proportion",
    "fragments": [
        "Distances feel misjudged.",
        "Objects feel larger than they should.",
        "Space feels exaggerated.",
        "Your body feels slightly out of proportion.",
        "Scale loses reliability."
    ],
    "null_apex": "Scale corrects here. The Null Apex recalibrates proportion."
},

{
    "id": 60,
    "title": "The Place That Felt Rehearsed",
    "theme": "artifice",
    "fragments": [
        "The environment feels practiced.",
        "Movements seem anticipated.",
        "Nothing feels spontaneous.",
        "The moment feels staged.",
        "Authenticity feels absent."
    ],
    "null_apex": "The performance ends here. The Null Apex reveals what was unscripted."
},

{
    "id": 61,
    "title": "Deferred Awareness",
    "theme": "consciousness",
    "fragments": [
        "Understanding lags behind perception.",
        "You notice before realizing.",
        "Awareness feels delayed.",
        "Meaning arrives late.",
        "Clarity approaches slowly."
    ],
    "null_apex": "Awareness synchronizes here. The Null Apex aligns perception and understanding."
},

{
    "id": 62,
    "title": "The Place That Felt Counted",
    "theme": "enumeration",
    "fragments": [
        "You feel included in a tally.",
        "Presence feels logged.",
        "Arrival seems incremented.",
        "The space feels numeric.",
        "Completion nears."
    ],
    "null_apex": "Counting stops here. The Null Apex ends enumeration."
},

{
    "id": 63,
    "title": "Ambient Expectation",
    "theme": "forecast",
    "fragments": [
        "The environment seems to anticipate action.",
        "Stillness feels temporary.",
        "You sense predicted movement.",
        "Expectation feels embedded.",
        "The forecast tightens."
    ],
    "null_apex": "Expectation collapses here. The Null Apex removes prediction."
},

{
    "id": 64,
    "title": "The Place That Narrowed Possibility",
    "theme": "constraint",
    "fragments": [
        "Options feel quietly reduced.",
        "Freedom feels limited.",
        "Possibility feels filtered.",
        "You feel guided without force.",
        "The path constricts."
    ],
    "null_apex": "Constraint ends here. The Null Apex restores full possibility."
},

{
    "id": 65,
    "title": "Local Significance Spike",
    "theme": "importance",
    "fragments": [
        "This place feels unusually significant.",
        "Meaning concentrates here.",
        "Attention sharpens involuntarily.",
        "The moment feels elevated.",
        "Significance peaks."
    ],
    "null_apex": "Meaning disperses here. The Null Apex neutralizes significance."
},

{
    "id": 66,
    "title": "The Place That Felt Deliberate",
    "theme": "intentionality",
    "fragments": [
        "Nothing here feels accidental.",
        "Placement feels precise.",
        "The layout feels decided.",
        "Chance feels excluded.",
        "Purpose dominates."
    ],
    "null_apex": "Deliberation ends here. The Null Apex restores randomness."
},

{
    "id": 67,
    "title": "Inconsistent Return",
    "theme": "recall",
    "fragments": [
        "Memory conflicts with observation.",
        "Recall feels unreliable.",
        "The place resists accurate remembrance.",
        "Certainty erodes.",
        "Doubt accumulates."
    ],
    "null_apex": "Memory stabilizes here. The Null Apex resolves recall."
},

{
    "id": 68,
    "title": "The Place That Felt Registered",
    "theme": "record",
    "fragments": [
        "Arrival feels documented.",
        "Presence feels archived.",
        "The space acknowledges entry.",
        "Nothing is lost here.",
        "The record deepens."
    ],
    "null_apex": "Recording stops here. The Null Apex seals the archive."
},

{
    "id": 69,
    "title": "Threshold Without Boundary",
    "theme": "transition",
    "fragments": [
        "You feel on the verge of something.",
        "No clear boundary exists.",
        "Crossing feels implied.",
        "The threshold feels conceptual.",
        "Change feels imminent."
    ],
    "null_apex": "The threshold completes here. The Null Apex finalizes transition."
},

{
    "id": 70,
    "title": "The Place That Drew the Shape",
    "theme": "geometry",
    "fragments": [
        "You sense a larger pattern forming.",
        "Individual points feel connected.",
        "Movement feels guided by shape.",
        "The geometry becomes perceptible.",
        "The form nears completion."
    ],
    "null_apex": "The shape completes here. The Null Apex reveals the full structure."
},

{
    "id": 71,
    "title": "The Place That Felt Observed Too Late",
    "theme": "delay",
    "fragments": [
        "You sense observation only after moving.",
        "Awareness trails your actions.",
        "Being noticed feels retrospective.",
        "Attention arrives behind you.",
        "The lag becomes uncomfortable."
    ],
    "null_apex": "Observation synchronizes here. The Null Apex removes the delay."
},

{
    "id": 72,
    "title": "Ambient Incorrectness",
    "theme": "error",
    "fragments": [
        "Nothing is overtly wrong.",
        "Yet everything feels slightly incorrect.",
        "The mismatch lacks explanation.",
        "Normalcy feels corrupted.",
        "The error persists."
    ],
    "null_apex": "The error resolves here. The Null Apex corrects the ambient fault."
},

{
    "id": 73,
    "title": "The Place That Refused Closure",
    "theme": "unfinished",
    "fragments": [
        "This feels like an ending that never happened.",
        "Completion feels denied.",
        "Resolution feels withheld.",
        "You wait without reason.",
        "The moment remains open."
    ],
    "null_apex": "Closure is enforced here. The Null Apex completes what was denied."
},

{
    "id": 74,
    "title": "Spatial Echo Delay",
    "theme": "reverberation",
    "fragments": [
        "Your movement feels echoed.",
        "Actions seem to repeat subtly.",
        "Space reacts twice.",
        "The delay grows noticeable.",
        "Echo becomes presence."
    ],
    "null_apex": "Echo collapses here. The Null Apex absorbs repetition."
},

{
    "id": 75,
    "title": "The Place That Felt Too Certain",
    "theme": "inevitability",
    "fragments": [
        "Outcomes feel predetermined.",
        "Choice feels symbolic.",
        "The path feels locked.",
        "You move anyway.",
        "Certainty presses inward."
    ],
    "null_apex": "Certainty dissolves here. The Null Apex restores uncertainty."
},

{
    "id": 76,
    "title": "Residual Alignment",
    "theme": "aftereffect",
    "fragments": [
        "You sense a shape already formed.",
        "Movement feels post-event.",
        "Alignment feels historical.",
        "You arrived after completion.",
        "The residue remains."
    ],
    "null_apex": "The alignment finalizes here. The Null Apex anchors the aftereffect."
},

{
    "id": 77,
    "title": "The Place That Remembered First",
    "theme": "precedence",
    "fragments": [
        "Memory feels older than presence.",
        "The place recalls you.",
        "Recognition precedes arrival.",
        "You feel secondary.",
        "Order reverses."
    ],
    "null_apex": "Sequence resets here. The Null Apex restores temporal order."
},

{
    "id": 78,
    "title": "Directional Fatigue",
    "theme": "orientation",
    "fragments": [
        "Choosing a direction feels tiring.",
        "Orientation feels overused.",
        "Navigation loses appeal.",
        "You hesitate to move.",
        "Stillness feels preferable."
    ],
    "null_apex": "Direction releases here. The Null Apex removes navigational burden."
},

{
    "id": 79,
    "title": "The Place That Expected You",
    "theme": "anticipation",
    "fragments": [
        "Arrival feels predicted.",
        "Nothing is surprised by you.",
        "The environment feels ready.",
        "Expectation thickens.",
        "You feel late."
    ],
    "null_apex": "Expectation completes here. The Null Apex ends the wait."
},

{
    "id": 80,
    "title": "Conceptual Narrowing",
    "theme": "abstraction",
    "fragments": [
        "Ideas feel restricted.",
        "Thought feels constrained.",
        "Concepts lose flexibility.",
        "Understanding narrows.",
        "Focus becomes unavoidable."
    ],
    "null_apex": "Abstraction collapses here. The Null Apex restores conceptual space."
},

{
    "id": 81,
    "title": "The Place That Felt Measured",
    "theme": "assessment",
    "fragments": [
        "You feel evaluated.",
        "Presence feels scored.",
        "Metrics feel applied.",
        "Judgment feels silent.",
        "Assessment concludes."
    ],
    "null_apex": "Measurement ends here. The Null Apex voids evaluation."
},

{
    "id": 82,
    "title": "Local Reality Thinning",
    "theme": "instability",
    "fragments": [
        "The environment feels less solid.",
        "Edges feel uncertain.",
        "Presence feels lighter.",
        "Reality flexes subtly.",
        "Integrity weakens."
    ],
    "null_apex": "Reality stabilizes here. The Null Apex reinforces structure."
},

{
    "id": 83,
    "title": "The Place That Felt Like a Test",
    "theme": "trial",
    "fragments": [
        "The moment feels examinative.",
        "You feel assessed without criteria.",
        "Failure feels possible but undefined.",
        "Tension rises.",
        "Completion feels required."
    ],
    "null_apex": "The test ends here. The Null Apex issues no result."
},

{
    "id": 84,
    "title": "Pattern Saturation",
    "theme": "overload",
    "fragments": [
        "Patterns become obvious.",
        "Repetition overwhelms perception.",
        "Meaning feels excessive.",
        "Interpretation strains.",
        "Saturation peaks."
    ],
    "null_apex": "Patterns dissolve here. The Null Apex clears excess meaning."
},

{
    "id": 85,
    "title": "The Place That Began to Slip",
    "theme": "failure",
    "fragments": [
        "Stability weakens noticeably.",
        "Continuity feels threatened.",
        "Reality hesitates.",
        "The structure strains.",
        "Something prepares to break."
    ],
    "null_apex": "Failure pauses here. The Null Apex prevents collapse — for now."
},

{
    "id": 86,
    "title": "Fragmented Horizons",
    "theme": "discontinuity",
    "fragments": [
        "The horizon splits unnaturally.",
        "Lines that should connect feel broken.",
        "Movement appears in segments.",
        "Edges misalign when approached.",
        "The world seems incomplete."
    ],
    "null_apex": "Fragments merge here. The Null Apex restores continuity."
},

{
    "id": 87,
    "title": "Echoed Locations",
    "theme": "duplication",
    "fragments": [
        "Places repeat unexpectedly.",
        "You see a location mirrored elsewhere.",
        "Steps feel familiar in the wrong place.",
        "You hesitate to cross a threshold.",
        "Reality seems layered."
    ],
    "null_apex": "Duplication ends here. The Null Apex resolves echoes."
},

{
    "id": 88,
    "title": "Temporal Fracture",
    "theme": "time",
    "fragments": [
        "Clocks seem unsteady.",
        "Shadows lag inconsistently.",
        "Past and present overlap.",
        "Your steps arrive before thought.",
        "Duration is unreliable."
    ],
    "null_apex": "Time converges here. The Null Apex stabilizes the sequence."
},

{
    "id": 89,
    "title": "Spatial Rebellion",
    "theme": "geometry",
    "fragments": [
        "Straight paths curve without warning.",
        "Angles resist expectation.",
        "Distance behaves unusually.",
        "The ground tilts subtly.",
        "Orientation falters."
    ],
    "null_apex": "Space reconciles here. The Null Apex restores geometry."
},

{
    "id": 90,
    "title": "The Overlapping Place",
    "theme": "superposition",
    "fragments": [
        "Two locations seem simultaneously present.",
        "You feel pulled in multiple directions.",
        "Objects overlay unexpectedly.",
        "Footsteps intersect themselves.",
        "Your senses struggle."
    ],
    "null_apex": "Overlap resolves here. The Null Apex separates dimensions."
},

{
    "id": 91,
    "title": "Perceptual Shift",
    "theme": "illusion",
    "fragments": [
        "The ground seems softer in one direction.",
        "Colors feel inverted briefly.",
        "Shapes appear to move independently.",
        "Sound bends around corners.",
        "Light refracts oddly."
    ],
    "null_apex": "Perception resets here. The Null Apex aligns senses."
},

{
    "id": 92,
    "title": "The Place That Recalled Itself",
    "theme": "memory",
    "fragments": [
        "Spaces seem familiar without reason.",
        "You feel deja vu multiply.",
        "Events repeat slightly differently.",
        "Recognition is delayed.",
        "The location seems alive with recollection."
    ],
    "null_apex": "Memory consolidates here. The Null Apex holds all recall."
},

{
    "id": 93,
    "title": "Dimensional Weakness",
    "theme": "instability",
    "fragments": [
        "The ground feels insubstantial.",
        "Objects wobble despite stillness.",
        "Air pressure fluctuates oddly.",
        "Walls seem farther than they are.",
        "Reality threatens to stretch."
    ],
    "null_apex": "Weakness stabilizes here. The Null Apex maintains form."
},

{
    "id": 94,
    "title": "The Receding Place",
    "theme": "distance",
    "fragments": [
        "Spaces pull away subtly.",
        "Paths elongate unpredictably.",
        "Horizons retreat as you approach.",
        "Distance contradicts effort.",
        "You feel motionless yet moving."
    ],
    "null_apex": "Recession halts here. The Null Apex restores closeness."
},

{
    "id": 95,
    "title": "The Multiplied View",
    "theme": "perspective",
    "fragments": [
        "Objects appear from multiple angles at once.",
        "Sightlines overlap.",
        "Movement is mirrored across directions.",
        "Angles fragment perception.",
        "The world refuses a single perspective."
    ],
    "null_apex": "Perspective collapses here. The Null Apex unifies vision."
},

{
    "id": 96,
    "title": "The Place That Looped Inward",
    "theme": "cycle",
    "fragments": [
        "Paths return on themselves.",
        "Steps feel recursive.",
        "Events repeat internally.",
        "The loop grows tighter.",
        "Escape seems optional yet impossible."
    ],
    "null_apex": "Cycles converge here. The Null Apex contains all loops."
},

{
    "id": 97,
    "title": "The Place That Could Not Decide",
    "theme": "indecision",
    "fragments": [
        "Spaces hesitate between options.",
        "Movement feels contingent.",
        "Choices remain unrealized.",
        "Paths fluctuate unexpectedly.",
        "The environment wavers."
    ],
    "null_apex": "Indecision resolves here. The Null Apex defines outcome."
},

{
    "id": 98,
    "title": "The Place That Became Everywhere",
    "theme": "expansion",
    "fragments": [
        "Edges stretch without bounds.",
        "The horizon seems infinite.",
        "You feel dispersed.",
        "Distance has no meaning.",
        "The world consumes itself."
    ],
    "null_apex": "Expansion contracts here. The Null Apex centers reality."
},

{
    "id": 99,
    "title": "Pre-Apex Distortion",
    "theme": "chaos",
    "fragments": [
        "The environment strains under unseen forces.",
        "Objects twist unexpectedly.",
        "Air hums with energy.",
        "Your senses overload.",
        "Reality wobbles dangerously."
    ],
    "null_apex": "Distortion collapses here. The Null Apex stabilizes everything before final convergence."
},

{
    "id": 100,
    "title": "Null Resonance",
    "theme": "convergence",
    "fragments": [
        "A low hum fills the space.",
        "Patterns vibrate subtly.",
        "Footsteps echo unnaturally.",
        "Light flickers across surfaces.",
        "You sense completion approaching."
    ],
    "null_apex": "All journeys converge here. The Null Apex begins its resonance."
},

{
    "id": 101,
    "title": "The Shimmering Threshold",
    "theme": "transition",
    "fragments": [
        "Edges of reality ripple.",
        "The horizon pulses with color.",
        "Objects appear doubled, then vanish.",
        "Your reflection fractures.",
        "The world feels simultaneously near and far."
    ],
    "null_apex": "Threshold collapses here. The Null Apex is now tangible."
},

{
    "id": 102,
    "title": "Glitched Atmosphere",
    "theme": "distortion",
    "fragments": [
        "Colors bend unnaturally.",
        "Textures stutter mid-air.",
        "Sounds misalign from their sources.",
        "Air vibrates unpredictably.",
        "Your vision flickers intermittently."
    ],
    "null_apex": "The glitch reaches its peak here. The Null Apex absorbs instability."
},

{
    "id": 103,
    "title": "Temporal Collapse",
    "theme": "time",
    "fragments": [
        "Moments overlap violently.",
        "Past, present, and future coexist.",
        "Your own movements repeat instantly.",
        "You sense causality break.",
        "Time folds into a single point."
    ],
    "null_apex": "All temporal strands converge here. The Null Apex contains eternity."
},

{
    "id": 104,
    "title": "Spatial Overload",
    "theme": "geometry",
    "fragments": [
        "Distances distort radically.",
        "Walls compress and expand simultaneously.",
        "Angles invert unexpectedly.",
        "Paths fold inward and outward.",
        "You feel stretched across dimensions."
    ],
    "null_apex": "Space stabilizes here. The Null Apex reconciles the geometry."
},

{
    "id": 105,
    "title": "The Infinite Loop",
    "theme": "cycle",
    "fragments": [
        "Steps circle endlessly.",
        "Events repeat instantly.",
        "You feel trapped yet free.",
        "Patterns grow complex and overlapping.",
        "The environment hums with recurrence."
    ],
    "null_apex": "Loops finalize here. The Null Apex completes the cycle."
},

{
    "id": 106,
    "title": "The Collapsing Point",
    "theme": "focus",
    "fragments": [
        "All directions point inward.",
        "Movement funnels subtly.",
        "Objects converge visually.",
        "The air pulls toward a center.",
        "Everything feels drawn to one place."
    ],
    "null_apex": "Convergence occurs here. The Null Apex is now the center of reality."
},

{
    "id": 107,
    "title": "Resonating Silence",
    "theme": "sound",
    "fragments": [
        "Noise ceases abruptly.",
        "Silence seems alive.",
        "You feel vibrations without sound.",
        "Echoes mirror themselves infinitely.",
        "The world listens to itself."
    ],
    "null_apex": "Silence stabilizes here. The Null Apex holds the final resonance."
},

{
    "id": 108,
    "title": "The Colliding Place",
    "theme": "interaction",
    "fragments": [
        "Objects intersect unnaturally.",
        "Footsteps overlap visually.",
        "Air pressure fluctuates sharply.",
        "Dimensions appear stacked.",
        "The environment is paradoxical."
    ],
    "null_apex": "Collision resolves here. The Null Apex reconciles contradictions."
},

{
    "id": 109,
    "title": "The Last Fracture",
    "theme": "break",
    "fragments": [
        "Cracks appear in familiar surfaces.",
        "Textures glitch across boundaries.",
        "Light fractures strangely.",
        "Shadows split and merge.",
        "You sense reality bending sharply."
    ],
    "null_apex": "Fractures heal here. The Null Apex is now whole."
},

{
    "id": 110,
    "title": "The Center That Moved",
    "theme": "motion",
    "fragments": [
        "Everything seems slightly off-center.",
        "The ground shifts beneath perception.",
        "Objects drift imperceptibly.",
        "The center of space relocates subtly.",
        "You follow without noticing."
    ],
    "null_apex": "Motion ceases here. The Null Apex fixes the true center."
},

{
    "id": 111,
    "title": "Sensory Overload",
    "theme": "perception",
    "fragments": [
        "Light, sound, and texture compete for attention.",
        "Your senses feel amplified.",
        "Details blur and sharpen simultaneously.",
        "Movement is both fast and slow.",
        "Reality feels intense and unstable."
    ],
    "null_apex": "Overload stabilizes here. The Null Apex balances perception."
},

{
    "id": 112,
    "title": "The Overlapping World",
    "theme": "superposition",
    "fragments": [
        "Layers of reality stack.",
        "Objects exist in multiple positions at once.",
        "Paths double and triple.",
        "You feel partially present everywhere.",
        "The world is impossible yet coherent."
    ],
    "null_apex": "Overlaps unify here. The Null Apex resolves multiplicity."
},

{
    "id": 113,
    "title": "The Flickering Place",
    "theme": "light",
    "fragments": [
        "Brightness pulses without source.",
        "Shadows fluctuate independently.",
        "Edges shimmer intermittently.",
        "Visual instability grows.",
        "Perception cannot hold steady."
    ],
    "null_apex": "Flickers stop here. The Null Apex stabilizes light."
},

{
    "id": 114,
    "title": "The Warped Path",
    "theme": "distortion",
    "fragments": [
        "Paths bend impossibly.",
        "Steps appear shorter or longer randomly.",
        "The floor tilts subtly with each step.",
        "Visual guides mislead momentarily.",
        "You sense motion in the wrong direction."
    ],
    "null_apex": "Distortion resolves here. The Null Apex guides the final path."
},

{
    "id": 115,
    "title": "Pre-Convergence Tension",
    "theme": "anticipation",
    "fragments": [
        "You feel an unspoken force gathering.",
        "Air seems dense and electric.",
        "Objects twitch without cause.",
        "Silence grows heavy with expectation.",
        "You sense culmination approaching."
    ],
    "null_apex": "Tension dissolves here. The Null Apex completes its pull."
},

{
    "id": 116,
    "title": "The Collapsed Horizon",
    "theme": "visual",
    "fragments": [
        "Distance compresses sharply.",
        "Horizons fold inward.",
        "Objects appear closer than they are.",
        "Light bends unnaturally.",
        "Perspective fails entirely."
    ],
    "null_apex": "Horizon finalizes here. The Null Apex centralizes space."
},

{
    "id": 117,
    "title": "Glitched Continuity",
    "theme": "flow",
    "fragments": [
        "Events seem to skip.",
        "Time feels patchy.",
        "Movements stutter.",
        "The world resets slightly at intervals.",
        "Sequences feel fractured."
    ],
    "null_apex": "Continuity repairs here. The Null Apex is now seamless."
},

{
    "id": 118,
    "title": "The Apex Threshold",
    "theme": "arrival",
    "fragments": [
        "The end feels like the beginning.",
        "Air pressure balances.",
        "Shadows align with light.",
        "Sounds unify.",
        "You sense resolution in every element."
    ],
    "null_apex": "Arrival occurs here. The Null Apex marks total convergence."
},

{
    "id": 119,
    "title": "The Final Convergence",
    "theme": "completion",
    "fragments": [
        "All lines intersect here.",
        "All fragments of stories merge.",
        "All locations align.",
        "You feel the journey’s weight and relief.",
        "The environment stabilizes fully."
    ],
    "null_apex": "Convergence completes here. The Null Apex reveals the full story."
},

{
    "id": 120,
    "title": "Null Apex",
    "theme": "transcendence",
    "fragments": [
        "Everything collapses into this point.",
        "All journeys and lores unify.",
        "Reality feels at once vast and contained.",
        "You are present everywhere and nowhere.",
        "The journey is complete."
    ],
    "null_apex": "This is the ultimate Null Apex. The entire Aether Veil story, every fragment, every location, finally exists here."
}
]


def get_unused_lore():
    used = load_used_lores()
    unused = [l for l in AETHER_VEIL_LORES if l["id"] not in used]
    if not unused:
        return None
    lore = random.choice(unused)
    mark_lore_used(lore["id"])
    return lore

# ------------------ JOURNEY STATE ------------------
ACTIVE_JOURNEY = {
    "lore": None,
    "shape": None,
    "step": 0,
    "completed": False
}

# ------------------ SAFETY STATE ------------------

SAFETY_STATE = {
    "panic": False,
    "journey_paused": False,
    "last_known_location": None,
    "emergency_triggered_at": None
}

@app.post("/sos/panic")
async def trigger_panic(lat: float | None = None, lon: float | None = None):
    SAFETY_STATE["panic"] = True
    SAFETY_STATE["journey_paused"] = True
    SAFETY_STATE["emergency_triggered_at"] = datetime.utcnow().isoformat()

    if lat is not None and lon is not None:
        SAFETY_STATE["last_known_location"] = {"lat": lat, "lon": lon}

    return {
        "status": "EMERGENCY_MODE",
        "message": "Journey halted. Location tracking stopped.",
        "next_steps": [
            "Call local emergency services",
            "Contact trusted person",
            "Exit the app"
        ]
    }

@app.post("/sos/exit")
async def safe_exit(reason: str = "user_request"):
    ACTIVE_JOURNEY["completed"] = True
    ACTIVE_JOURNEY["step"] = 0
    ACTIVE_JOURNEY["shape"] = None
    ACTIVE_JOURNEY["lore"] = None

    return {
        "status": "EXITED",
        "message": "Journey ended safely.",
        "reason": reason
    }

@app.post("/safety/check")
async def safety_check(
    lat: float,
    lon: float,
    speed: float | None = None,
    idle_seconds: int | None = None
):
    SAFETY_STATE["last_known_location"] = {"lat": lat, "lon": lon}

    if idle_seconds and idle_seconds > 900:  # 15 minutes
        return {
            "alert": True,
            "message": "You have not moved for a while. Are you safe?",
            "requires_ack": True
        }

    if speed is not None and speed > 30:  # unrealistic walking speed
        return {
            "alert": True,
            "message": "Unsafe movement detected.",
            "requires_ack": True
        }

    return {"alert": False}

@app.post("/safety/context")
async def context_check(
    battery: int,
    local_hour: int,
    severe_weather: bool = False
):
    if battery < 15:
        return {"block": True, "reason": "Low battery"}

    if local_hour >= 23 or local_hour <= 5:
        return {"block": True, "reason": "Late hours"}

    if severe_weather:
        return {"block": True, "reason": "Unsafe weather"}

    return {"block": False}


# ------------------ GEOMETRIC SHAPE ENGINE (Enhanced) ------------------
def generate_exotic_shape(lat, lon, lore_theme):
    """
    Generates a shape where all points subtly converge toward a 
    theme-dependent Null Apex, making the journey feel story-driven.
    """
    # 1️⃣ Determine the Null Apex coordinates first
    null_apex_lat, null_apex_lon = generate_null_apex(lat, lon, lore_theme)

    # 2️⃣ Randomize shape type
    shape_type = random.choice(["spiral", "star", "polygon", "broken_ring", "asymmetric"])
    points_count = random.randint(5, 9)
    base_radius = random.uniform(0.0015, 0.0035)
    angle_offset = random.uniform(0, 2 * math.pi)

    shape = []

    for i in range(points_count - 1):
        t = i / (points_count - 1)
        angle = angle_offset + (2 * math.pi * t)

        # Base radius with slight variation per type
        if shape_type == "spiral":
            r = base_radius * t
        elif shape_type == "star":
            r = base_radius * (1 if i % 2 == 0 else 0.45)
        elif shape_type == "polygon":
            r = base_radius
        elif shape_type == "broken_ring":
            r = base_radius if random.random() > 0.25 else base_radius * 0.3
        elif shape_type == "asymmetric":
            r = base_radius * random.uniform(0.4, 1.2)
        else:
            r = base_radius

        # Calculate intermediate point offset
        d_lat = r * math.cos(angle)
        d_lon = r * math.sin(angle) / math.cos(math.radians(lat))

        # ✅ Adjust points slightly toward Null Apex for convergence
        convergence_strength = 0.3  # 0 = no convergence, 1 = full convergence
        d_lat += (null_apex_lat - (lat + d_lat)) * convergence_strength
        d_lon += (null_apex_lon - (lon + d_lon)) * convergence_strength

        shape.append((lat + d_lat, lon + d_lon))

    # 3️⃣ Append the final Null Apex
    shape.append((null_apex_lat, null_apex_lon))

    return shape



    # ================= NULL APEX =================
    apex_lat, apex_lon = generate_null_apex(lat, lon, lore["theme"])
    shape.append((apex_lat, apex_lon))

    return shape

# ------------------ MAIN ENDPOINT ------------------
def generate_null_apex(lat, lon, story_theme: str):
    """
    Generate a unique Null Apex location based on the lore theme.
    The coordinates are slightly surreal compared to normal offsets.
    """
    # Base offsets
    base_offset = 0.003  # ~300m
    surreal_multiplier = random.uniform(1.5, 3.5)  # makes it feel different

    # Theme-based influence (optional)
    theme_influence = {
        "memory": 0.004,
        "identity": 0.005,
        "time": 0.006,
        "perception": 0.007,
        "geometry": 0.008,
        "orientation": 0.005,
        "sound": 0.004,
        "design": 0.006,
        "finality": 0.007,
        "distortion": 0.008
    }
    extra_offset = theme_influence.get(story_theme, 0.004)

    # Random angle
    angle = random.uniform(0, 2 * math.pi)

    # Apply offsets
    r = base_offset * surreal_multiplier + extra_offset
    apex_lat = lat + r * math.cos(angle)
    apex_lon = lon + r * math.sin(angle) / math.cos(math.radians(lat))

    return apex_lat, apex_lon

@app.get("/generate", response_model=List[Point])
async def generate(
    lat: float = Query(...),
    lon: float = Query(...),
    mode: str = Query(
        "random",
        regex="^(random|spooky|adventure|holy|death|aether_veil)$"
    ),
    samples: int = Query(1, ge=1, le=20)
):
    points: List[Point] = []



    # ===================== AETHER VEIL MODE =====================
    if mode == "aether_veil":
        lore = get_unused_lore()

        if lore is None:
            return [
                Point(
                    lat=lat,
                    lon=lon,
                    method="aether_veil",
                    link="",
                    story="All Aether Veil lores have been completed.",
                    exhausted=True
                )
            ]

        shape = generate_exotic_shape(
    lat,
    lon,
    lore_theme=lore["theme"]
)


        for idx, (p_lat, p_lon) in enumerate(shape):
            is_null = idx == len(shape) - 1

            story = (
                lore["null_apex"]
                if is_null
                else lore["fragments"][idx % len(lore["fragments"])]
            )

            points.append(Point(
                lat=p_lat,
                lon=p_lon,
                method="aether_veil",
                story=story,
                index=idx + 1,
                is_null_apex=is_null,
                lore_id=lore["id"],
                link=f"https://www.google.com/maps/search/?api=1&query={p_lat},{p_lon}"
            ))

        return points
    
    # ===================== EXISTING MODES (UNCHANGED) =====================
    for _ in range(samples):
        u = random.random()
        bearing = random.random() * 2 * math.pi

        if mode == "random":
            radius = 0.002
        elif mode == "spooky":
            radius = 0.005 + 0.002 * u
        elif mode == "adventure":
            radius = 0.003 + 0.001 * u
        elif mode == "holy":
            radius = 0.001 + 0.001 * u
        elif mode == "death":
            radius = 0.006 + 0.002 * u
        else:
            radius = 0.002

        delta_lat = radius * math.cos(bearing)
        delta_lon = radius * math.sin(bearing) / math.cos(math.radians(lat))

        p_lat = lat + delta_lat
        p_lon = lon + delta_lon

        points.append(Point(
            lat=p_lat,
            lon=p_lon,
            method=mode,
            link=f"https://www.google.com/maps/search/?api=1&query={p_lat},{p_lon}"
        ))

    return points

if SAFETY_STATE["panic"]:
    raise HTTPException(
        status_code=423,
        detail="Emergency mode active. Generation disabled."
    )

if SAFETY_STATE["journey_paused"]:
    raise HTTPException(
        status_code=409,
        detail="Journey paused for safety."
    )


# ------------------ RUN ------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "randonautica_backend:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
