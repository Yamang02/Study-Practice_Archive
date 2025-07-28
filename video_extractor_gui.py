import cv2
import mediapipe as mp
import os
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

class VideoExtractorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Extractor")
        self.root.geometry("600x700")
        
        # 기본 설정
        self.config = {
            'video_path': '',
            'extract_type': 'face',
            'frame_interval': 3,
            'output_dir': './extracted_images',
            'output_full_dir': './extracted_images_full',
            'filename_prefix': 'extracted',
            'save_full_frame': True,
            'show_boxes': True,  # 박스 표시 여부
            'show_confidence': True,
            'min_size': 80,
            'bbox_padding': 20,
            'face_model': 0,
            'face_confidence': 0.6,
            'pose_complexity': 1,
            'pose_smooth': True,
            'pose_confidence': 0.5,
            'pose_tracking_confidence': 0.5,
        }
        
        self.create_widgets()
        self.load_default_config()
    
    def create_widgets(self):
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 제목
        title_label = ttk.Label(main_frame, text="Video Extractor", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # 비디오 파일 선택
        ttk.Label(main_frame, text="비디오 파일:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.video_path_var = tk.StringVar()
        video_frame = ttk.Frame(main_frame)
        video_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Entry(video_frame, textvariable=self.video_path_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(video_frame, text="찾아보기", command=self.browse_video).pack(side=tk.RIGHT, padx=(5, 0))
        
        # 추출 타입
        ttk.Label(main_frame, text="추출 타입:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.extract_type_var = tk.StringVar(value="face")
        extract_frame = ttk.Frame(main_frame)
        extract_frame.grid(row=2, column=1, sticky=tk.W, pady=5)
        ttk.Radiobutton(extract_frame, text="얼굴", variable=self.extract_type_var, value="face").pack(side=tk.LEFT)
        ttk.Radiobutton(extract_frame, text="포즈", variable=self.extract_type_var, value="pose").pack(side=tk.LEFT, padx=(10, 0))
        
        # 추출 간격
        ttk.Label(main_frame, text="추출 간격 (초):").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.interval_var = tk.DoubleVar(value=3.0)
        ttk.Spinbox(main_frame, from_=0.5, to=60.0, increment=0.5, textvariable=self.interval_var, width=10).grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # 출력 디렉토리
        ttk.Label(main_frame, text="출력 디렉토리:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.output_dir_var = tk.StringVar(value="./extracted_images")
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Entry(output_frame, textvariable=self.output_dir_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(output_frame, text="찾아보기", command=self.browse_output_dir).pack(side=tk.RIGHT, padx=(5, 0))
        
        # 파일명 접두사
        ttk.Label(main_frame, text="파일명 접두사:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.prefix_var = tk.StringVar(value="extracted")
        ttk.Entry(main_frame, textvariable=self.prefix_var, width=20).grid(row=5, column=1, sticky=tk.W, pady=5)
        
        # 옵션 프레임
        options_frame = ttk.LabelFrame(main_frame, text="추가 옵션", padding="10")
        options_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=20)
        
        # 전체 프레임 저장
        self.save_full_frame_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="전체 프레임 저장", variable=self.save_full_frame_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        # 박스 표시
        self.show_boxes_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="박스 표시", variable=self.show_boxes_var).grid(row=0, column=1, sticky=tk.W, pady=2, padx=(20, 0))
        
        # 신뢰도 표시
        self.show_confidence_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="신뢰도 표시", variable=self.show_confidence_var).grid(row=1, column=0, sticky=tk.W, pady=2)
        
        # 최소 크기
        ttk.Label(options_frame, text="최소 크기 (픽셀):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.min_size_var = tk.IntVar(value=80)
        ttk.Spinbox(options_frame, from_=10, to=500, textvariable=self.min_size_var, width=10).grid(row=2, column=1, sticky=tk.W, pady=5, padx=(20, 0))
        
        # 얼굴 설정 프레임
        self.face_frame = ttk.LabelFrame(main_frame, text="얼굴 감지 설정", padding="10")
        self.face_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 얼굴 모델
        ttk.Label(self.face_frame, text="모델:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.face_model_var = tk.IntVar(value=0)
        face_model_frame = ttk.Frame(self.face_frame)
        face_model_frame.grid(row=0, column=1, sticky=tk.W, pady=2, padx=(20, 0))
        ttk.Radiobutton(face_model_frame, text="근거리", variable=self.face_model_var, value=0).pack(side=tk.LEFT)
        ttk.Radiobutton(face_model_frame, text="원거리", variable=self.face_model_var, value=1).pack(side=tk.LEFT, padx=(10, 0))
        
        # 얼굴 신뢰도
        ttk.Label(self.face_frame, text="신뢰도:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.face_confidence_var = tk.DoubleVar(value=0.6)
        ttk.Scale(self.face_frame, from_=0.1, to=1.0, variable=self.face_confidence_var, orient=tk.HORIZONTAL, length=200).grid(row=1, column=1, sticky=tk.W, pady=2, padx=(20, 0))
        ttk.Label(self.face_frame, textvariable=tk.StringVar(value=f"{self.face_confidence_var.get():.1f}")).grid(row=1, column=2, sticky=tk.W, pady=2, padx=(5, 0))
        
        # 포즈 설정 프레임
        self.pose_frame = ttk.LabelFrame(main_frame, text="포즈 감지 설정", padding="10")
        self.pose_frame.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 포즈 복잡도
        ttk.Label(self.pose_frame, text="모델 복잡도:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.pose_complexity_var = tk.IntVar(value=1)
        pose_complexity_frame = ttk.Frame(self.pose_frame)
        pose_complexity_frame.grid(row=0, column=1, sticky=tk.W, pady=2, padx=(20, 0))
        ttk.Radiobutton(pose_complexity_frame, text="라이트", variable=self.pose_complexity_var, value=0).pack(side=tk.LEFT)
        ttk.Radiobutton(pose_complexity_frame, text="풀", variable=self.pose_complexity_var, value=1).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Radiobutton(pose_complexity_frame, text="헤비", variable=self.pose_complexity_var, value=2).pack(side=tk.LEFT, padx=(10, 0))
        
        # 포즈 신뢰도
        ttk.Label(self.pose_frame, text="감지 신뢰도:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.pose_confidence_var = tk.DoubleVar(value=0.5)
        ttk.Scale(self.pose_frame, from_=0.1, to=1.0, variable=self.pose_confidence_var, orient=tk.HORIZONTAL, length=200).grid(row=1, column=1, sticky=tk.W, pady=2, padx=(20, 0))
        ttk.Label(self.pose_frame, textvariable=tk.StringVar(value=f"{self.pose_confidence_var.get():.1f}")).grid(row=1, column=2, sticky=tk.W, pady=2, padx=(5, 0))
        
        # 버튼 프레임
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=9, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="설정 저장", command=self.save_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="설정 불러오기", command=self.load_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="추출 시작", command=self.start_extraction).pack(side=tk.LEFT, padx=5)
        
        # 진행률 표시
        self.progress_var = tk.StringVar(value="대기 중...")
        ttk.Label(main_frame, textvariable=self.progress_var).grid(row=10, column=0, columnspan=2, pady=10)
        
        # 추출 타입 변경 시 설정 프레임 표시/숨김
        self.extract_type_var.trace('w', self.on_extract_type_change)
        self.on_extract_type_change()
    
    def on_extract_type_change(self, *args):
        """추출 타입 변경 시 설정 프레임 표시/숨김"""
        if self.extract_type_var.get() == "face":
            self.face_frame.grid()
            self.pose_frame.grid_remove()
        else:
            self.face_frame.grid_remove()
            self.pose_frame.grid()
    
    def browse_video(self):
        """비디오 파일 선택"""
        filename = filedialog.askopenfilename(
            title="비디오 파일 선택",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv"), ("All files", "*.*")]
        )
        if filename:
            self.video_path_var.set(filename)
    
    def browse_output_dir(self):
        """출력 디렉토리 선택"""
        dirname = filedialog.askdirectory(title="출력 디렉토리 선택")
        if dirname:
            self.output_dir_var.set(dirname)
    
    def get_config_from_gui(self):
        """GUI에서 설정 가져오기"""
        config = self.config.copy()
        config.update({
            'video_path': self.video_path_var.get(),
            'extract_type': self.extract_type_var.get(),
            'frame_interval': self.interval_var.get(),
            'output_dir': self.output_dir_var.get(),
            'output_full_dir': self.output_dir_var.get() + "_full",
            'filename_prefix': self.prefix_var.get(),
            'save_full_frame': self.save_full_frame_var.get(),
            'show_boxes': self.show_boxes_var.get(),
            'show_confidence': self.show_confidence_var.get(),
            'min_size': self.min_size_var.get(),
            'face_model': self.face_model_var.get(),
            'face_confidence': self.face_confidence_var.get(),
            'pose_complexity': self.pose_complexity_var.get(),
            'pose_confidence': self.pose_confidence_var.get(),
        })
        return config
    
    def save_config(self):
        """설정을 파일로 저장"""
        config = self.get_config_from_gui()
        filename = filedialog.asksaveasfilename(
            title="설정 저장",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("성공", f"설정이 저장되었습니다:\n{filename}")
            except Exception as e:
                messagebox.showerror("오류", f"설정 저장 중 오류 발생:\n{e}")
    
    def load_config(self):
        """설정 파일에서 불러오기"""
        filename = filedialog.askopenfilename(
            title="설정 불러오기",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                self.load_config_to_gui(config)
                messagebox.showinfo("성공", f"설정을 불러왔습니다:\n{filename}")
            except Exception as e:
                messagebox.showerror("오류", f"설정 불러오기 중 오류 발생:\n{e}")
    
    def load_config_to_gui(self, config):
        """설정을 GUI에 적용"""
        self.video_path_var.set(config.get('video_path', ''))
        self.extract_type_var.set(config.get('extract_type', 'face'))
        self.interval_var.set(config.get('frame_interval', 3.0))
        self.output_dir_var.set(config.get('output_dir', './extracted_images'))
        self.prefix_var.set(config.get('filename_prefix', 'extracted'))
        self.save_full_frame_var.set(config.get('save_full_frame', True))
        self.show_boxes_var.set(config.get('show_boxes', True))
        self.show_confidence_var.set(config.get('show_confidence', True))
        self.min_size_var.set(config.get('min_size', 80))
        self.face_model_var.set(config.get('face_model', 0))
        self.face_confidence_var.set(config.get('face_confidence', 0.6))
        self.pose_complexity_var.set(config.get('pose_complexity', 1))
        self.pose_confidence_var.set(config.get('pose_confidence', 0.5))
    
    def load_default_config(self):
        """기본 설정 로드"""
        self.load_config_to_gui(self.config)
    
    def start_extraction(self):
        """추출 시작"""
        config = self.get_config_from_gui()
        
        if not config['video_path']:
            messagebox.showerror("오류", "비디오 파일을 선택해주세요.")
            return
        
        if not os.path.exists(config['video_path']):
            messagebox.showerror("오류", "비디오 파일이 존재하지 않습니다.")
            return
        
        # 추출 실행
        self.progress_var.set("추출 중...")
        self.root.update()
        
        try:
            extractor = VideoExtractor(config, self.progress_var)
            extractor.process_video()
            messagebox.showinfo("완료", "추출이 완료되었습니다!")
        except Exception as e:
            messagebox.showerror("오류", f"추출 중 오류 발생:\n{e}")
        finally:
            self.progress_var.set("대기 중...")

class VideoExtractor:
    def __init__(self, config, progress_var=None):
        self.config = config
        self.progress_var = progress_var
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
                'confidence': 1.0,
                'crop': frame[y1:y2, x1:x2]
            })
        
        return extracted
    
    def draw_boxes(self, frame, extractions):
        """박스 그리기 (박스 표시 옵션이 켜져 있을 때만)"""
        if not self.config['show_boxes']:
            return frame
        
        frame_with_boxes = frame.copy()
        for i, extraction in enumerate(extractions):
            x, y, w, h = extraction['bbox']
            color = (0, 255, 0)  # 초록색
            thickness = 2
            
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
            raise Exception(f"비디오 파일을 열 수 없습니다: {self.config['video_path']}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        interval = int(fps * self.config['frame_interval'])
        
        if self.progress_var:
            self.progress_var.set(f"FPS: {fps}, 총 프레임: {total_frames}, 간격: {self.config['frame_interval']}초")
        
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
                
                if self.progress_var:
                    self.progress_var.set(f"프레임 {frame_count}: {len(extractions)}개 추출 (총 {saved_count}개)")
        
        cap.release()
        cv2.destroyAllWindows()

def main():
    root = tk.Tk()
    app = VideoExtractorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 