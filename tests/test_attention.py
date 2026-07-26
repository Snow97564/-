import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "app.py"

spec = importlib.util.spec_from_file_location("app", MODULE_PATH)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_attention_score_ranks_focus_higher_when_centered_and_open_eyes():
    centered = {
        "face_center": 0.5,
        "eye_center": 0.5,
        "eye_openness": 0.9,
        "head_tilt": 0.0,
    }
    distracted = {
        "face_center": 0.2,
        "eye_center": 0.8,
        "eye_openness": 0.25,
        "head_tilt": 0.4,
    }

    focused_score = app.compute_attention_score(centered)
    distracted_score = app.compute_attention_score(distracted)

    assert focused_score > distracted_score
    assert focused_score >= 0.7
    assert distracted_score <= 0.4


def test_frame_analysis_returns_feature_map_with_expected_keys():
    class FakeFrame:
        shape = (120, 160, 3)

        def __getitem__(self, index):
            return [0, 0, 0]

    frame = FakeFrame()
    features = app.estimate_attention_features_from_frame(frame)

    assert set(features.keys()) >= {"face_center", "eye_center", "eye_openness", "head_tilt", "gaze_drift"}
    assert 0.0 <= features["face_center"] <= 1.0
    assert 0.0 <= features["eye_center"] <= 1.0


def test_warning_threshold_triggers_at_score_below_0_65():
    result = app.assess_attention({
        "face_center": 0.2,
        "eye_center": 0.8,
        "eye_openness": 0.3,
        "head_tilt": 0.4,
    })

    assert result["level"] == "warning"
    assert result["score"] < 0.65


def test_gaze_direction_detects_corner_positions():
    left_upper = app.assess_attention({
        "face_center": 0.3,
        "eye_center": 0.2,
        "eye_openness": 0.8,
        "head_tilt": 0.0,
    })
    right_lower = app.assess_attention({
        "face_center": 0.7,
        "eye_center": 0.8,
        "eye_openness": 0.8,
        "head_tilt": 0.0,
    })

    assert left_upper["gaze_direction"] == "left_upper"
    assert right_lower["gaze_direction"] == "right_lower"
