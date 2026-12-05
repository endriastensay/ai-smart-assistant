import ctypes
import math
import time
import cv2
import mss
import numpy as np

SHOW_DEBUG = True

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def get_mouse_pos():
    pt = POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y


PUL = ctypes.POINTER(ctypes.c_ulong)


class MouseInput(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class Input_I(ctypes.Union):
    _fields_ = [("mi", MouseInput)]


class Input(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong), ("ii", Input_I)]


def fast_click(x, y):
    screen_w = ctypes.windll.user32.GetSystemMetrics(0)
    screen_h = ctypes.windll.user32.GetSystemMetrics(1)
    nx = int(x * 65535 / screen_w)
    ny = int(y * 65535 / screen_h)

    extra = ctypes.c_ulong(0)
    ii_move = Input_I(
        mi=MouseInput(nx, ny, 0, 0x0001 | 0x8000, 0, ctypes.pointer(extra))
    )
    ii_down = Input_I(mi=MouseInput(0, 0, 0, 0x0002, 0, ctypes.pointer(extra)))
    ii_up = Input_I(mi=MouseInput(0, 0, 0, 0x0004, 0, ctypes.pointer(extra)))

    ctypes.windll.user32.SendInput(
        1, ctypes.byref(Input(0, ii_move)), ctypes.sizeof(Input)
    )
    ctypes.windll.user32.SendInput(
        1, ctypes.byref(Input(0, ii_down)), ctypes.sizeof(Input)
    )
    time.sleep(0.005)
    ctypes.windll.user32.SendInput(
        1, ctypes.byref(Input(0, ii_up)), ctypes.sizeof(Input)
    )


def get_angle(x, y, cx, cy):
    return math.degrees(math.atan2(y - cy, x - cx)) % 360


def angle_diff(a, b):
    return (b - a + 180) % 360 - 180


def calibrate_with_mouse():
    print("\n=== STEP 1: POINT AT ISLAND CENTER ===")
    print("Move your mouse arrow to the MIDDLE of the round island in Corsairs.")
    for i in range(4, 0, -1):
        print(f"Capturing island center in {i}...")
        time.sleep(1)
    island_x, island_y = get_mouse_pos()
    print(f"Locked island center at: ({island_x}, {island_y})")

    print("\n=== STEP 2: POINT AT YELLOW BUTTON ===")
    print("Move your mouse arrow onto the YELLOW BUTTON at the bottom.")
    for i in range(4, 0, -1):
        print(f"Capturing yellow button in {i}...")
        time.sleep(1)
    btn_x, btn_y = get_mouse_pos()
    print(f"Locked yellow button at: ({btn_x}, {btn_y})")

    dist_to_btn = max(120, btn_y - island_y)
    radius = int(dist_to_btn * 0.44)
    half_box = int(radius * 1.65)

    game_area = {
        "top": max(0, island_y - half_box),
        "left": max(0, island_x - half_box),
        "width": half_box * 2,
        "height": half_box * 2,
    }
    cx = island_x - game_area["left"]
    cy = island_y - game_area["top"]

    return game_area, cx, cy, radius, btn_x, btn_y


def evaluate_path_risk(ship_angle, direction, ang_vel_dps, hazards, radius):
    max_risk = 0.0
    for step in range(1, 16):
        t = step * 0.03
        future_ship_ang = (ship_angle + direction * ang_vel_dps * t) % 360

        for h_ang, h_dist, h_rvel in hazards:
            future_dist = h_dist + h_rvel * t
            radial_gap = abs(future_dist - radius)

            if radial_gap < 24:
                ang_gap = abs(angle_diff(future_ship_ang, h_ang))
                if ang_gap < 25:
                    time_weight = 1.0 / (0.12 + t)
                    proximity = (25.0 - ang_gap) * (24.0 - radial_gap)
                    risk = proximity * time_weight
                    if risk > max_risk:
                        max_risk = risk
    return max_risk


def run_bot():
    game_area, cx, cy, radius, btn_x, btn_y = calibrate_with_mouse()
    print("\nCalibration complete! Starting game now...")
    fast_click(btn_x, btn_y)

    prev_time = time.perf_counter()
    last_click = time.perf_counter()
    prev_ship_angle = None
    ship_dir = 1
    ang_vel_dps = 115.0
    prev_objects = []
    missing_frames = 0
    orbit_samples = []

    with mss.mss() as sct:
        try:
            while True:
                now = time.perf_counter()
                dt = max(0.004, min(0.08, now - prev_time))
                prev_time = now

                frame = np.array(sct.grab(game_area))
                bgr = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)

                corners = np.vstack([
                    hsv[5:20, 5:20].reshape(-1, 3),
                    hsv[5:20, -20:-5].reshape(-1, 3),
                    hsv[-20:-5, 5:20].reshape(-1, 3),
                    hsv[-20:-5, -20:-5].reshape(-1, 3),
                ])
                water_hsv = np.median(corners, axis=0)
                water_hue = int(water_hsv[0])

                lower_water = np.array(
                    [max(0, water_hue - 14), 30, 80], dtype=np.uint8
                )
                upper_water = np.array(
                    [min(179, water_hue + 14), 255, 255], dtype=np.uint8
                )
                water_mask = cv2.inRange(hsv, lower_water, upper_water)
                coin_mask = cv2.inRange(hsv, (15, 130, 170), (35, 255, 255))

                obstacle_mask = cv2.bitwise_not(cv2.bitwise_or(water_mask, coin_mask))
                kernel = np.ones((3, 3), np.uint8)
                obstacle_mask = cv2.morphologyEx(obstacle_mask, cv2.MORPH_OPEN, kernel)

                contours, _ = cv2.findContours(
                    obstacle_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
                )

                ship_angle = None
                ship_pos = None
                raw_objects = []

                candidates = []
                for cnt in contours:
                    area = cv2.contourArea(cnt)
                    if area < 35:
                        continue
                    x, y, w, h = cv2.boundingRect(cnt)
                    ox, oy = x + w // 2, y + h // 2
                    dist = math.hypot(ox - cx, oy - cy)
                    if radius - 60 <= dist <= radius + 30:
                        candidates.append((area, ox, oy, dist, x, y, w, h))

                best_ship_score = 0
                for area, ox, oy, dist, x, y, w, h in candidates:
                    if radius - 26 <= dist <= radius + 26 and area > 140:
                        roi_hsv = hsv[y : y + h, x : x + w]
                        warm_pixels = np.sum(
                            ((roi_hsv[:, :, 0] < 22) | (roi_hsv[:, :, 0] > 165))
                            & (roi_hsv[:, :, 1] > 55)
                        )
                        if warm_pixels > best_ship_score:
                            best_ship_score = warm_pixels
                            ship_angle = get_angle(ox, oy, cx, cy)
                            ship_pos = (ox, oy)

                if ship_pos is None:
                    for area, ox, oy, dist, x, y, w, h in sorted(
                        candidates, reverse=True
                    ):
                        if radius - 22 <= dist <= radius + 22 and area > 180:
                            ship_angle = get_angle(ox, oy, cx, cy)
                            ship_pos = (ox, oy)
                            break

                for area, ox, oy, dist, x, y, w, h in candidates:
                    if (
                        ship_pos is not None
                        and math.hypot(ox - ship_pos[0], oy - ship_pos[1]) < 24
                    ):
                        continue
                    if 35 <= area <= 1200:
                        raw_objects.append((ox, oy, dist, get_angle(ox, oy, cx, cy)))

                if ship_pos is not None and len(orbit_samples) < 100:
                    orbit_samples.append(
                        math.hypot(ship_pos[0] - cx, ship_pos[1] - cy)
                    )
                    if len(orbit_samples) % 15 == 0:
                        radius = int(sum(orbit_samples) / len(orbit_samples))

                if ship_angle is None:
                    missing_frames += 1
                    if missing_frames > 45 and (now - last_click) > 1.2:
                        fast_click(btn_x, btn_y)
                        last_click = now
                        missing_frames = 0
                    prev_objects = []
                    prev_ship_angle = None
                else:
                    missing_frames = 0

                    if prev_ship_angle is not None:
                        delta_ang = angle_diff(prev_ship_angle, ship_angle)
                        inst_dps = abs(delta_ang) / dt
                        if 25.0 < inst_dps < 450.0 and (now - last_click) > 0.06:
                            ship_dir = 1 if delta_ang > 0 else -1
                            ang_vel_dps = 0.85 * ang_vel_dps + 0.15 * inst_dps
                    prev_ship_angle = ship_angle

                    tracked_objects = []
                    active_hazards = []
                    for ox, oy, odist, oang in raw_objects:
                        est_rvel = 0.0
                        best_match_dist = 26.0
                        for px, py, pdist, _, prev_rvel in prev_objects:
                            d = math.hypot(ox - px, oy - py)
                            if d < best_match_dist:
                                best_match_dist = d
                                measured = (odist - pdist) / dt
                                if measured > 25.0:
                                    est_rvel = (
                                        0.65 * prev_rvel + 0.35 * measured
                                        if prev_rvel > 0
                                        else measured
                                    )
                                else:
                                    est_rvel = 0.0

