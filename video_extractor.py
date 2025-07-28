import cv2
import mediapipe as mp
import os
import argparse
import json
from pathlib import Path

class VideoExtractor:
    def __init__(self, config):
        self.config = config
        self.setup_directories()
        self.setup_mediapipe()
        
    def setup_directories(self):
        """출력 디렉토리 생성"""
        os.makedirs(self.config['output_dir'], exist_ok=True)
        if self.config['save_full_frame']:
            os.makedirs(self.config['output_full_dir'], exist_ok=True)
    
    def setup_mediapipe(self):
        """MediaPipe 모델 초기화"""
        if self.config['extract_type'] == 'face':
            mp_face_detection = mp.solutions.face_detection
            self.detector = mp_face_detection.FaceDetection(
                model_selection=self.config['face_model'],
                min_detection_confidence=self.config['face_confidence']
            )
        elif self.config['extract_type'] == 'pose':
            mp_pose = mp.solutions.pose
            self.detector = mp_pose.Pose(
                static_image_mode=True,
                model_complexity=self.config['pose_complexity'],
                smooth_landmarks=self.config['pose_smooth'],
                min_detection_confidence=self.config['pose_confidence'],
                min_tracking_confidence=self.config['pose_tracking_confidence']
            )
    
    def extract_faces(self, frame):
        """얼굴 추출"""
        results = self.detector.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        extracted = []
        
        if results.detections:
            for detection in results.detections:
                bbox = detection.location_data.relative_bounding_box
                h, w, _ = frame.shape
                x = int(bbox.xmin * w)
                y = int(bbox.ymin * h)
                w_box = int(bbox.width * w)
                h_box = int(bbox.height * h)
                
                # 최소 크기 필터링
                if w_box < self.config['min_size'] or h_box < self.config['min_size']:
                    continue
                
                extracted.append({
                    'bbox': (x, y, w_box, h_box),
                    'confidence': detection.score[0],
                    'crop': frame[y:y+h_box, x:x+w_box]
                })
        
        return extracted
    
    def extract_poses(self, frame):
        """포즈 추출"""
        results = self.detector.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        extracted = []
        
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            xs = [lm.x for lm in landmarks]
            ys = [lm.y for lm in landmarks]
            
            h, w, _ = frame.shape
            x1 = max(int(min(xs) * w - self.config['bbox_padding']), 0)
            y1 = max(int(min(ys) * h - self.config['bbox_padding']), 0)
            x2 = min(int(max(xs) * w + self.config['bbox_padding']), w)
            y2 = min(int(max(ys) * h + self.config['bbox_padding']), h)
            
            # 최소 크기 필터링
            if (x2 - x1) < self.config['min_size'] or (y2 - y1) < self.config['min_size']:
                return extracted
            
            extracted.append({
                'bbox': (x1, y1, x2 - x1, y2 - y1),
                'confidence': 1.0,  # 포즈는 confidence가 없음
                'crop': frame[y1:y2, x1:x2]
            })
        
        return extracted
    
    def draw_boxes(self, frame, extractions):
        """박스 그리기"""
        frame_with_boxes = frame.copy()
        for i, extraction in enumerate(extractions):
            x, y, w, h = extraction['bbox']
            color = self.config['box_color']
            thickness = self.config['box_thickness']
            
            # 박스 그리기
            cv2.rectangle(frame_with_boxes, (x, y), (x + w, y + h), color, thickness)
            
            # 신뢰도 표시 (얼굴인 경우)
            if self.config['extract_type'] == 'face' and self.config['show_confidence']:
                conf_text = f"{extraction['confidence']:.2f}"
                cv2.putText(frame_with_boxes, conf_text, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        return frame_with_boxes
    
    def save_extractions(self, extractions, frame_with_boxes, frame_count):
        """추출된 이미지 저장"""
        for i, extraction in enumerate(extractions):
            # 크롭된 이미지 저장
            crop_filename = f"{self.config['filename_prefix']}_{frame_count:04d}_{i:02d}.jpg"
            crop_path = os.path.join(self.config['output_dir'], crop_filename)
            cv2.imwrite(crop_path, extraction['crop'])
            
            # 전체 프레임 저장 (설정된 경우)
            if self.config['save_full_frame']:
                full_filename = f"{self.config['filename_prefix']}_full_{frame_count:04d}_{i:02d}.jpg"
                full_path = os.path.join(self.config['output_full_dir'], full_filename)
                cv2.imwrite(full_path, frame_with_boxes)
    
    def process_video(self):
        """비디오 처리 메인 함수"""
        cap = cv2.VideoCapture(self.config['video_path'])
        if not cap.isOpened():
            print(f"Error: 비디오 파일을 열 수 없습니다: {self.config['video_path']}")
            return
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        interval = int(fps * self.config['frame_interval'])
        
        print(f"비디오 정보:")
        print(f"  - FPS: {fps}")
        print(f"  - 총 프레임: {total_frames}")
        print(f"  - 추출 간격: {self.config['frame_interval']}초 ({interval} 프레임)")
        print(f"  - 추출 타입: {self.config['extract_type']}")
        
        frame_count = 0
        saved_count = 0
        
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break
            
            frame_count += 1
            
            # 설정된 간격으로만 처리
            if frame_count % interval != 0:
                continue
            
            # 추출 타입에 따라 처리
            if self.config['extract_type'] == 'face':
                extractions = self.extract_faces(frame)
            else:  # pose
                extractions = self.extract_poses(frame)
            
            if extractions:
                # 박스 그리기
                frame_with_boxes = self.draw_boxes(frame, extractions)
                
                # 저장
                self.save_extractions(extractions, frame_with_boxes, saved_count)
                saved_count += len(extractions)
                
                print(f"프레임 {frame_count}: {len(extractions)}개 추출")
        
        cap.release()
        cv2.destroyAllWindows()
        print(f"\n완료! 총 {saved_count}개 추출됨")

def create_default_config():
    """기본 설정 생성"""
    return {
        # 기본 설정
        'video_path': r'C:\Users\ljj02\OneDrive\바탕 화면\DEV\cineFeel practice\SSYouTube.online_오징어 게임 시즌2  공식 메인 예고편  넷플릭스_720p.mp4',
        'extract_type': 'face',  # 'face' 또는 'pose'
        'frame_interval': 3,  # 초 단위
        
        # 출력 설정
        'output_dir': './extracted_images',
        'output_full_dir': './extracted_images_full',
        'filename_prefix': 'extracted',
        'save_full_frame': True,
        
        # 박스 설정
        'box_color': (0, 255, 0),  # BGR (초록색)
        'box_thickness': 2,
        'show_confidence': True,
        
        # 필터링 설정
        'min_size': 80,  # 최소 크기 (픽셀)
        'bbox_padding': 20,  # 포즈 박스 패딩
        
        # 얼굴 감지 설정
        'face_model': 0,  # 0: 근거리, 1: 원거리
        'face_confidence': 0.6,
        
        # 포즈 감지 설정
        'pose_complexity': 1,  # 0: 라이트, 1: 풀, 2: 헤비
        'pose_smooth': True,
        'pose_confidence': 0.5,
        'pose_tracking_confidence': 0.5,
    }

def load_config_from_file(config_path):
    """설정 파일에서 설정 로드"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"설정 파일을 찾을 수 없습니다: {config_path}")
        return None
    except json.JSONDecodeError:
        print(f"설정 파일 형식이 잘못되었습니다: {config_path}")
        return None

def save_config_to_file(config, config_path):
    """설정을 파일로 저장"""
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        print(f"설정이 저장되었습니다: {config_path}")
    except Exception as e:
        print(f"설정 저장 중 오류 발생: {e}")

def parse_arguments():
    """명령줄 인수 파싱"""
    parser = argparse.ArgumentParser(description='비디오에서 얼굴/포즈 추출 프로그램')
    
    # 기본 설정
    parser.add_argument('--video', '-v', type=str, help='비디오 파일 경로')
    parser.add_argument('--type', '-t', choices=['face', 'pose'], help='추출 타입 (face/pose)')
    parser.add_argument('--interval', '-i', type=float, help='추출 간격 (초)')
    
    # 출력 설정
    parser.add_argument('--output-dir', '-o', type=str, help='출력 디렉토리')
    parser.add_argument('--output-full-dir', type=str, help='전체 프레임 출력 디렉토리')
    parser.add_argument('--prefix', type=str, help='파일명 접두사')
    parser.add_argument('--no-full-frame', action='store_true', help='전체 프레임 저장 안함')
    
    # 박스 설정
    parser.add_argument('--box-color', type=str, help='박스 색상 (BGR 형식, 예: 0,255,0)')
    parser.add_argument('--box-thickness', type=int, help='박스 두께')
    parser.add_argument('--no-confidence', action='store_true', help='신뢰도 표시 안함')
    
    # 필터링 설정
    parser.add_argument('--min-size', type=int, help='최소 크기 (픽셀)')
    parser.add_argument('--bbox-padding', type=int, help='포즈 박스 패딩')
    
    # 얼굴 감지 설정
    parser.add_argument('--face-model', type=int, choices=[0, 1], help='얼굴 모델 (0: 근거리, 1: 원거리)')
    parser.add_argument('--face-confidence', type=float, help='얼굴 감지 신뢰도')
    
    # 포즈 감지 설정
    parser.add_argument('--pose-complexity', type=int, choices=[0, 1, 2], help='포즈 모델 복잡도 (0: 라이트, 1: 풀, 2: 헤비)')
    parser.add_argument('--pose-confidence', type=float, help='포즈 감지 신뢰도')
    parser.add_argument('--pose-tracking-confidence', type=float, help='포즈 추적 신뢰도')
    
    # 설정 파일
    parser.add_argument('--config', '-c', type=str, help='설정 파일 경로')
    parser.add_argument('--save-config', type=str, help='현재 설정을 파일로 저장')
    
    return parser.parse_args()

def main():
    """메인 함수"""
    args = parse_arguments()
    
    # 설정 로드
    if args.config:
        config = load_config_from_file(args.config)
        if config is None:
            return
    else:
        config = create_default_config()
    
    # 명령줄 인수로 설정 덮어쓰기
    if args.video:
        config['video_path'] = args.video
    if args.type:
        config['extract_type'] = args.type
    if args.interval:
        config['frame_interval'] = args.interval
    if args.output_dir:
        config['output_dir'] = args.output_dir
    if args.output_full_dir:
        config['output_full_dir'] = args.output_full_dir
    if args.prefix:
        config['filename_prefix'] = args.prefix
    if args.no_full_frame:
        config['save_full_frame'] = False
    if args.box_color:
        try:
            b, g, r = map(int, args.box_color.split(','))
            config['box_color'] = (b, g, r)
        except:
            print("박스 색상 형식이 잘못되었습니다. 예: 0,255,0")
            return
    if args.box_thickness:
        config['box_thickness'] = args.box_thickness
    if args.no_confidence:
        config['show_confidence'] = False
    if args.min_size:
        config['min_size'] = args.min_size
    if args.bbox_padding:
        config['bbox_padding'] = args.bbox_padding
    if args.face_model is not None:
        config['face_model'] = args.face_model
    if args.face_confidence:
        config['face_confidence'] = args.face_confidence
    if args.pose_complexity is not None:
        config['pose_complexity'] = args.pose_complexity
    if args.pose_confidence:
        config['pose_confidence'] = args.pose_confidence
    if args.pose_tracking_confidence:
        config['pose_tracking_confidence'] = args.pose_tracking_confidence
    
    # 설정 저장
    if args.save_config:
        save_config_to_file(config, args.save_config)
        return
    
    # 설정 출력
    print("현재 설정:")
    for key, value in config.items():
        print(f"  {key}: {value}")
    print()
    
    # 추출 실행
    extractor = VideoExtractor(config)
    extractor.process_video()

if __name__ == "__main__":
    main() 