"""
Praan AI — Voice Audio Generator
Generates ALL voice coaching audio using Microsoft Aria Neural voice.

Setup:  pip install edge-tts
Usage:  python generate_voices.py
Output: static/audio/*.mp3
"""

import asyncio
import os
import edge_tts

VOICE = "en-US-AriaNeural"
OUTPUT_DIR = "static/audio"

VOICE_LINES = {
    # ── Calibration ──
    "calib_intro": "I can see you. Stand so I can see your full body, head to feet.",
    "calib_step_back": "Step back a few steps. You're too close.",
    "calib_step_closer": "Step a bit closer to the camera.",
    "calib_cant_see_feet": "Step back. I can't see your feet.",
    "calib_cant_see_head": "Step back. I can't see your head.",
    "calib_cant_see_feet_and_head": "Step back. I can't see your feet and head.",
    "calib_cant_see_body": "Step back so I can see your full body.",
    "calib_hold_still": "Almost there. Hold still for a moment.",
    "calib_ready": "Perfect position! Let's begin now.",

    # ── Session flow ──
    "get_into_position": "Get into position.",
    "countdown_3": "3",
    "countdown_2": "2",
    "countdown_1": "1",
    "well_done_next": "Well done! Next pose.",
    "session_complete": "Session complete. Namaste.",
    "step_back_full_body": "Step back so I can see your full body.",

    # ── Hold countdown ("Great! Hold for X seconds") ──
    "hold_1": "Great! Hold for 1 second.",
    "hold_2": "Great! Hold for 2 seconds.",
    "hold_3": "Great! Hold for 3 seconds.",
    "hold_4": "Great! Hold for 4 seconds.",
    "hold_5": "Great! Hold for 5 seconds.",
    "hold_6": "Great! Hold for 6 seconds.",
    "hold_7": "Great! Hold for 7 seconds.",
    "hold_8": "Great! Hold for 8 seconds.",
    "hold_9": "Great! Hold for 9 seconds.",
    "hold_10": "Great! Hold for 10 seconds.",
    "hold_11": "Great! Hold for 11 seconds.",
    "hold_12": "Great! Hold for 12 seconds.",
    "hold_13": "Great! Hold for 13 seconds.",
    "hold_14": "Great! Hold for 14 seconds.",
    "hold_15": "Great! Hold for 15 seconds.",
    "hold_20": "Great! Hold for 20 seconds.",
    "hold_25": "Great! Hold for 25 seconds.",
    "hold_30": "Great! Hold for 30 seconds.",
    "hold_60": "Great! Hold for 60 seconds.",

    # ── Corrections ──
    "bend_left_knee": "Bend your left knee more.",
    "bend_right_knee": "Bend your right knee more.",
    "straighten_left_knee": "Straighten your left knee a bit.",
    "straighten_right_knee": "Straighten your right knee a bit.",
    "raise_left_arm": "Raise your left arm higher.",
    "raise_right_arm": "Raise your right arm higher.",
    "lower_left_arm": "Lower your left arm slightly.",
    "lower_right_arm": "Lower your right arm slightly.",
    "bend_left_arm": "Bend your left arm more.",
    "bend_right_arm": "Bend your right arm more.",
    "extend_left_arm": "Extend your left arm straighter.",
    "extend_right_arm": "Extend your right arm straighter.",
    "bend_left_hip": "Bend more at your left hip.",
    "bend_right_hip": "Bend more at your right hip.",
    "open_left_hip": "Open your left hip more.",
    "open_right_hip": "Open your right hip more.",

    # ── Asana names (spoken before each pose) ──
    "pose_prayer_pose": "Prayer Pose.",
    "pose_raised_arms_pose": "Raised Arms Pose.",
    "pose_standing_forward_fold": "Standing Forward Fold.",
    "pose_lunge_pose_right_side": "Lunge Pose, right side.",
    "pose_lunge_pose_left_side": "Lunge Pose, left side.",
    "pose_plank_pose": "Plank Pose.",
    "pose_eight_limbed_pose": "Eight-Limbed Pose.",
    "pose_cobra_pose": "Cobra Pose.",
    "pose_downward_facing_dog": "Downward-Facing Dog.",
    "pose_tree_pose_right_side": "Tree Pose, right side.",
    "pose_tree_pose_left_side": "Tree Pose, left side.",
    "pose_extended_triangle_pose_right_side": "Extended Triangle Pose, right side.",
    "pose_extended_triangle_pose_left_side": "Extended Triangle Pose, left side.",
    "pose_warrior_ii_right_side": "Warrior Two, right side.",
    "pose_warrior_ii_left_side": "Warrior Two, left side.",
    "pose_pyramid_pose_right_side": "Pyramid Pose, right side.",
    "pose_pyramid_pose_left_side": "Pyramid Pose, left side.",
    "pose_low_lunge_right_side": "Low Lunge, right side.",
    "pose_low_lunge_left_side": "Low Lunge, left side.",
    "pose_half_lord_of_the_fishes_right_side": "Half Lord of the Fishes, right side.",
    "pose_half_lord_of_the_fishes_left_side": "Half Lord of the Fishes, left side.",
    "pose_cat_cow_stretch": "Cat-Cow Stretch.",
    "pose_chair_pose": "Chair Pose.",
    "pose_seated_forward_fold": "Seated Forward Fold.",
    "pose_corpse_pose": "Corpse Pose.",

    # ── Cues (read during instruction phase) ──
    "cue_feet_together_palms_at_heart": "Feet together, palms at heart.",
    "cue_spine_tall_shoulders_relaxed": "Spine tall, shoulders relaxed.",
    "cue_breathe_deeply": "Breathe deeply.",
    "cue_arms_high_overhead": "Arms high overhead.",
    "cue_gentle_arch_back": "Gentle arch back.",
    "cue_gaze_up": "Gaze up.",
    "cue_fold_from_the_hips": "Fold from the hips.",
    "cue_head_hangs_heavy": "Head hangs heavy.",
    "cue_bend_knees_if_needed": "Bend knees if needed.",
    "cue_back_leg_knee_down": "Back leg, knee down.",
    "cue_front_knee_over_ankle": "Front knee over ankle at 90 degrees.",
    "cue_hips_pressing_forward": "Hips pressing forward.",
    "cue_left_leg_back_knee_down": "Left leg back, knee down.",
    "cue_right_knee_over_ankle": "Right knee over ankle at 90 degrees.",
    "cue_right_leg_back_knee_down": "Right leg back, knee down.",
    "cue_left_knee_over_ankle": "Left knee over ankle at 90 degrees.",
    "cue_straight_line_head_to_heels": "Straight line from head to heels.",
    "cue_core_engaged": "Core engaged.",
    "cue_hands_under_shoulders": "Hands under shoulders.",
    "cue_knees_chest_chin_down": "Knees, chest, chin down.",
    "cue_hips_stay_lifted": "Hips stay lifted.",
    "cue_elbows_close_to_body": "Elbows close to body.",
    "cue_lift_chest_gently": "Lift chest gently.",
    "cue_shoulders_back_and_down": "Shoulders back and down.",
    "cue_dont_crunch_lower_back": "Don't crunch lower back.",
    "cue_inverted_v_shape": "Inverted V shape.",
    "cue_hips_high_heels_reaching_down": "Hips high, heels reaching down.",
    "cue_head_hangs_relaxed": "Head hangs relaxed.",
    "cue_root_through_standing_foot": "Root through standing foot.",
    "cue_foot_on_thigh_or_calf": "Foot on thigh or calf, never knee.",
    "cue_steady_gaze_forward": "Steady gaze forward.",
    "cue_root_through_left_foot": "Root through left foot.",
    "cue_root_through_right_foot": "Root through right foot.",
    "cue_wide_stance_foot_turned_out": "Wide stance, foot turned out.",
    "cue_side_stretch_hand_on_shin": "Side stretch, hand on shin.",
    "cue_top_arm_to_ceiling": "Top arm to ceiling.",
    "cue_wide_stance_front_knee_bent": "Wide stance, front knee bent 90 degrees.",
    "cue_arms_at_shoulder_height": "Arms at shoulder height.",
    "cue_gaze_over_front_hand": "Gaze over front hand.",
    "cue_front_leg_forward_hips_squared": "Front leg forward, hips squared.",
    "cue_fold_over_front_leg": "Fold over front leg.",
    "cue_both_legs_straight": "Both legs straight.",
    "cue_back_knee_down_front_at_90": "Back knee down, front knee at 90 degrees.",
    "cue_arms_overhead_chest_lifted": "Arms overhead, chest lifted.",
    "cue_twist_toward_front_side": "Twist toward front side.",
    "cue_spine_tall_before_twisting": "Spine tall before twisting.",
    "cue_breathe_into_the_twist": "Breathe into the twist.",
    "cue_inhale_belly_drops": "Inhale: belly drops, chest lifts.",
    "cue_exhale_spine_rounds": "Exhale: spine rounds, chin tucks.",
    "cue_flow_with_breath": "Flow with breath.",
    "cue_sit_back_as_if_into_chair": "Sit back as if into a chair.",
    "cue_weight_in_heels": "Weight in heels.",
    "cue_arms_strong_overhead": "Arms strong overhead.",
    "cue_fold_from_hips_reach": "Fold from hips, reach for feet.",
    "cue_relax_deeper_each_breath": "Relax deeper with each breath.",
    "cue_lie_flat_relax": "Lie flat, arms and legs relaxed.",
    "cue_close_your_eyes": "Close your eyes.",
    "cue_let_go_of_all_effort": "Let go of all effort.",

    # ── Pranayama ──
    "breath_in": "In.",
    "breath_out": "Out.",
    "breath_hold": "Hold.",
    "set_begin": "Begin.",
    "set_complete_rest": "Set complete. Rest.",
    "pranayama_complete": "Practice complete. Well done. Namaste.",
}


async def generate_all():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    total = len(VOICE_LINES)

    for i, (key, text) in enumerate(VOICE_LINES.items(), 1):
        filepath = os.path.join(OUTPUT_DIR, f"{key}.mp3")

        if os.path.exists(filepath):
            print(f"  [{i}/{total}] Skipping {key} (exists)")
            continue

        print(f"  [{i}/{total}] Generating {key}: \"{text[:60]}\"")
        communicate = edge_tts.Communicate(text, VOICE, rate="-5%", pitch="+0Hz")
        await communicate.save(filepath)

    print(f"\n✅ Done! {total} voice lines in {OUTPUT_DIR}/")


if __name__ == "__main__":
    asyncio.run(generate_all())
