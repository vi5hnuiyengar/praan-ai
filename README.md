# Praan AI — Intelligent Yoga Coaching

**Real-time pose detection, guided pranayama, and voice coaching — powered by AI, rooted in tradition.**

Built for the [NSF I-Corps Propelus Program](https://new.nsf.gov/funding/initiatives/i-corps) at Rutgers University.

![Praan AI Banner](docs/images/banner.png)
<!-- TODO: Add screenshot of the app landing page -->

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Pose Detection & Scoring System](#pose-detection--scoring-system)
- [Pose Library & Lateral Logic](#pose-library--lateral-logic)
- [Surya Namaskara Engine](#surya-namaskara-engine)
- [Voice Coaching System](#voice-coaching-system)
- [Pranayama Module](#pranayama-module)
- [Setup & Installation](#setup--installation)
- [Deployment](#deployment)
- [Project Structure](#project-structure)
- [Adding New Asanas](#adding-new-asanas)
- [Adding New Routines](#adding-new-routines)
- [Future Roadmap](#future-roadmap)
- [Team](#team)

---

## Overview

Praan AI is a web-based yoga coaching application that uses computer vision to provide real-time feedback on yoga pose accuracy. Users select a routine (pre-built or custom), and the app guides them through each pose with:

- **Camera-based pose detection** using MediaPipe Pose
- **Angle-based accuracy scoring** comparing the user's joint angles to ideal ranges
- **Spoken voice coaching** that tells users exactly what to adjust ("Raise your left arm higher")
- **Camera calibration** that ensures proper framing before practice begins
- **Step-by-step pose instructions** read aloud before each asana, making it accessible even for complete beginners

The app also includes a **pranayama module** with guided breathing exercises (Bhastrika, Kapaalabhaati, Anulom-Vilom) featuring animated visual cues and voice-guided pacing.

---

## Features

| Feature | Description |
|---|---|
| **Custom Routine Builder** | Pick from 15+ asanas (with Left/Right variants) to build personalized sequences |
| **Surya Namaskara Engine** | Authentic 12-pose Sun Salutation with configurable rounds (1-6) and automatic L/R alternation |
| **Real-Time Pose Scoring** | Angle-based joint comparison with live accuracy percentage |
| **Camera Calibration** | Checks full-body visibility, distance, and stability before starting |
| **Pre-Pose Instructions** | Voice reads detailed setup instructions step-by-step before each pose |
| **Voice Coaching** | Real-time spoken corrections ("Bend your right knee more") |
| **Lateral Pose System** | Bilateral poses automatically generate Left/Right variants with correct instructions |
| **Pranayama Module** | Guided breathing exercises with animated orb, timing, and voice cues |
| **Session Tracking** | Per-pose accuracy breakdown and session history |
| **Preset Routines** | "Daily 15-Minute Practice" and "Balance & Strength" with proper sequencing |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER'S BROWSER                           │
│                                                                 │
│  ┌──────────┐    ┌──────────────┐    ┌────────────────────┐    │
│  │  Camera   │───▶│  MediaPipe   │───▶│  Angle Calculation │    │
│  │  (WebRTC) │    │  Pose Model  │    │  & Pose Scoring    │    │
│  └──────────┘    │  (33 landmarks│    │                    │    │
│                  │   per frame)  │    │  calcAngle(a,b,c)  │    │
│                  └──────────────┘    │  scorePose()        │    │
│                                      │  generateFeedback() │    │
│  ┌──────────┐    ┌──────────────┐    └────────┬───────────┘    │
│  │  Canvas   │◀──│  Drawing     │             │                │
│  │  Overlay  │    │  Utils       │    ┌────────▼───────────┐    │
│  └──────────┘    └──────────────┘    │  Voice Coaching     │    │
│                                      │  (Speech Synthesis) │    │
│                                      └────────────────────┘    │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP (page loads, session saves)
                    ┌────────▼────────┐
                    │   Flask Server   │
                    │                  │
                    │  • Pose Library  │
                    │  • Routine Defs  │
                    │  • Lateral Logic │
                    │  • Surya Engine  │
                    │  • Session API   │
                    └─────────────────┘
```

**Key design decision:** All computer vision and scoring runs **client-side in the browser**. The Flask server only serves pages and stores session data. This means:

- **Zero latency** — no round-trip to a server for each frame
- **Privacy** — camera data never leaves the user's device
- **Scalability** — no GPU server costs; works on any hosting platform
- **Mobile-friendly** — works on phone browsers with front-facing cameras

### Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend | Flask (Python) | Page serving, routing, pose data, session API |
| Pose Detection | MediaPipe Pose (JS, via CDN) | 33-landmark body tracking at ~15-30fps |
| Scoring Engine | Vanilla JavaScript | Angle calculation, pose comparison, feedback generation |
| Voice | Web Speech Synthesis API | Browser-native text-to-speech for coaching |
| Camera | getUserMedia API | Webcam access with mirror display |
| Visualization | MediaPipe Drawing Utils + Canvas API | Skeleton overlay rendering |
| Deployment | Render / Gunicorn | Free-tier hosting with HTTPS (required for camera) |

---

## Pose Detection & Scoring System

This is the core intelligence of the app. Here's how it works:

### Step 1: Landmark Detection

MediaPipe Pose returns 33 body landmarks per frame, each with (x, y, z) coordinates normalized to [0, 1] and a visibility confidence score. We use 9 key landmarks:

```
        NOSE (0)
         |
  L_SHOULDER (11) ── R_SHOULDER (12)
      |                    |
  L_ELBOW (13)        R_ELBOW (14)
      |                    |
  L_WRIST (15)        R_WRIST (16)
      |                    |
  L_HIP (23) ──────── R_HIP (24)
      |                    |
  L_KNEE (25)         R_KNEE (26)
      |                    |
  L_ANKLE (27)        R_ANKLE (28)
```

### Step 2: Joint Angle Calculation

For any three landmarks A → B → C, we compute the angle at point B:

```
angle = |atan2(C.y - B.y, C.x - B.x) - atan2(A.y - B.y, A.x - B.x)|
```

This gives us 8 joint angles:

| Joint Angle | Landmarks Used (A → B → C) | What It Measures |
|---|---|---|
| `left_shoulder` | Left Hip → Left Shoulder → Left Elbow | How high/low the left arm is raised |
| `right_shoulder` | Right Hip → Right Shoulder → Right Elbow | How high/low the right arm is raised |
| `left_elbow` | Left Shoulder → Left Elbow → Left Wrist | Bend of the left arm |
| `right_elbow` | Right Shoulder → Right Elbow → Right Wrist | Bend of the right arm |
| `left_hip` | Left Shoulder → Left Hip → Left Knee | Forward/backward bend at left hip |
| `right_hip` | Right Shoulder → Right Hip → Right Knee | Forward/backward bend at right hip |
| `left_knee` | Left Hip → Left Knee → Left Ankle | Bend of the left leg |
| `right_knee` | Right Hip → Right Knee → Right Ankle | Bend of the right leg |

### Step 3: Scoring

Each asana defines **target angle ranges** for the relevant joints. For example, Warrior II (Right side):

```python
"angles_right": {
    "right_knee":    {"min": 80,  "max": 110},   # Front knee bent ~90°
    "left_knee":     {"min": 150, "max": 180},   # Back leg straight
    "left_shoulder": {"min": 75,  "max": 105},   # Arms at shoulder height (~90°)
    "right_shoulder":{"min": 75,  "max": 105},
    "left_elbow":    {"min": 160, "max": 180},   # Arms straight
    "right_elbow":   {"min": 160, "max": 180},
}
```

**How angle ranges were determined:**

- `min` and `max` define the "perfect zone" — if the user's angle falls within this range, that joint scores 100%
- The range width accounts for natural variation in body proportions
- Values were derived from biomechanical analysis of each pose:
  - A bent knee in a lunge = ~90° (range: 80-110° to allow variation)
  - A straight leg = ~180° (range: 165-180° because legs are rarely perfectly straight)
  - Arms at shoulder height = ~90° relative to torso (range: 75-105°)
  - Arms overhead = ~180° relative to torso (range: 150-180°)

**The scoring formula for each joint:**

```
midpoint = (min + max) / 2
tolerance = (max - min) / 2
difference = |user_angle - midpoint|

if difference ≤ tolerance:           score = 100%  (perfect zone)
if difference ≤ tolerance + 15°:     score = 70-100%  (close)
if difference ≤ tolerance + 30°:     score = 40-70%   (needs adjustment)
else:                                score = 0-40%    (significantly off)
```

The final pose score is the **average across all scored joints** for that asana.

### Step 4: Feedback Generation

The system identifies the **worst-scoring joint** and generates a specific correction:

```
If right_knee angle is 145° but target midpoint is 95°:
  → User's knee is too straight
  → Feedback: "Bend your right knee more"
```

The feedback mapping covers all 8 joints with directional cues (e.g., "raise" vs "lower", "bend" vs "straighten").

### Step 5: Hold Timer

The pose is considered "held" when accuracy stays above **55%** continuously. A timer fills up over the required hold duration. If accuracy drops below 55% for more than 2 seconds, the timer resets. This prevents the system from advancing when the user loses the pose.

---

## Pose Library & Lateral Logic

### Lateral Poses

Many yoga poses are asymmetric (done on one side, then the other). The app handles this with a **lateral expansion system**:

```python
"vrikshasana": {
    "lateral": True,
    "setup_instructions": [
        "Shift your weight onto your {standing_leg} foot",
        "Lift your {lifted_leg} foot...",
    ],
    "angles_right": { ... },  # When RIGHT foot is lifted
    "angles_left":  { ... },  # When LEFT foot is lifted
}
```

The `expand_lateral_pose(pose, side)` function:
1. Clones the pose data
2. Appends "(Right)" or "(Left)" to the name
3. Selects the correct angle set (`angles_right` or `angles_left`)
4. Replaces instruction placeholders: `{standing_leg}` → "left", `{lifted_leg}` → "right", etc.

This means every bilateral pose is defined **once** and generates two properly-worded variants automatically.

### Current Pose Library

| Asana | English | Lateral | Difficulty |
|---|---|---|---|
| Pranamasana | Prayer Pose | No | Beginner |
| Hasta Uttanasana | Raised Arms Pose | No | Beginner |
| Uttanasana | Standing Forward Fold | No | Beginner |
| Ashwa Sanchalanasana | Lunge Pose | Yes | Beginner |
| Phalakasana | Plank Pose | No | Beginner |
| Ashtanga Namaskara | Eight-Limbed Pose | No | Beginner |
| Bhujangasana | Cobra Pose | No | Beginner |
| Adho Mukha Svanasana | Downward-Facing Dog | No | Beginner |
| Vrikshasana | Tree Pose | Yes | Beginner |
| Utthita Trikonasana | Extended Triangle Pose | Yes | Beginner |
| Virabhadrasana II | Warrior II | Yes | Beginner |
| Parsvottanasana | Pyramid Pose | Yes | Intermediate |
| Anjaneyasana | Low Lunge | Yes | Beginner |
| Ardha Matsyendrasana | Half Lord of the Fishes | Yes | Intermediate |
| Marjaryasana-Bitilasana | Cat-Cow Stretch | No | Beginner |
| Utkatasana | Chair Pose | No | Beginner |
| Paschimottanasana | Seated Forward Fold | No | Beginner |
| Savasana | Corpse Pose | No | Beginner |

---

## Surya Namaskara Engine

The Sun Salutation is implemented as a dedicated generator function, not a static routine, because it has special requirements:

### The 12-Pose Sequence (per round)

```
1. Pranamasana (Prayer Pose)
2. Hasta Uttanasana (Raised Arms)
3. Uttanasana (Forward Fold)
4. Ashwa Sanchalanasana (Lunge — step back)     ← LATERAL: side alternates
5. Phalakasana (Plank)
6. Ashtanga Namaskara (Eight-Limbed)
7. Bhujangasana (Cobra)
8. Adho Mukha Svanasana (Downward Dog)
9. Ashwa Sanchalanasana (Lunge — step forward)   ← Same side as step 4
10. Uttanasana (Forward Fold)
11. Hasta Uttanasana (Raised Arms)
12. Pranamasana (Prayer Pose)
```

### Round Alternation Logic

```
Round 1: RIGHT leg steps back (poses 4 & 9)
Round 2: LEFT leg steps back
Round 3: RIGHT leg steps back
Round 4: LEFT leg steps back
...
```

So **2 rounds = one complete cycle** (both sides). The UI shows this:
- "3 rounds = Right, Left, Right · 36 poses · ~6 min"

The `build_surya_namaskara(rounds)` function generates the full flat pose list dynamically.

---

## Voice Coaching System

Voice coaching uses the **Web Speech Synthesis API** (browser-native, no external service).

### Three coaching modes:

1. **Pre-pose instructions:** Before each asana, the system reads every setup instruction step by step with visual highlighting. This is critical for beginners who may not know the poses.

2. **Real-time corrections:** During a pose hold, if accuracy drops below 70%, the system identifies the worst joint and speaks a specific correction every 3+ seconds (rate-limited to avoid overwhelming the user).

3. **Transitions:** "Well done! Let's move to the next pose." and "Session complete" announcements.

### Voice selection priority:
The system looks for calm, clear voices in this order: Samantha (macOS), Google UK English Female (Chrome), Karen (macOS), or any voice tagged as Female.

---

## Pranayama Module

The pranayama module is a separate page per exercise with:

- **Animated breathing orb:** Expands on inhale, contracts on exhale, glows on hold
- **Voice-guided pacing:** Speaks "In" / "Out" / "Hold" at the correct intervals
- **Round and set tracking:** Configurable rounds per set, sets per session, rest periods
- **Progress ring:** Visual progress through the current set

### Breathing timing per exercise:

| Exercise | Inhale | Hold | Exhale | Rounds | Sets |
|---|---|---|---|---|---|
| Bhastrika | 1s | — | 1s | 30 | 3 |
| Kapaalabhaati | 1.5s | — | 0.5s | 30 | 3 |
| Anulom-Vilom | 4s | 2s | 4s | 10 | 3 |

---

## Setup & Installation

### Prerequisites
- Python 3.8+
- A webcam (laptop built-in or external)
- A modern browser (Chrome recommended for best speech synthesis)

### Local Development

```bash
# Clone the repo
git clone https://github.com/your-username/praan-ai.git
cd praan-ai

# Install dependencies
pip install -r requirements.txt

# Run locally
python app.py
```

Open `http://localhost:5001` in your browser.

### Environment Variables

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Flask session encryption | (set in production) |
| `PORT` | Server port | `5001` |

---

## Deployment

### Render (Recommended — Free Tier)

1. Push code to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Render auto-detects the `Procfile`
5. Add environment variable: `SECRET_KEY` = (any random string)
6. Deploy → you get a URL like `praan-ai.onrender.com`

**Important:** Camera access requires HTTPS. Render provides this automatically. Locally, `localhost` is also treated as secure.

### The Procfile

```
web: gunicorn app:app --bind 0.0.0.0:$PORT
```

This tells Render to use Gunicorn (production WSGI server) instead of Flask's dev server.

---

## Project Structure

```
praan-ai/
├── app.py                  # Flask app, pose library, routines, lateral logic, API
├── requirements.txt        # Python dependencies (flask, gunicorn)
├── Procfile                # Deployment config for Render
├── .gitignore
├── README.md
├── templates/
│   ├── index.html          # Landing page with routine cards & Surya round picker
│   ├── build.html          # Custom routine builder with L/R pose selection
│   ├── practice.html       # Main practice page (camera, MediaPipe, scoring, voice)
│   ├── pranayama.html      # Breathing exercise page with animated orb
│   └── summary.html        # Session history page
└── docs/
    └── images/             # Screenshots for README
        ├── banner.png
        ├── calibration.png
        ├── pose-scoring.png
        └── pranayama.png
```

<!-- TODO: Add screenshots to docs/images/ -->

---

## Adding New Asanas

All poses live in the `POSE_LIBRARY` dictionary in `app.py`. To add a new pose:

### Non-lateral pose:

```python
"your_pose_id": {
    "id": "your_pose_id",
    "name": "Sanskrit Name",
    "english": "English Name",
    "description": "One-line description.",
    "difficulty": "beginner",
    "lateral": False,
    "hold_seconds": 15,
    "setup_instructions": [
        "Step-by-step instruction 1 (voice will read these aloud)",
        "Step-by-step instruction 2",
    ],
    "cues": ["Short sidebar cue 1", "Short sidebar cue 2"],
    "angles": {
        "left_knee": {"min": 160, "max": 180},
        # Add relevant joints only — not every pose uses all 8
    }
}
```

### Lateral (bilateral) pose:

```python
"your_pose_id": {
    ...
    "lateral": True,
    "setup_instructions": [
        "Place your {front_leg} foot forward",      # Auto-replaced
        "Extend your {back_leg} leg back",
    ],
    "angles_right": { ... },  # Angles when RIGHT side is forward
    "angles_left":  { ... },  # Angles when LEFT side is forward
}
```

**Available placeholders:** `{front_leg}`, `{back_leg}`, `{standing_leg}`, `{lifted_leg}`

### How to determine angle values:

1. Do the pose yourself with the app running
2. Open browser DevTools console
3. Add `console.log(userAngles)` inside `processPoseFrame()` in `practice.html`
4. Note the angle values when you're in good form
5. Set `min` = your_angle - 15°, `max` = your_angle + 15°

---

## Adding New Routines

Routines are defined in the `ROUTINES` dictionary in `app.py`:

```python
"my_routine": {
    "name": "Display Name",
    "description": "Description shown on home page.",
    "duration": "10-15 min",
    "level": "Beginner",
    "type": "fixed",
    "pose_ids": [
        ("pranamasana", None),                    # Non-lateral
        ("vrikshasana", "left"),                   # Left side
        ("vrikshasana", "right"),                  # Right side
        ("__surya_3_rounds__", None),              # Insert 3 rounds of Surya Namaskara
        ("savasana", None),
    ]
}
```

The tuple format is `(pose_id, side)` where `side` is `"left"`, `"right"`, or `None`.

---

## Future Roadmap

- [ ] **Pose reference images:** Show illustrations during the instruction phase
- [ ] **Custom voice packs:** Pre-recorded Sanskrit pronunciation for asana names
- [ ] **Cloud TTS integration:** Higher-quality voice coaching (Google Cloud / ElevenLabs)
- [ ] **Persistent session storage:** Database backend for long-term progress tracking
- [ ] **Difficulty progression:** Adaptive hold times based on past performance
- [ ] **Video recording:** Optional session recording for self-review
- [ ] **Multi-language support:** Hindi, Kannada interface options
- [ ] **Iyengar / Ashtanga modes:** Style-specific routines and timing patterns
- [ ] **Wearable integration:** Heart rate monitoring during practice

---

## Team

**Praan AI** is built by a team at Rutgers University as part of the NSF I-Corps Propelus Program.

- **Technical Lead** — AI/ML development, pose detection system, architecture
- **UX Design** — User research, interface design, accessibility

---

*Built with Flask, MediaPipe, and a deep respect for the yoga tradition.*
