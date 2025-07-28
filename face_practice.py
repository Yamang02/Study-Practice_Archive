import cv2
import mediapipe as mp
import os

# 설정
video_path = r'C:\Users\ljj02\OneDrive\바탕 화면\DEV\cineFeel practice\SSYouTube.online_오징어 게임 시즌2  공식 메인 예고편  넷플릭스_720p.mp4'
output_dir = './extracted_faces'
output_full_dir = './extracted_faces_full'
os.makedirs(output_dir, exist_ok=True)
os.makedirs(output_full_dir, exist_ok=True)

# 초기화
cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)                # 초당 프레임 수
interval = int(fps * 3)                        # 3초마다 저장 (예: 30fps라면 90프레임)

mp_face_detection = mp.solutions.face_detection
face_detection = mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.6)

frame_count = 0
saved_count = 0

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame_count += 1

    if frame_count % interval != 0:
        continue  # 3초 간격 외 프레임은 건너뜀

    results = face_detection.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    if results.detections:
        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            h, w, _ = frame.shape
            x, y, w_box, h_box = int(bbox.xmin * w), int(bbox.ymin * h), int(bbox.width * w), int(bbox.height * h)

            if w_box < 80 or h_box < 80:
                continue

            # 크롭된 얼굴 이미지 저장
            face_img = frame[y:y+h_box, x:x+w_box]
            save_path = os.path.join(output_dir, f"face_{saved_count:04d}.jpg")
            cv2.imwrite(save_path, face_img)
            
            # 전체 프레임에 네모 박스 그리기
            frame_with_box = frame.copy()
            cv2.rectangle(frame_with_box, (x, y), (x + w_box, y + h_box), (0, 255, 0), 2)
            
            # 전체 프레임 저장
            save_full_path = os.path.join(output_full_dir, f'face_full_{saved_count:04d}.jpg')
            cv2.imwrite(save_full_path, frame_with_box)
            
            saved_count += 1
            break  # 한 프레임에서 한 명만 저장 (중복 방지)

cap.release()
cv2.destroyAllWindows()
