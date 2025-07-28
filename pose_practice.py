import cv2
import mediapipe as mp
import os

# 설정
video_path = r'C:\Users\ljj02\OneDrive\바탕 화면\DEV\cineFeel practice\SSYouTube.online_오징어 게임 시즌2  공식 메인 예고편  넷플릭스_720p.mp4'
output_dir = './extracted_bodies'
output_full_dir = './extracted_bodies_full'
os.makedirs(output_dir, exist_ok=True)
os.makedirs(output_full_dir, exist_ok=True)

cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
interval = int(fps * 3)

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=True)

frame_count = 0
saved_count = 0

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_count += 1
    if frame_count % interval != 0:
        continue

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(img_rgb)

    if results.pose_landmarks:
        # 모든 랜드마크 좌표 가져오기
        landmarks = results.pose_landmarks.landmark
        xs = [lm.x for lm in landmarks]
        ys = [lm.y for lm in landmarks]

        h, w, _ = frame.shape
        x1 = max(int(min(xs) * w - 20), 0)
        y1 = max(int(min(ys) * h - 20), 0)
        x2 = min(int(max(xs) * w + 20), w)
        y2 = min(int(max(ys) * h + 20), h)

        # 크롭된 바디 이미지 저장
        body_crop = frame[y1:y2, x1:x2]
        save_path = os.path.join(output_dir, f'body_{saved_count:04d}.jpg')
        cv2.imwrite(save_path, body_crop)
        
        # 전체 프레임에 네모 박스 그리기
        frame_with_box = frame.copy()
        cv2.rectangle(frame_with_box, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # 전체 프레임 저장
        save_full_path = os.path.join(output_full_dir, f'body_full_{saved_count:04d}.jpg')
        cv2.imwrite(save_full_path, frame_with_box)
        
        saved_count += 1

cap.release()
cv2.destroyAllWindows()
