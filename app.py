"""
Praan AI - Smart Yoga Coaching App
Flask backend with lateral pose logic, Sun Salutation rounds, expanded pose library.
Built for NSF I-Corps customer discovery.
"""

from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
import json, os, uuid, copy

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "praan-ai-dev-key-2025")

# ──────────────────────────────────────────────
# FULL POSE LIBRARY
# Each pose can have "lateral": true, meaning it needs Left/Right variants.
# For lateral poses, angles are defined for ONE side (right-forward).
# The app mirrors them for the other side.
# ──────────────────────────────────────────────
POSE_LIBRARY = {
    # ── STANDING / NEUTRAL ──
    "pranamasana": {
        "id": "pranamasana", "name": "Pranamasana", "english": "Prayer Pose",
        "description": "Stand tall with hands at heart center. A grounding pose that establishes focus.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 8,
        "setup_instructions": [
            "Stand with your feet together, weight evenly distributed",
            "Bring your palms together at your heart center in Namaste",
            "Close your eyes or soften your gaze downward",
            "Take a deep breath and set an intention for your practice",
            "Keep your spine long and shoulders relaxed"
        ],
        "cues": ["Feet together, palms at heart", "Spine tall, shoulders relaxed", "Breathe deeply"],
        "angles": {
            "left_knee": {"min": 165, "max": 180}, "right_knee": {"min": 165, "max": 180},
            "left_shoulder": {"min": 0, "max": 40}, "right_shoulder": {"min": 0, "max": 40}
        }
    },
    "hasta_uttanasana": {
        "id": "hasta_uttanasana", "name": "Hasta Uttanasana", "english": "Raised Arms Pose",
        "description": "A full-body stretch reaching toward the sky. Opens the chest and lengthens the abdomen.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 8,
        "setup_instructions": [
            "From Prayer Pose, inhale deeply",
            "Sweep both arms out to the sides and up overhead",
            "Bring palms together above your head",
            "Gently arch back, lifting your chest toward the ceiling",
            "Keep your shoulders down, away from your ears",
            "Look up toward your thumbs"
        ],
        "cues": ["Arms high overhead", "Gentle arch back", "Gaze up"],
        "angles": {
            "left_shoulder": {"min": 160, "max": 180}, "right_shoulder": {"min": 160, "max": 180},
            "left_elbow": {"min": 160, "max": 180}, "right_elbow": {"min": 160, "max": 180},
            "left_knee": {"min": 165, "max": 180}, "right_knee": {"min": 165, "max": 180}
        }
    },
    "uttanasana": {
        "id": "uttanasana", "name": "Uttanasana", "english": "Standing Forward Fold",
        "description": "A calming fold that stretches the hamstrings and releases the lower back.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 10,
        "setup_instructions": [
            "From Raised Arms, exhale and hinge forward at your hips",
            "Let your head and arms hang heavy toward the floor",
            "Bend your knees slightly if your hamstrings are tight — that's perfectly fine",
            "Let gravity pull you deeper — don't force it",
            "Place your hands on the floor, your shins, or grab opposite elbows",
            "Relax your neck completely"
        ],
        "cues": ["Fold from the hips", "Head hangs heavy", "Bend knees if needed"],
        "angles": {
            "left_hip": {"min": 20, "max": 70}, "right_hip": {"min": 20, "max": 70},
            "left_knee": {"min": 145, "max": 180}, "right_knee": {"min": 145, "max": 180}
        }
    },
    "ashwa_sanchalanasana": {
        "id": "ashwa_sanchalanasana", "name": "Ashwa Sanchalanasana", "english": "Lunge Pose",
        "description": "A deep lunge that opens the hip flexors and builds leg strength.",
        "difficulty": "beginner", "lateral": True, "hold_seconds": 8,
        "setup_instructions": [
            "From Forward Fold, bend your knees and place your hands on the floor",
            "Step your {back_leg} foot far back behind you",
            "Lower your {back_leg} knee gently to the floor",
            "Your {front_leg} knee should be directly over your {front_leg} ankle at about 90 degrees",
            "Press your hips forward and down to feel a stretch in the {back_leg} hip flexor",
            "Look forward, keep your chest lifted"
        ],
        "cues": ["{back_leg} leg back, knee down", "{front_leg} knee over ankle at 90°", "Hips pressing forward"],
        "angles_right": {
            "right_knee": {"min": 75, "max": 110}, "left_knee": {"min": 140, "max": 180},
            "left_hip": {"min": 140, "max": 180}
        },
        "angles_left": {
            "left_knee": {"min": 75, "max": 110}, "right_knee": {"min": 140, "max": 180},
            "right_hip": {"min": 140, "max": 180}
        }
    },
    "phalakasana": {
        "id": "phalakasana", "name": "Phalakasana", "english": "Plank Pose",
        "description": "A full-body strengthener. Like the top of a push-up — builds core and arm strength.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 10,
        "setup_instructions": [
            "From Lunge Pose, step your front foot back to meet the other",
            "Your body should form one straight line from head to heels",
            "Hands are directly under your shoulders, arms straight",
            "Engage your core — pull your belly button toward your spine",
            "Keep your hips level — don't let them sag or pike up",
            "Look at the floor just ahead of your hands",
            "Breathe steadily — hold strong"
        ],
        "cues": ["Straight line from head to heels", "Core engaged", "Hands under shoulders"],
        "angles": {
            "left_elbow": {"min": 160, "max": 180}, "right_elbow": {"min": 160, "max": 180},
            "left_hip": {"min": 160, "max": 180}, "right_hip": {"min": 160, "max": 180}
        }
    },
    "ashtanga_namaskara": {
        "id": "ashtanga_namaskara", "name": "Ashtanga Namaskara", "english": "Eight-Limbed Pose",
        "description": "Lower knees, chest, and chin to the floor. Builds arm strength and back flexibility.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 5,
        "setup_instructions": [
            "From Plank Pose, exhale and lower your knees to the floor first",
            "Then lower your chest and chin to the floor",
            "Keep your hips lifted slightly off the ground",
            "Your eight points of contact: two feet, two knees, two hands, chest, chin",
            "Your elbows stay close to your body, pointing back",
            "This is a brief transitional pose — hold for a moment"
        ],
        "cues": ["Knees, chest, chin down", "Hips stay lifted", "Elbows close to body"],
        "angles": {
            "left_elbow": {"min": 40, "max": 90}, "right_elbow": {"min": 40, "max": 90}
        }
    },
    "bhujangasana": {
        "id": "bhujangasana", "name": "Bhujangasana", "english": "Cobra Pose",
        "description": "A gentle backbend that opens the heart and strengthens the spine.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 10,
        "setup_instructions": [
            "From Eight-Limbed Pose, slide your body forward along the floor",
            "Place your palms flat under your shoulders",
            "On an inhale, press into your hands and slowly lift your chest off the floor",
            "Keep your elbows slightly bent and close to your body",
            "Roll your shoulders back and down — open your chest",
            "Lift only as high as comfortable — don't crunch your lower back",
            "Look slightly upward or straight ahead"
        ],
        "cues": ["Lift chest gently", "Shoulders back and down", "Don't crunch lower back"],
        "angles": {
            "left_elbow": {"min": 120, "max": 170}, "right_elbow": {"min": 120, "max": 170},
            "left_shoulder": {"min": 15, "max": 55}, "right_shoulder": {"min": 15, "max": 55}
        }
    },
    "adho_mukha_svanasana": {
        "id": "adho_mukha_svanasana", "name": "Adho Mukha Svanasana", "english": "Downward-Facing Dog",
        "description": "The iconic inverted V. Calms the mind and stretches the entire back body.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 15,
        "setup_instructions": [
            "From Cobra, tuck your toes under",
            "Exhale and push your hips up and back toward the ceiling",
            "Your body should form an inverted V shape",
            "Spread your fingers wide and press firmly into the mat",
            "Straighten your legs as much as comfortable — slight knee bend is fine",
            "Let your head hang between your arms, ears in line with upper arms",
            "Push the floor away and reach your heels toward the ground",
            "Take 5 deep breaths here"
        ],
        "cues": ["Inverted V shape", "Hips high, heels reaching down", "Head hangs relaxed"],
        "angles": {
            "left_shoulder": {"min": 150, "max": 180}, "right_shoulder": {"min": 150, "max": 180},
            "left_hip": {"min": 50, "max": 100}, "right_hip": {"min": 50, "max": 100}
        }
    },

    # ── LATERAL POSES ──
    "vrikshasana": {
        "id": "vrikshasana", "name": "Vrikshasana", "english": "Tree Pose",
        "description": "A classic balance pose. Stand on one leg with the other foot on your inner thigh.",
        "difficulty": "beginner", "lateral": True, "hold_seconds": 30,
        "setup_instructions": [
            "Stand tall with both feet on the ground",
            "Shift your weight onto your {standing_leg} foot — root it firmly",
            "Slowly lift your {lifted_leg} foot off the ground",
            "Place the sole of your {lifted_leg} foot on your inner {standing_leg} thigh or calf",
            "NEVER place your foot on your knee — above or below only",
            "Bring hands to prayer at your chest, or raise arms overhead",
            "Find a fixed point in front of you to gaze at for balance",
            "Breathe steadily and feel yourself rooted like a tree"
        ],
        "cues": ["Root through {standing_leg} foot", "Foot on thigh or calf, never knee", "Steady gaze forward"],
        "angles_right": {
            "left_knee": {"min": 165, "max": 180}, "right_knee": {"min": 20, "max": 80},
            "right_hip": {"min": 20, "max": 80}
        },
        "angles_left": {
            "right_knee": {"min": 165, "max": 180}, "left_knee": {"min": 20, "max": 80},
            "left_hip": {"min": 20, "max": 80}
        }
    },
    "utthita_trikonasana": {
        "id": "utthita_trikonasana", "name": "Utthita Trikonasana", "english": "Extended Triangle Pose",
        "description": "A deep side stretch that opens the chest, lengthens the waist, and strengthens the legs.",
        "difficulty": "beginner", "lateral": True, "hold_seconds": 30,
        "setup_instructions": [
            "Stand with feet wide apart — about 3 to 4 feet",
            "Turn your {front_leg} foot out 90 degrees, {back_leg} foot slightly inward",
            "Extend both arms out at shoulder height",
            "On an exhale, reach your {front_leg} hand toward your {front_leg} foot",
            "Tilt your torso sideways — imagine sliding between two panes of glass",
            "Place your {front_leg} hand on your shin, ankle, or the floor",
            "Extend your {back_leg} arm straight up to the ceiling",
            "Turn your head to look up at your top hand",
            "Keep both legs straight and strong"
        ],
        "cues": ["Wide stance, {front_leg} foot turned out", "Side stretch, hand on shin", "Top arm to ceiling"],
        "angles_right": {
            "left_knee": {"min": 165, "max": 180}, "right_knee": {"min": 165, "max": 180},
            "left_shoulder": {"min": 150, "max": 180}, "right_shoulder": {"min": 150, "max": 180}
        },
        "angles_left": {
            "left_knee": {"min": 165, "max": 180}, "right_knee": {"min": 165, "max": 180},
            "left_shoulder": {"min": 150, "max": 180}, "right_shoulder": {"min": 150, "max": 180}
        }
    },
    "virabhadrasana2": {
        "id": "virabhadrasana2", "name": "Virabhadrasana II", "english": "Warrior II",
        "description": "A wide power stance that builds leg endurance. Arms extend like wings.",
        "difficulty": "beginner", "lateral": True, "hold_seconds": 30,
        "setup_instructions": [
            "Stand with feet wide apart — about 3 to 4 feet",
            "Turn your {front_leg} foot out 90 degrees so toes point to the side",
            "Keep your {back_leg} foot turned in slightly",
            "Bend your {front_leg} knee to about 90 degrees — keep it over your ankle",
            "Extend BOTH arms out to the sides at shoulder height, parallel to the floor",
            "Keep your arms strong, palms facing down",
            "Turn your head to gaze over your {front_leg} hand",
            "Keep your torso upright and centered — don't lean toward the front leg"
        ],
        "cues": ["Wide stance, {front_leg} knee bent 90°", "Arms at shoulder height", "Gaze over {front_leg} hand"],
        "angles_right": {
            "right_knee": {"min": 80, "max": 110}, "left_knee": {"min": 150, "max": 180},
            "left_shoulder": {"min": 75, "max": 105}, "right_shoulder": {"min": 75, "max": 105},
            "left_elbow": {"min": 160, "max": 180}, "right_elbow": {"min": 160, "max": 180}
        },
        "angles_left": {
            "left_knee": {"min": 80, "max": 110}, "right_knee": {"min": 150, "max": 180},
            "left_shoulder": {"min": 75, "max": 105}, "right_shoulder": {"min": 75, "max": 105},
            "left_elbow": {"min": 160, "max": 180}, "right_elbow": {"min": 160, "max": 180}
        }
    },
    "parsvottanasana": {
        "id": "parsvottanasana", "name": "Parsvottanasana", "english": "Pyramid Pose",
        "description": "An intense side stretch that deeply stretches the hamstrings and calms the mind.",
        "difficulty": "intermediate", "lateral": True, "hold_seconds": 25,
        "setup_instructions": [
            "Stand with feet about 3 feet apart, {front_leg} foot forward",
            "Turn your {back_leg} foot out at 45 degrees",
            "Square your hips forward — both hip bones point ahead",
            "Bring your hands behind your back in reverse prayer, or hold opposite elbows",
            "On an exhale, hinge at the hips and fold over your {front_leg} leg",
            "Keep both legs straight — micro-bend in the front knee if needed",
            "Let your torso drape over your {front_leg} thigh",
            "Keep your spine long as you fold — don't round your back"
        ],
        "cues": ["{front_leg} leg forward, hips squared", "Fold over {front_leg} leg", "Both legs straight"],
        "angles_right": {
            "right_knee": {"min": 160, "max": 180}, "left_knee": {"min": 160, "max": 180},
            "right_hip": {"min": 30, "max": 80}
        },
        "angles_left": {
            "left_knee": {"min": 160, "max": 180}, "right_knee": {"min": 160, "max": 180},
            "left_hip": {"min": 30, "max": 80}
        }
    },
    "anjaneyasana": {
        "id": "anjaneyasana", "name": "Anjaneyasana", "english": "Low Lunge",
        "description": "A deep lunge with arms raised. Opens the hip flexors and chest beautifully.",
        "difficulty": "beginner", "lateral": True, "hold_seconds": 25,
        "setup_instructions": [
            "From standing, step your {back_leg} foot far back into a lunge",
            "Lower your {back_leg} knee gently to the floor",
            "Your {front_leg} knee is directly over your {front_leg} ankle at 90 degrees",
            "On an inhale, sweep both arms up overhead",
            "Lift your chest and gently arch your upper back",
            "Press your hips forward and down to deepen the stretch",
            "Keep your core engaged to protect your lower back",
            "Breathe deeply and relax your shoulders away from ears"
        ],
        "cues": ["{back_leg} knee down, {front_leg} knee at 90°", "Arms overhead, chest lifted", "Hips pressing forward"],
        "angles_right": {
            "right_knee": {"min": 75, "max": 110}, "left_knee": {"min": 140, "max": 180},
            "left_shoulder": {"min": 150, "max": 180}, "right_shoulder": {"min": 150, "max": 180}
        },
        "angles_left": {
            "left_knee": {"min": 75, "max": 110}, "right_knee": {"min": 140, "max": 180},
            "left_shoulder": {"min": 150, "max": 180}, "right_shoulder": {"min": 150, "max": 180}
        }
    },
    "ardha_matsyendrasana": {
        "id": "ardha_matsyendrasana", "name": "Ardha Matsyendrasana", "english": "Half Lord of the Fishes",
        "description": "A seated twist that improves spinal mobility and aids digestion.",
        "difficulty": "intermediate", "lateral": True, "hold_seconds": 25,
        "setup_instructions": [
            "Sit on the floor with both legs extended in front of you",
            "Bend your {front_leg} knee and place your {front_leg} foot on the outside of your {back_leg} knee",
            "Keep your {back_leg} leg extended, or bend it and tuck the foot near your {front_leg} hip",
            "On an inhale, sit up tall and lengthen your spine",
            "On an exhale, twist your torso toward your {front_leg} knee",
            "Place your {back_leg} elbow on the outside of your {front_leg} knee",
            "Place your {front_leg} hand on the floor behind you for support",
            "Look over your {front_leg} shoulder to deepen the twist",
            "Keep both sitting bones grounded — don't lift off the floor"
        ],
        "cues": ["Twist toward {front_leg} side", "Spine tall before twisting", "Breathe into the twist"],
        "angles_right": {
            "right_knee": {"min": 30, "max": 80}
        },
        "angles_left": {
            "left_knee": {"min": 30, "max": 80}
        }
    },

    # ── NON-LATERAL ADDITIONAL ──
    "marjaryasana_bitilasana": {
        "id": "marjaryasana_bitilasana", "name": "Marjaryasana-Bitilasana", "english": "Cat-Cow Stretch",
        "description": "A flowing spinal warm-up. Alternating arching and rounding wakes up the whole spine.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 30,
        "setup_instructions": [
            "Come to your hands and knees — tabletop position",
            "Hands under shoulders, knees under hips",
            "COW: On an inhale, drop your belly toward the floor, lift your chest and tailbone",
            "Look up gently — feel the stretch across your abdomen",
            "CAT: On an exhale, round your spine toward the ceiling",
            "Tuck your chin to your chest, pull your belly button in",
            "Flow between Cat and Cow with each breath — inhale Cow, exhale Cat",
            "Move slowly and mindfully, 5 to 8 rounds"
        ],
        "cues": ["Inhale: belly drops, chest lifts", "Exhale: spine rounds, chin tucks", "Flow with breath"],
        "angles": {}
    },
    "utkatasana": {
        "id": "utkatasana", "name": "Utkatasana", "english": "Chair Pose",
        "description": "Like sitting in an invisible chair. Strengthens thighs, calves, and spine.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 15,
        "setup_instructions": [
            "Stand with feet together or hip-width apart",
            "On an inhale, raise both arms straight up overhead",
            "On an exhale, bend BOTH knees and lower your hips as if sitting in a chair",
            "Keep your knees behind your toes — shift weight into your heels",
            "Your thighs angle toward parallel with the floor",
            "Keep your chest lifted and spine long",
            "Arms reaching up, biceps near your ears",
            "Breathe steadily — this is intense but keep breathing"
        ],
        "cues": ["Sit back as if into a chair", "Weight in heels", "Arms strong overhead"],
        "angles": {
            "left_knee": {"min": 100, "max": 140}, "right_knee": {"min": 100, "max": 140},
            "left_shoulder": {"min": 150, "max": 180}, "right_shoulder": {"min": 150, "max": 180}
        }
    },
    "paschimottanasana": {
        "id": "paschimottanasana", "name": "Paschimottanasana", "english": "Seated Forward Fold",
        "description": "A calming seated fold that stretches the entire back body and soothes the nervous system.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 30,
        "setup_instructions": [
            "Sit on the floor with both legs extended straight in front of you",
            "Flex your feet — toes pointing toward the ceiling",
            "On an inhale, sit up tall and raise your arms overhead",
            "On an exhale, hinge forward at the hips — lead with your chest, not your head",
            "Reach for your shins, ankles, or feet — wherever you can comfortably reach",
            "Don't round your back to reach further — keep your spine as long as possible",
            "With each exhale, relax a little deeper into the fold",
            "Close your eyes and breathe here for 5-8 breaths"
        ],
        "cues": ["Fold from hips, not waist", "Reach for shins or feet", "Relax deeper with each breath"],
        "angles": {
            "left_hip": {"min": 20, "max": 70}, "right_hip": {"min": 20, "max": 70},
            "left_knee": {"min": 160, "max": 180}, "right_knee": {"min": 160, "max": 180}
        }
    },
    "savasana": {
        "id": "savasana", "name": "Savasana", "english": "Corpse Pose",
        "description": "The most important pose. Total relaxation — this is where your body integrates all the work.",
        "difficulty": "beginner", "lateral": False, "hold_seconds": 60,
        "setup_instructions": [
            "Lie down on your back",
            "Let your feet fall open to the sides naturally",
            "Place your arms alongside your body, palms facing up",
            "Close your eyes",
            "Let go of any effort — let the floor support you completely",
            "Relax your jaw, your forehead, the space between your eyebrows",
            "Let your breathing become natural — don't control it",
            "Stay here and simply be. This is where your body absorbs all the benefits of your practice"
        ],
        "cues": ["Lie flat, arms and legs relaxed", "Close your eyes", "Let go of all effort"],
        "angles": {}
    }
}


def expand_lateral_pose(pose_data, side):
    """Create a side-specific version of a lateral pose."""
    p = copy.deepcopy(pose_data)
    side_label = "Right" if side == "right" else "Left"
    other = "Left" if side == "right" else "Right"

    p["name"] = f"{p['name']} ({side_label})"
    p["english"] = f"{p['english']} ({side_label} side)"
    p["id"] = f"{p['id']}_{side}"

    # Pick the correct angle set
    p["angles"] = p.get(f"angles_{side}", {})
    p.pop("angles_right", None)
    p.pop("angles_left", None)

    # Replace placeholders in instructions
    replacements = {
        "{front_leg}": side_label.lower(),
        "{back_leg}": other.lower(),
        "{standing_leg}": other.lower(),
        "{lifted_leg}": side_label.lower(),
    }
    for key in ["setup_instructions", "cues"]:
        new_list = []
        for text in p[key]:
            for placeholder, value in replacements.items():
                text = text.replace(placeholder, value)
            new_list.append(text)
        p[key] = new_list

    return p


def build_surya_namaskara(rounds=1):
    """Build a Surya Namaskara sequence with proper left/right alternation."""
    poses = []
    for r in range(rounds):
        # Odd rounds: right leg steps back first. Even rounds: left leg.
        side = "right" if r % 2 == 0 else "left"
        other = "left" if side == "right" else "right"

        # 1. Prayer
        poses.append(copy.deepcopy(POSE_LIBRARY["pranamasana"]))
        # 2. Raised Arms
        poses.append(copy.deepcopy(POSE_LIBRARY["hasta_uttanasana"]))
        # 3. Forward Fold
        poses.append(copy.deepcopy(POSE_LIBRARY["uttanasana"]))
        # 4. Lunge (step back)
        poses.append(expand_lateral_pose(POSE_LIBRARY["ashwa_sanchalanasana"], side))
        # 5. Plank
        poses.append(copy.deepcopy(POSE_LIBRARY["phalakasana"]))
        # 6. Eight-Limbed
        poses.append(copy.deepcopy(POSE_LIBRARY["ashtanga_namaskara"]))
        # 7. Cobra
        poses.append(copy.deepcopy(POSE_LIBRARY["bhujangasana"]))
        # 8. Downward Dog
        poses.append(copy.deepcopy(POSE_LIBRARY["adho_mukha_svanasana"]))
        # 9. Lunge (step forward with same leg)
        poses.append(expand_lateral_pose(POSE_LIBRARY["ashwa_sanchalanasana"], side))
        # 10. Forward Fold
        poses.append(copy.deepcopy(POSE_LIBRARY["uttanasana"]))
        # 11. Raised Arms
        poses.append(copy.deepcopy(POSE_LIBRARY["hasta_uttanasana"]))
        # 12. Prayer
        poses.append(copy.deepcopy(POSE_LIBRARY["pranamasana"]))

    return poses


# ──────────────────────────────────────────────
# PRE-BUILT ROUTINES
# ──────────────────────────────────────────────
ROUTINES = {
    "surya_namaskara": {
        "name": "Surya Namaskara (Sun Salutation A)",
        "description": "The gold standard daily practice. Warms up every major muscle group. Choose 1-6 rounds.",
        "duration": "4-20 min",
        "level": "Beginner",
        "type": "surya_namaskara",
        "default_rounds": 3,
        "max_rounds": 6,
        "pose_count_per_round": 12,
    },
    "daily_15": {
        "name": "Daily 15-Minute Practice",
        "description": "A complete balanced routine: warm-up, sun salutations, standing poses, and cool-down.",
        "duration": "15 min",
        "level": "Beginner",
        "type": "fixed",
        "pose_ids": [
            # Warm-up
            ("marjaryasana_bitilasana", None),
            ("adho_mukha_svanasana", None),
            # Sun Sal marker — will be expanded
            ("__surya_3_rounds__", None),
            # Standing & Balance
            ("vrikshasana", "left"), ("vrikshasana", "right"),
            ("utthita_trikonasana", "left"), ("utthita_trikonasana", "right"),
            ("virabhadrasana2", "left"), ("virabhadrasana2", "right"),
            # Cool Down
            ("paschimottanasana", None),
            ("savasana", None),
        ]
    },
    "balance_strength": {
        "name": "Balance & Strength",
        "description": "Build stability, focus, and leg strength with standing and balance poses.",
        "duration": "10-15 min",
        "level": "Intermediate",
        "type": "fixed",
        "pose_ids": [
            ("pranamasana", None),
            ("vrikshasana", "left"), ("vrikshasana", "right"),
            ("virabhadrasana2", "left"), ("virabhadrasana2", "right"),
            ("utthita_trikonasana", "left"), ("utthita_trikonasana", "right"),
            ("utkatasana", None),
            ("parsvottanasana", "left"), ("parsvottanasana", "right"),
            ("savasana", None),
        ]
    }
}


def build_routine_poses(routine):
    """Convert a routine definition into a flat list of pose dicts."""
    poses = []
    if routine["type"] == "surya_namaskara":
        return build_surya_namaskara(routine.get("default_rounds", 3))

    for item in routine["pose_ids"]:
        pose_id, side = item

        if pose_id == "__surya_3_rounds__":
            poses.extend(build_surya_namaskara(3))
            continue

        base = POSE_LIBRARY.get(pose_id)
        if not base:
            continue

        if side and base.get("lateral"):
            poses.append(expand_lateral_pose(base, side))
        else:
            p = copy.deepcopy(base)
            if not p.get("angles"):
                p["angles"] = p.get("angles_right", p.get("angles_left", {}))
            p.pop("angles_right", None)
            p.pop("angles_left", None)
            poses.append(p)

    return poses


# ──────────────────────────────────────────────
# PRANAYAMA
# ──────────────────────────────────────────────
PRANAYAMA = {
    "bhastrika": {
        "name": "Bhastrika", "sanskrit": "भस्त्रिका", "english": "Bellows Breath",
        "description": "Forceful inhale and exhale through the nose. Energizes the body and clears the mind.",
        "default_rounds": 30, "inhale_seconds": 1, "exhale_seconds": 1,
        "rest_between_sets": 15, "sets": 3,
        "instructions": ["Sit comfortably with spine erect", "Take a deep breath in, then begin rapid breathing", "Inhale and exhale forcefully through the nose", "Belly moves out on inhale, in on exhale", "Keep the rhythm steady and controlled"]
    },
    "kapalabhati": {
        "name": "Kapaalabhaati", "sanskrit": "कपालभाति", "english": "Skull-Shining Breath",
        "description": "Active exhale with passive inhale. Cleanses the respiratory system.",
        "default_rounds": 30, "inhale_seconds": 1.5, "exhale_seconds": 0.5,
        "rest_between_sets": 20, "sets": 3,
        "instructions": ["Sit tall with hands on knees", "Take a deep breath in to begin", "Exhale sharply by contracting your belly", "Let the inhale happen passively", "Focus on the forceful exhale only"]
    },
    "anulom_vilom": {
        "name": "Anulom-Vilom", "sanskrit": "अनुलोम विलोम", "english": "Alternate Nostril Breathing",
        "description": "Calming breath that balances left and right energy channels.",
        "default_rounds": 10, "inhale_seconds": 4, "exhale_seconds": 4, "hold_seconds": 2,
        "rest_between_sets": 10, "sets": 3,
        "instructions": ["Sit comfortably, left hand on left knee", "Right thumb closes right nostril", "Inhale slowly through left nostril", "Close left nostril with ring finger, open right", "Exhale slowly through right nostril", "Inhale through right, then switch and exhale left"]
    }
}


# ──────────────────────────────────────────────
# ROUTES
# ──────────────────────────────────────────────
@app.route("/")
def index():
    # Count poses available for custom builder (including both sides of lateral)
    custom_count = 0
    for p in POSE_LIBRARY.values():
        custom_count += 2 if p.get("lateral") else 1
    return render_template("index.html", routines=ROUTINES, pranayama=PRANAYAMA,
                           pose_library=POSE_LIBRARY, custom_pose_count=custom_count)


@app.route("/build")
def build_routine():
    return render_template("build.html", pose_library=POSE_LIBRARY)


@app.route("/practice/surya_namaskara")
def practice_surya():
    rounds = request.args.get("rounds", 3, type=int)
    rounds = max(1, min(rounds, 6))
    poses = build_surya_namaskara(rounds)
    label = f"Surya Namaskara · {rounds} Round{'s' if rounds != 1 else ''}"
    return render_template("practice.html", routine_name=label, poses=poses, routine_id="surya_namaskara")


@app.route("/practice/<routine_id>")
def practice_preset(routine_id):
    routine = ROUTINES.get(routine_id)
    if not routine:
        return "Routine not found", 404
    if routine["type"] == "surya_namaskara":
        return practice_surya()
    poses = build_routine_poses(routine)
    return render_template("practice.html", routine_name=routine["name"], poses=poses, routine_id=routine_id)


@app.route("/practice/custom", methods=["POST"])
def practice_custom():
    """Handle custom routine form. Expects 'poses' values like 'vrikshasana_left', 'pranamasana'."""
    pose_ids = request.form.getlist("poses")
    if not pose_ids:
        return "No poses selected", 400

    poses = []
    for pid in pose_ids:
        # Check if it's a lateral variant like "vrikshasana_left"
        for side in ["_left", "_right"]:
            if pid.endswith(side):
                base_id = pid[:-len(side)]
                base = POSE_LIBRARY.get(base_id)
                if base and base.get("lateral"):
                    poses.append(expand_lateral_pose(base, side[1:]))
                break
        else:
            base = POSE_LIBRARY.get(pid)
            if base:
                p = copy.deepcopy(base)
                if not p.get("angles"):
                    p["angles"] = p.get("angles_right", p.get("angles_left", {}))
                p.pop("angles_right", None)
                p.pop("angles_left", None)
                poses.append(p)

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
        return jsonify({"error": "No data"}), 400
    rec = {
        "id": str(uuid.uuid4()), "timestamp": datetime.now().isoformat(),
        "type": data.get("type", "yoga"), "routine_name": data.get("routine_name", ""),
        "duration_seconds": data.get("duration_seconds", 0),
        "poses_completed": data.get("poses_completed", 0),
        "total_poses": data.get("total_poses", 0),
        "average_accuracy": data.get("average_accuracy", 0),
        "pose_scores": data.get("pose_scores", []),
        "rounds_completed": data.get("rounds_completed", 0),
    }
    if "sessions" not in session:
        session["sessions"] = []
    session["sessions"].append(rec)
    session.modified = True
    return jsonify({"status": "saved", "session": rec})


@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    return jsonify(session.get("sessions", []))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=True, host="0.0.0.0", port=port)
