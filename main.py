import cv2
import numpy as np

def _make_demo_frame(t: int, w: int = 640, h: int = 480) -> np.ndarray:
    """Physics simulation scene: pendulum bob, drifting agents, tilted page, and walking silhouette."""
    bg = np.full((h, w, 3), (26, 22, 18), dtype=np.uint8)
    # Subtle perspective room backdrop
    horizon = int(h * 0.66)
    cv2.rectangle(bg, (0, 0), (w, horizon), (42, 36, 30), -1)
    for j in range(-5, 6):
        cv2.line(bg, (w // 2 + j * 28, horizon), (w // 2 + j * 140, h), (58, 52, 46), 1)
    # Floating tilted document card
    doc_angle = np.sin(t * 0.04) * 0.22
    dw, dh = 96, 126
    cx_d, cy_d = int(w * 0.22), int(h * 0.34)
    c, s = np.cos(doc_angle), np.sin(doc_angle)
    pts = np.array([
        [cx_d + (-dw * c + dh * s) * 0.5, cy_d + (-dw * s - dh * c) * 0.5],
        [cx_d + (dw * c + dh * s) * 0.5, cy_d + (dw * s - dh * c) * 0.5],
        [cx_d + (dw * c - dh * s) * 0.5, cy_d + (dw * s + dh * c) * 0.5],
        [cx_d + (-dw * c - dh * s) * 0.5, cy_d + (-dw * s + dh * c) * 0.5],
    ], dtype=np.int32)
    cv2.fillConvexPoly(bg, pts, (238, 241, 246))
    # Swinging gravity pendulum bob
    piv = (int(w * 0.72), int(h * 0.12))
    theta = np.sin(t * 0.11) * 0.68
    arm = int(h * 0.42)
    bob = (int(piv[0] + np.sin(theta) * arm), int(piv[1] + np.cos(theta) * arm))
    cv2.line(bg, piv, bob, (180, 185, 195), 2, cv2.LINE_AA)
    cv2.circle(bg, bob, 24, (20, 200, 240), -1)
    cv2.circle(bg, (bob[0] - 6, bob[1] - 6), 8, (180, 250, 255), -1)
    # Drifting autonomous circular agents
    for i in range(4):
        ax = int((t * (4 + i * 1.5) + i * 165) % w)
        ay = int(h * (0.24 + 0.18 * i) + np.sin(t * 0.08 + i) * 28)
        col = [(230, 190, 60), (90, 210, 90), (220, 90, 210), (190, 195, 205)][i]
        cv2.circle(bg, (ax, ay), 16 + i * 4, col, -1)
    # Articulated walking figure silhouette
    fx = int(w * 0.5 + np.sin(t * 0.06) * (w * 0.24))
    fy = int(h * 0.88 - abs(np.sin(t * 0.18)) * 8)
    leg = int(np.sin(t * 0.18) * 22)
    cv2.line(bg, (fx - 10, fy - 76), (fx - 12 - leg, fy), (55, 65, 80), 14, cv2.LINE_AA)
    cv2.line(bg, (fx + 10, fy - 76), (fx + 12 + leg, fy), (55, 65, 80), 14, cv2.LINE_AA)
    cv2.rectangle(bg, (fx - 26, fy - 156), (fx + 26, fy - 74), (210, 215, 222), -1)
    cv2.circle(bg, (fx, fy - 184), 24, (150, 190, 230), -1)
    return bg


def _open_source(args):
    import os
    if args.demo:
        return None, None
    if args.input:
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input path not found: {args.input}")
        img = cv2.imread(args.input)
        if img is not None:
            return None, img
        cap = cv2.VideoCapture(args.input)
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video input: {args.input}")
        return cap, None
    cap = cv2.VideoCapture(args.camera)
    return cap, None


def _run_loop(args, title: str, process_fn, key_fn=None):
    cap, static_img = _open_source(args)
    frame_idx = 0
    last_out = None
    is_full = bool(getattr(args, "fullscreen", False))
    if not args.headless:
        cv2.namedWindow(title, cv2.WINDOW_NORMAL)
        if is_full:
            cv2.setWindowProperty(title, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    try:
        while True:
            if static_img is not None:
                frame = static_img.copy()
            elif cap is not None and cap.isOpened():
                ok, frame = cap.read()
                if not ok:
                    break
            else:
                frame = _make_demo_frame(frame_idx)

            out = process_fn(frame, frame_idx)
            last_out = out
            frame_idx += 1

            if args.save_frame and frame_idx >= args.max_frames:
                cv2.imwrite(args.save_frame, out)
                break
            if args.max_frames and frame_idx >= args.max_frames:
                break
            if not args.headless:
                cv2.imshow(title, out)
                key = cv2.waitKey(1 if static_img is None else 30) & 0xFF
                if key in (ord("q"), 27):
                    break
                if key == ord("f"):
                    is_full = not is_full
                    cv2.setWindowProperty(
                        title,
                        cv2.WND_PROP_FULLSCREEN,
                        cv2.WINDOW_FULLSCREEN if is_full else cv2.WINDOW_NORMAL,
                    )
                if key == ord("s"):
                    cv2.imwrite(f"{title.lower().replace(' ', '_')}_{frame_idx}.png", out)
                if key_fn is not None:
                    key_fn(key)
    finally:
        if cap is not None:
            cap.release()
        if not args.headless:
            cv2.destroyAllWindows()
    if args.save_frame and last_out is not None and frame_idx < args.max_frames:
        cv2.imwrite(args.save_frame, last_out)


def _base_parser(desc: str):
    import argparse
    p = argparse.ArgumentParser(description=desc)
    p.add_argument("--camera", type=int, default=0, help="Webcam index")
    p.add_argument("--input", type=str, default=None, help="Path to image or video")
    p.add_argument("--demo", "--sim", dest="demo", action="store_true", help="Run built-in physics simulation feed")
    p.add_argument("--headless", action="store_true", help="Disable GUI window")
    p.add_argument("--max-frames", type=int, default=0, help="Stop after N frames (0=unlimited)")
    p.add_argument("--save-frame", type=str, default=None, help="Save final frame to PNG")
    p.add_argument("--fullscreen", action="store_true", help="Open display window in fullscreen")
    return p


NOTES = ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]

def main():
    args = _base_parser("Virtual optical air piano").parse_args()
    state = {"prev": None, "last_note": "--"}

    def process(frame, idx):
        h, w = frame.shape[:2]
        gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (7, 7), 0)
        diff = np.zeros_like(gray)
        if state["prev"] is not None and state["prev"].shape == gray.shape:
            diff = cv2.absdiff(state["prev"], gray)
        state["prev"] = gray
        out = frame.copy()
        kw = w // len(NOTES)
        for i, note in enumerate(NOTES):
            x0, x1 = i * kw + 2, (i + 1) * kw - 2
            active = float(np.mean(diff[10:120, x0:x1])) > 12.0
            if active:
                state["last_note"] = note
            overlay = out.copy()
            cv2.rectangle(overlay, (x0, 10), (x1, 120), (0, 255, 255) if active else (245, 245, 245), -1)
            out = cv2.addWeighted(overlay, 0.72 if active else 0.42, out, 0.28 if active else 0.58, 0)
            cv2.rectangle(out, (x0, 10), (x1, 120), (30, 30, 30), 2)
            cv2.putText(out, note, (x0 + 14, 98), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (20, 20, 20), 2)
        cv2.putText(out, f"LAST NOTE: {state['last_note']}", (14, h - 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
        return out

    _run_loop(args, "CV Virtual Air Piano", process)

if __name__ == "__main__":
    main()
