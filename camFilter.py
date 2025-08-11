import cv2

use_webcam = False  # True면 webcam, False면 video file
video_path = './movies/video.mp4'

cap = cv2.VideoCapture(0 if use_webcam else video_path)
if not cap.isOpened():
    print("영상 또는 웹캠 열기 실패")
    exit()

w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS)) 

fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter('output.avi', fourcc, fps, (w, h))

stickers = {
    1: cv2.resize(cv2.imread('./images/android.png', cv2.IMREAD_UNCHANGED), (100, 100)),
    2: cv2.resize(cv2.imread('./images/linux.png', cv2.IMREAD_UNCHANGED), (100, 100)),
    3: cv2.resize(cv2.imread('./images/diamond.png', cv2.IMREAD_UNCHANGED), (100, 100)),
    4: cv2.resize(cv2.imread('./images/apple_logo.png', cv2.IMREAD_UNCHANGED), (100, 100))
}

current_sticker = None
sticker_positions = []

filter_mode = 'none'

def overlay_sticker(bg, sticker, pos):
    sx, sy = sticker.shape[1], sticker.shape[0]
    x, y = pos[0] - sx // 2, pos[1] - sy // 2

    # 경계 벗어나지 않도록 클리핑
    if x < 0 or y < 0 or x + sx > bg.shape[1] or y + sy > bg.shape[0]:
        return bg

    alpha = sticker[:, :, 3] / 255.0
    for c in range(3):
        bg[y:y+sy, x:x+sx, c] = bg[y:y+sy, x:x+sx, c] * (1 - alpha) + sticker[:, :, c] * alpha
    return bg

def on_mouse(event, x, y, flags, param):
    global sticker_positions, current_sticker
    if event == cv2.EVENT_LBUTTONDOWN and current_sticker is not None:
        sticker_positions.append((current_sticker, (x, y)))

cv2.namedWindow('Filtered Cam')
cv2.setMouseCallback('Filtered Cam', on_mouse)

while True:
    ret, frame = cap.read()
    if not ret:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # 영상 처음으로 되감기
        continue

    # 필터 적용
    filtered = frame.copy()
    if filter_mode == 'gray':
        filtered = cv2.cvtColor(filtered, cv2.COLOR_BGR2GRAY)
        filtered = cv2.cvtColor(filtered, cv2.COLOR_GRAY2BGR)
    elif filter_mode == 'blur':
        filtered = cv2.GaussianBlur(filtered, (15, 15), 0)
    elif filter_mode == 'edge':
        edge = cv2.Canny(filtered, 100, 200)
        filtered = cv2.cvtColor(edge, cv2.COLOR_GRAY2BGR)
    elif filter_mode == 'median':
        filtered = cv2.medianBlur(filtered, 7)
    elif filter_mode == 'bilateral':
        filtered = cv2.bilateralFilter(filtered,12,100,100)
    elif filter_mode == 'Gaussian':
        filtered = cv2.GaussianBlur(filtered,(3,3),3) 

    # 스티커 누적 합성
    for sticker_idx, pos in sticker_positions:
        if stickers[sticker_idx] is not None:
            filtered = overlay_sticker(filtered, stickers[sticker_idx], pos)

    cv2.imshow('Filtered Cam', filtered)
    out.write(filtered)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC
        break
    elif key == ord('g'):
        filter_mode = 'gray'
    elif key == ord('b'):
        filter_mode = 'blur'
    elif key == ord('e'):
        filter_mode = 'edge'
    elif key == ord('m'):
        filter_mode = 'median'
    elif key == ord('l'):
        filter_mode = 'bilateral'
    elif key == ord('a'):
        filter_mode = 'Gaussian'
    elif key == ord('n'):
        filter_mode = 'none'
    elif key in [ord('1'), ord('2'), ord('3'), ord('4')]:
        current_sticker = int(chr(key))

# ----------- 종료 처리 -------------
cap.release()
out.release()
#cv2.destroyAllWindows()
