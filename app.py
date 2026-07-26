import base64
from typing import Any, Dict, Optional

try:
    import cv2  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    cv2 = None

try:
    import mediapipe as mp  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    mp = None

try:
    import numpy as np  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    np = None


_FACE_MESH = None


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _estimate_features_with_heuristics(frame) -> Dict[str, float]:
    height = getattr(frame, "shape", (0, 0, 0))[0]
    width = getattr(frame, "shape", (0, 0, 0))[1]

    if height == 0 or width == 0:
        return {
            "face_center": 0.5,
            "eye_center": 0.5,
            "eye_openness": 0.5,
            "head_tilt": 0.0,
        }

    skin_x_sum = 0.0
    skin_y_sum = 0.0
    skin_count = 0
    upper_brightness = 0.0
    upper_pixels = 0
    center_brightness = 0.0
    center_pixels = 0

    for y in range(0, height, 4):
        for x in range(0, width, 4):
            pixel = frame[y, x]
            if len(pixel) < 3:
                continue
            r, g, b = pixel[0], pixel[1], pixel[2]
            brightness = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

            if r > 80 and g > 45 and b < 140 and abs(r - g) > 10:
                skin_x_sum += x / width
                skin_y_sum += y / height
                skin_count += 1

            if y < height * 0.35 and x > width * 0.3 and x < width * 0.7:
                upper_brightness += brightness
                upper_pixels += 1

            if x > width * 0.3 and x < width * 0.7 and y > height * 0.3 and y < height * 0.7:
                center_brightness += brightness
                center_pixels += 1

    if skin_count:
        face_center = _clamp(skin_x_sum / skin_count, 0.0, 1.0)
        face_vertical = _clamp(skin_y_sum / skin_count, 0.0, 1.0)
    else:
        face_center = 0.5
        face_vertical = 0.5

    upper_brightness_avg = upper_brightness / upper_pixels if upper_pixels else 0.5
    center_brightness_avg = center_brightness / center_pixels if center_pixels else 0.5
    eye_openness = _clamp(1.0 - (upper_brightness_avg * 0.85) + (center_brightness_avg * 0.05), 0.05, 0.95)
    head_tilt = _clamp((face_vertical - 0.5) * 0.8, -1.0, 1.0)

    return {
        "face_center": face_center,
        "eye_center": face_center,
        "eye_openness": eye_openness,
        "head_tilt": head_tilt,
        "gaze_drift": abs(face_center - 0.5),
    }


def infer_heatmap_region(features: Dict[str, Any]) -> str:
    eye_center = float(features.get("eye_center", 0.5))
    face_center = float(features.get("face_center", 0.5))
    gaze_x = eye_center
    gaze_y = 0.5 + (face_center - 0.5) * 0.2

    if abs(gaze_x - 0.5) < 0.12 and abs(gaze_y - 0.5) < 0.12:
        return "center"

    x_bucket = "left" if gaze_x < 0.35 else "center" if gaze_x < 0.65 else "right"
    y_bucket = "upper" if gaze_y < 0.5 else "lower" if gaze_y > 0.5 else "center"

    if x_bucket == "left" and y_bucket == "upper":
        return "left_upper"
    if x_bucket == "center" and y_bucket == "upper":
        return "center_upper"
    if x_bucket == "right" and y_bucket == "upper":
        return "right_upper"
    if x_bucket == "left" and y_bucket == "center":
        return "left_center"
    if x_bucket == "center" and y_bucket == "center":
        return "center"
    if x_bucket == "right" and y_bucket == "center":
        return "right_center"
    if x_bucket == "left" and y_bucket == "lower":
        return "left_lower"
    if x_bucket == "center" and y_bucket == "lower":
        return "center_lower"
    if x_bucket == "right" and y_bucket == "lower":
        return "right_lower"
    return "center"


def _infer_gaze_direction(features: Dict[str, Any]) -> str:
    return infer_heatmap_region(features)


def compute_attention_score(features: Dict[str, Any]) -> float:
    face_center = float(features.get("face_center", 0.5))
    eye_center = float(features.get("eye_center", 0.5))
    eye_openness = float(features.get("eye_openness", 0.5))
    head_tilt = float(features.get("head_tilt", 0.0))
    gaze_drift = float(features.get("gaze_drift", abs(eye_center - 0.5)))
    gaze_direction = _infer_gaze_direction(features)

    face_alignment = 1 - abs(face_center - 0.5) * 2
    eye_alignment = 1 - abs(eye_center - 0.5) * 2
    openness_score = max(0.0, min(1.0, eye_openness))
    tilt_penalty = max(0.0, 1 - abs(head_tilt))
    gaze_penalty = max(0.0, 1 - gaze_drift * 2)
    direction_penalty = 0.0 if gaze_direction == "center" else 0.15

    score = (
        face_alignment * 0.2
        + eye_alignment * 0.3
        + openness_score * 0.25
        + tilt_penalty * 0.1
        + gaze_penalty * 0.1
        - direction_penalty
    )
    return round(_clamp(score, 0.0, 1.0), 3)


def _get_face_mesh():
    global _FACE_MESH
    if _FACE_MESH is None and mp is not None:
        try:
            _FACE_MESH = mp.solutions.face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
        except Exception:  # pragma: no cover - runtime dependency issue
            _FACE_MESH = None
    return _FACE_MESH


def _coerce_frame(frame: Any):
    if frame is None:
        return None
    if cv2 is None or np is None:
        return None
    try:
        array = np.asarray(frame)
    except Exception:
        return None
    if array.ndim == 2:
        return cv2.cvtColor(array, cv2.COLOR_GRAY2BGR)
    if array.ndim == 3 and array.shape[2] >= 3:
        return array
    return None


def extract_landmark_features(frame: Any) -> Dict[str, float]:
    frame_array = _coerce_frame(frame)
    if frame_array is None or cv2 is None or np is None or mp is None:
        return _estimate_features_with_heuristics(frame)

    rgb_frame = cv2.cvtColor(frame_array, cv2.COLOR_BGR2RGB)
    face_mesh = _get_face_mesh()
    if face_mesh is None:
        return _estimate_features_with_heuristics(frame_array)

    results = face_mesh.process(rgb_frame)
    if not results or not results.multi_face_landmarks:
        return _estimate_features_with_heuristics(frame_array)

    landmarks = results.multi_face_landmarks[0].landmark
    points = np.array([[lm.x, lm.y] for lm in landmarks], dtype=np.float32)
    face_center = np.mean(points, axis=0)

    left_eye = np.array([[landmarks[i].x, landmarks[i].y] for i in [33, 160, 158, 133, 153, 144]], dtype=np.float32)
    right_eye = np.array([[landmarks[i].x, landmarks[i].y] for i in [263, 387, 385, 362, 374, 380]], dtype=np.float32)
    left_center = np.mean(left_eye, axis=0)
    right_center = np.mean(right_eye, axis=0)
    eye_center = (left_center + right_center) / 2.0

    left_upper = np.array([landmarks[159].x, landmarks[159].y], dtype=np.float32)
    left_lower = np.array([landmarks[145].x, landmarks[145].y], dtype=np.float32)
    right_upper = np.array([landmarks[386].x, landmarks[386].y], dtype=np.float32)
    right_lower = np.array([landmarks[374].x, landmarks[374].y], dtype=np.float32)
    eye_gap = (np.linalg.norm(left_upper - left_lower) + np.linalg.norm(right_upper - right_lower)) / 2.0
    eye_openness = _clamp(1.0 - np.clip(eye_gap * 4.0, 0.0, 0.95), 0.05, 0.95)

    face_center_x = _clamp(float(face_center[0]), 0.0, 1.0)
    eye_center_x = _clamp(float(eye_center[0]), 0.0, 1.0)
    face_vertical = _clamp(float(face_center[1]), 0.0, 1.0)
    head_tilt = _clamp((face_vertical - 0.5) * 0.8 + (left_center[1] - right_center[1]) * 0.6, -1.0, 1.0)

    return {
        "face_center": face_center_x,
        "eye_center": eye_center_x,
        "eye_openness": float(eye_openness),
        "head_tilt": float(head_tilt),
        "gaze_drift": abs(eye_center_x - 0.5),
        "gaze_direction": _infer_gaze_direction({
            "face_center": face_center_x,
            "eye_center": eye_center_x,
            "eye_openness": float(eye_openness),
            "head_tilt": float(head_tilt),
            "gaze_drift": abs(eye_center_x - 0.5),
        }),
        "heatmap_region": infer_heatmap_region({
            "face_center": face_center_x,
            "eye_center": eye_center_x,
            "eye_openness": float(eye_openness),
            "head_tilt": float(head_tilt),
            "gaze_drift": abs(eye_center_x - 0.5),
        }),
    }


def estimate_attention_features_from_frame(frame: Any) -> Dict[str, float]:
    return extract_landmark_features(frame)


def decode_frame_payload(payload: Optional[Dict[str, Any]]) -> Optional[Any]:
    if not payload:
        return None
    image_value = payload.get("image") or payload.get("frame") or payload.get("data")
    if not image_value:
        return None
    if isinstance(image_value, str):
        header, _, encoded = image_value.partition(",")
        if not encoded:
            encoded = image_value
        if ";base64" in header:
            encoded = encoded.encode("utf-8")
            try:
                raw = base64.b64decode(encoded)
            except Exception:
                return None
            if cv2 is None or np is None:
                return None
            array = np.frombuffer(raw, dtype=np.uint8)
            return cv2.imdecode(array, cv2.IMREAD_COLOR)
        return None
    return None


def analyze_frame_payload(payload: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    frame = decode_frame_payload(payload)
    if frame is not None:
        features = estimate_attention_features_from_frame(frame)
    else:
        # 后端无法解码图像（缺少 opencv/numpy）时，直接使用前端已计算的数值特征，
        # 否则分数会恒为默认值、无法跟随真实注意力变化。
        features = {
            "face_center": float(payload.get("face_center", 0.5)),
            "eye_center": float(payload.get("eye_center", 0.5)),
            "eye_openness": float(payload.get("eye_openness", 0.5)),
            "head_tilt": float(payload.get("head_tilt", 0.0)),
        }
    if not features:
        features = {
            "face_center": 0.5,
            "eye_center": 0.5,
            "eye_openness": 0.5,
            "head_tilt": 0.0,
            "gaze_drift": 0.0,
        }
    return assess_attention(features)


def assess_attention(features: Dict[str, Any]) -> Dict[str, Any]:
    if isinstance(features, dict) and any(key in features for key in ("image", "frame", "data")):
        return analyze_frame_payload(features)

    score = compute_attention_score(features)
    if score < 0.65:
        level = "warning"
        message = "注意力偏离，建议提醒使用者重新聚焦。"
    elif score < 0.8:
        level = "watch"
        message = "注意力有轻微波动，建议稍作调整。"
    else:
        level = "focus"
        message = "注意力状态良好，继续保持。"

    return {
        "score": score,
        "level": level,
        "message": message,
        "gaze_direction": _infer_gaze_direction(features),
        "heatmap_region": infer_heatmap_region(features),
    }


if __name__ == "__main__":
    import argparse
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
    import os

    parser = argparse.ArgumentParser(description="Attention monitoring demo")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    os.chdir(os.path.dirname(__file__))
    server = ThreadingHTTPServer((args.host, args.port), SimpleHTTPRequestHandler)
    print(f"Serving at http://{args.host}:{args.port}")
    server.serve_forever()
