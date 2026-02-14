"""
Praan AI - Smart Yoga Coaching App
Flask backend serving the yoga practice, pranayama, and session tracking modules.
Built for NSF I-Corps customer discovery.
"""

from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
import json
import os
import uuid

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "praan-ai-dev-key-2025")

# ──────────────────────────────────────────────
# FULL POSE LIBRARY
# ──────────────────────────────────────────────
POSE_LIBRARY = {
    "mountain": {
        "id": "mountain",
        "name": "Tadasana",
        "english": "Mountain Pose",
        "description": "The foundation of all standing poses. Stand tall, grounded, and aligned.",
        "difficulty": "beginner",
        "hold_seconds": 10,
        "setup_instructions": [
            "Stand with your feet together or hip-width apart",
            "Let your arms hang naturally at your sides with palms facing forward",
            "Distribute your weight evenly across both feet",
            "Engage your thigh muscles gently and lift your kneecaps",
            "Lengthen your spine upward — imagine a string pulling the crown of your head to the ceiling",
            "Relax your shoulders away from your ears"
        ],
        "cues": [
            "Stand tall with feet together",
            "Arms at your sides, palms forward",
            "Engage your thighs, lift your chest"
        ],
        "angles": {
            "left_elbow": {"min": 160, "max": 180},
            "right_elbow": {"min": 160, "max": 180},
            "left_knee": {"min": 165, "max": 180},
            "right_knee": {"min": 165, "max": 180},
            "left_shoulder": {"min": 0, "max": 30},
            "right_shoulder": {"min": 0, "max": 30}
        }
    },
    "raised_arms": {
        "id": "raised_arms",
        "name": "Urdhva Hastasana",
        "english": "Upward Salute",
        "description": "A full-body stretch reaching toward the sky. Opens the chest and shoulders.",
        "difficulty": "beginner",
        "hold_seconds": 10,
        "setup_instructions": [
            "Start in Mountain Pose with feet together",
            "On an inhale, sweep both arms out to the sides and up overhead",
            "Bring your palms together above your head if comfortable",
            "Keep your shoulders relaxed — don't hunch them up to your ears",
            "Gently look up toward your thumbs",
            "Keep your legs straight and strong"
        ],
        "cues": [
            "Reach arms high overhead",
            "Palms together, gaze up",
            "Keep shoulders away from ears"
        ],
        "angles": {
            "left_shoulder": {"min": 160, "max": 180},
            "right_shoulder": {"min": 160, "max": 180},
            "left_elbow": {"min": 160, "max": 180},
            "right_elbow": {"min": 160, "max": 180},
            "left_knee": {"min": 165, "max": 180},
            "right_knee": {"min": 165, "max": 180}
        }
    },
    "forward_fold": {
        "id": "forward_fold",
        "name": "Uttanasana",
        "english": "Standing Forward Fold",
        "description": "A calming fold that stretches the hamstrings and releases the spine.",
        "difficulty": "beginner",
        "hold_seconds": 12,
        "setup_instructions": [
            "Stand with feet hip-width apart",
            "On an exhale, hinge forward at your hips — not your waist",
            "Let your head and arms hang heavy toward the floor",
            "It's okay if your hands don't reach the floor — bend your knees slightly if needed",
            "Let gravity do the work — don't force the stretch",
            "Relax your neck completely"
        ],
        "cues": [
            "Fold forward from the hips",
            "Let head hang heavy",
            "Slight bend in knees is fine"
        ],
        "angles": {
            "left_hip": {"min": 20, "max": 70},
            "right_hip": {"min": 20, "max": 70},
            "left_knee": {"min": 150, "max": 180},
            "right_knee": {"min": 150, "max": 180}
        }
    },
    "warrior1": {
        "id": "warrior1",
        "name": "Virabhadrasana I",
        "english": "Warrior I",
        "description": "A powerful standing lunge that builds leg strength and opens the hips.",
        "difficulty": "beginner",
        "hold_seconds": 15,
        "setup_instructions": [
            "Start standing, then step your LEFT foot back about 3 to 4 feet",
            "Your front RIGHT knee should be directly over your right ankle",
            "Bend your front knee to about 90 degrees — your thigh should be close to parallel with the floor",
            "Keep your back LEFT leg straight and strong",
            "Turn your back foot out slightly at about 45 degrees",
            "Raise BOTH arms straight up overhead, palms facing each other",
            "Square your hips forward — imagine headlights on your hip bones pointing straight ahead"
        ],
        "cues": [
            "Front knee bent to 90 degrees",
            "Back leg straight and strong",
            "Both arms reaching high"
        ],
        "angles": {
            "right_knee": {"min": 80, "max": 110},
            "left_knee": {"min": 150, "max": 180},
            "left_shoulder": {"min": 150, "max": 180},
            "right_shoulder": {"min": 150, "max": 180}
        }
    },
    "warrior2": {
        "id": "warrior2",
        "name": "Virabhadrasana II",
        "english": "Warrior II",
        "description": "A wide stance that builds endurance. Arms extend like wings, gaze forward.",
        "difficulty": "beginner",
        "hold_seconds": 15,
        "setup_instructions": [
            "Stand with your feet wide apart — about 3 to 4 feet",
            "Turn your RIGHT foot out 90 degrees so toes point to the right",
            "Keep your LEFT foot turned in slightly",
            "Bend your RIGHT knee to about 90 degrees — keep it over your ankle, not past your toes",
            "Extend BOTH arms out to the sides at shoulder height, parallel to the floor",
            "Keep your arms strong and active, palms facing down",
            "Turn your head to look over your RIGHT hand",
            "Keep your torso upright — don't lean forward"
        ],
        "cues": [
            "Wide stance, front knee bent",
            "Arms extended at shoulder height",
            "Gaze over front hand"
        ],
        "angles": {
            "right_knee": {"min": 80, "max": 110},
            "left_knee": {"min": 150, "max": 180},
            "left_shoulder": {"min": 75, "max": 105},
            "right_shoulder": {"min": 75, "max": 105},
            "left_elbow": {"min": 160, "max": 180},
            "right_elbow": {"min": 160, "max": 180}
        }
    },
    "warrior3": {
        "id": "warrior3",
        "name": "Virabhadrasana III",
        "english": "Warrior III",
        "description": "A challenging balance pose where your body forms a T-shape.",
        "difficulty": "intermediate",
        "hold_seconds": 12,
        "setup_instructions": [
            "Start standing on both feet",
            "Shift all your weight onto your RIGHT foot",
            "Slowly hinge forward at the hips while lifting your LEFT leg behind you",
            "Keep your LEFT leg straight as it lifts — flex the foot",
            "Extend both arms forward past your ears, or keep them alongside your body",
            "Your body should form a straight line from fingertips to your lifted heel — like a T shape",
            "Pick a spot on the floor ahead of you to focus on for balance",
            "Keep your standing leg strong with a micro-bend in the knee"
        ],
        "cues": [
            "Balance on one leg",
            "Body forms a T shape",
            "Fix your gaze on one point"
        ],
        "angles": {
            "right_knee": {"min": 160, "max": 180},
            "left_hip": {"min": 150, "max": 180},
            "left_shoulder": {"min": 150, "max": 180},
            "right_shoulder": {"min": 150, "max": 180}
        }
    },
    "tree": {
        "id": "tree",
        "name": "Vrksasana",
        "english": "Tree Pose",
        "description": "A classic balance pose. Stand on one leg with the other foot on your inner thigh.",
        "difficulty": "beginner",
        "hold_seconds": 15,
        "setup_instructions": [
            "Stand tall in Mountain Pose",
            "Shift your weight onto your LEFT foot — root it firmly into the ground",
            "Slowly lift your RIGHT foot off the ground",
            "Place the sole of your RIGHT foot on your inner LEFT thigh — or on your calf if that's easier",
            "NEVER place your foot on your knee — above or below it only",
            "Bring your hands together at your chest in prayer position",
            "Or raise your arms overhead like branches of a tree",
            "Find a fixed point in front of you to gaze at — this helps with balance"
        ],
        "cues": [
            "Root through standing foot",
            "Foot on inner thigh or calf, never knee",
            "Steady gaze on a fixed point"
        ],
        "angles": {
            "left_knee": {"min": 165, "max": 180},
            "right_knee": {"min": 30, "max": 80},
            "right_hip": {"min": 30, "max": 80}
        }
    },
    "chair": {
        "id": "chair",
        "name": "Utkatasana",
        "english": "Chair Pose",
        "description": "Like sitting in an invisible chair. Strengthens thighs, calves, and spine.",
        "difficulty": "beginner",
        "hold_seconds": 12,
        "setup_instructions": [
            "Stand with your feet together or hip-width apart",
            "On an inhale, raise both arms straight up overhead",
            "On an exhale, bend BOTH knees and lower your hips as if sitting back into a chair",
            "Keep your knees behind your toes — shift your weight into your heels",
            "Your thighs should angle toward parallel with the floor",
            "Keep your chest lifted and your spine long — don't round forward",
            "Your arms stay reaching up with biceps close to your ears",
            "Breathe steadily — this pose is intense but keep breathing"
        ],
        "cues": [
            "Sit back as if into a chair",
            "Weight in your heels",
            "Arms strong overhead"
        ],
        "angles": {
            "left_knee": {"min": 100, "max": 140},
            "right_knee": {"min": 100, "max": 140},
            "left_shoulder": {"min": 150, "max": 180},
            "right_shoulder": {"min": 150, "max": 180}
        }
    },
    "triangle": {
        "id": "triangle",
        "name": "Trikonasana",
        "english": "Triangle Pose",
        "description": "A deep side stretch that opens the chest and strengthens the legs.",
        "difficulty": "beginner",
        "hold_seconds": 15,
        "setup_instructions": [
            "Stand with feet wide apart — about 3 to 4 feet",
            "Turn your RIGHT foot out 90 degrees",
            "Keep your LEFT foot turned in slightly",
            "Extend both arms out at shoulder height",
            "On an exhale, reach your RIGHT hand toward your right foot",
            "Tilt your torso to the right — imagine you're sliding between two panes of glass",
            "Place your right hand on your shin, ankle, or the floor",
            "Extend your LEFT arm straight up to the ceiling",
            "Turn your head to look up at your left hand"
        ],
        "cues": [
            "Wide stance, side stretch",
            "Bottom hand on shin or ankle",
            "Top arm reaches to ceiling"
        ],
        "angles": {
            "left_knee": {"min": 165, "max": 180},
            "right_knee": {"min": 165, "max": 180},
            "left_shoulder": {"min": 150, "max": 180},
            "right_shoulder": {"min": 150, "max": 180}
        }
    },
    "goddess": {
        "id": "goddess",
        "name": "Utkata Konasana",
        "english": "Goddess Pose",
        "description": "A wide-legged squat that opens the hips and strengthens the legs.",
        "difficulty": "beginner",
        "hold_seconds": 12,
        "setup_instructions": [
            "Stand with your feet wide apart — about 3 feet",
            "Turn both feet out at about 45 degrees",
            "On an exhale, bend both knees deeply — aim for knees over ankles",
            "Lower your hips toward knee height",
            "Keep your torso upright — don't lean forward",
            "Bring your arms into a goalpost shape: elbows at shoulder height, bent at 90 degrees",
            "Or bring palms together at your chest",
            "Engage your core and feel the power in your legs"
        ],
        "cues": [
            "Wide squat, toes turned out",
            "Knees track over toes",
            "Spine stays tall"
        ],
        "angles": {
            "left_knee": {"min": 80, "max": 120},
            "right_knee": {"min": 80, "max": 120},
            "left_shoulder": {"min": 60, "max": 100},
            "right_shoulder": {"min": 60, "max": 100}
        }
    }
}

# ──────────────────────────────────────────────
# PRE-BUILT ROUTINES
# ──────────────────────────────────────────────
ROUTINES = {
    "sun_salutation": {
        "name": "Sun Salutation Flow",
        "description": "A classic energizing sequence. Great for warming up.",
        "duration": "8-12 min",
        "level": "Beginner",
        "pose_ids": ["mountain", "raised_arms", "forward_fold", "warrior1", "mountain"]
    },
    "balance_flow": {
        "name": "Balance & Strength",
        "description": "Build stability and core strength with standing balance poses.",
        "duration": "10-15 min",
        "level": "Intermediate",
        "pose_ids": ["mountain", "tree", "warrior3", "chair", "warrior1", "warrior2"]
    },
    "gentle_stretch": {
        "name": "Gentle Stretch",
        "description": "A relaxing sequence for flexibility and tension release.",
        "duration": "8-10 min",
        "level": "Beginner",
        "pose_ids": ["mountain", "raised_arms", "forward_fold", "triangle", "mountain"]
    }
}

# ──────────────────────────────────────────────
# PRANAYAMA EXERCISES DATABASE
# ──────────────────────────────────────────────
PRANAYAMA = {
    "bhastrika": {
        "name": "Bhastrika",
        "sanskrit": "भस्त्रिका",
        "english": "Bellows Breath",
        "description": "Forceful inhale and exhale through the nose. Energizes the body and clears the mind.",
        "default_rounds": 30,
        "inhale_seconds": 1,
        "exhale_seconds": 1,
        "rest_between_sets": 15,
        "sets": 3,
        "instructions": [
            "Sit comfortably with spine erect",
            "Take a deep breath in, then begin rapid breathing",
            "Inhale and exhale forcefully through the nose",
            "Belly moves out on inhale, in on exhale",
            "Keep the rhythm steady and controlled"
        ]
    },
    "kapalabhati": {
        "name": "Kapaalabhaati",
        "sanskrit": "कपालभाति",
        "english": "Skull-Shining Breath",
        "description": "Active exhale with passive inhale. Cleanses the respiratory system and energizes.",
        "default_rounds": 30,
        "inhale_seconds": 1.5,
        "exhale_seconds": 0.5,
        "rest_between_sets": 20,
        "sets": 3,
        "instructions": [
            "Sit tall with hands on knees",
            "Take a deep breath in to begin",
            "Exhale sharply by contracting your belly",
            "Let the inhale happen passively",
            "Focus on the forceful exhale only"
        ]
    },
    "anulom_vilom": {
        "name": "Anulom-Vilom",
        "sanskrit": "अनुलोम विलोम",
        "english": "Alternate Nostril Breathing",
        "description": "Calming breath that balances the left and right energy channels.",
        "default_rounds": 10,
        "inhale_seconds": 4,
        "exhale_seconds": 4,
        "hold_seconds": 2,
        "rest_between_sets": 10,
        "sets": 3,
        "instructions": [
            "Sit comfortably, left hand on left knee",
            "Right thumb closes right nostril",
            "Inhale slowly through left nostril",
            "Close left nostril with ring finger, open right",
            "Exhale slowly through right nostril",
            "Inhale through right, then switch and exhale left"
        ]
    }
}

# ──────────────────────────────────────────────
# ROUTES
# ──────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", routines=ROUTINES, pranayama=PRANAYAMA, pose_library=POSE_LIBRARY)


@app.route("/build")
def build_routine():
    return render_template("build.html", pose_library=POSE_LIBRARY)


@app.route("/practice/<routine_id>")
def practice_preset(routine_id):
    routine = ROUTINES.get(routine_id)
    if not routine:
        return "Routine not found", 404
    poses = [POSE_LIBRARY[pid] for pid in routine["pose_ids"] if pid in POSE_LIBRARY]
    return render_template("practice.html", routine_name=routine["name"], poses=poses, routine_id=routine_id)


@app.route("/practice/custom", methods=["POST"])
def practice_custom():
    pose_ids = request.form.getlist("poses")
    if not pose_ids:
        return "No poses selected", 400
    poses = [POSE_LIBRARY[pid] for pid in pose_ids if pid in POSE_LIBRARY]
    return render_template("practice.html", routine_name="Custom Routine", poses=poses, routine_id="custom")


@app.route("/pranayama/<exercise_id>")
def pranayama(exercise_id):
    exercise = PRANAYAMA.get(exercise_id)
    if not exercise:
        return "Exercise not found", 404
    return render_template("pranayama.html", exercise=exercise)


@app.route("/summary")
def summary():
    return render_template("summary.html")


@app.route("/api/save_session", methods=["POST"])
def save_session():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    session_record = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "type": data.get("type", "yoga"),
        "routine_name": data.get("routine_name", ""),
        "duration_seconds": data.get("duration_seconds", 0),
        "poses_completed": data.get("poses_completed", 0),
        "total_poses": data.get("total_poses", 0),
        "average_accuracy": data.get("average_accuracy", 0),
        "pose_scores": data.get("pose_scores", []),
        "rounds_completed": data.get("rounds_completed", 0),
    }
    if "sessions" not in session:
        session["sessions"] = []
    session["sessions"].append(session_record)
    session.modified = True
    return jsonify({"status": "saved", "session": session_record})


@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    return jsonify(session.get("sessions", []))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=True, host="0.0.0.0", port=port)
