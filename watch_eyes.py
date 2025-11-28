import cv2 as cv
import numpy as np
import face_recognition as fr
import time
import subprocess
from collections import deque
from datetime import datetime

class SecuritySystem:
    def __init__(self, lockout_time=5, confidence_threshold=0.6):
        self.cap = cv.VideoCapture(0)
        self.owner_face = None
        self.last_seen = time.time()
        self.lockout_time = lockout_time
        self.confidence_threshold = confidence_threshold
        self.face_history = deque(maxlen=10)
        self.consecutive_intruder_frames = 0
        self.intruder_threshold = 3
        
        self.COLOR_SAFE = (0, 255, 0)
        self.COLOR_WARNING = (0, 165, 255)
        self.COLOR_DANGER = (0, 0, 255)
        self.COLOR_NEUTRAL = (255, 255, 255)
        
        if not self.cap.isOpened():
            raise Exception("Camera cannot be opened")
        
        self.cap.set(cv.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv.CAP_PROP_FPS, 30)
        self.cap.set(cv.CAP_PROP_BUFFERSIZE, 1)
        
        self.frame_skip = 3
        self.last_face_locations = []
        self.last_encodings = []
    
    def draw_ui_overlay(self, frame, status, time_remaining=None, face_detected=False, confidence=None):
        h, w = frame.shape[:2]
        
        overlay = frame.copy()
        cv.rectangle(overlay, (0, 0), (w, 80), (0, 0, 0), -1)
        cv.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        if status == "registering":
            text, color = "REGISTRATION MODE - Position your face", self.COLOR_NEUTRAL
        elif status == "safe":
            text, color = "AUTHORIZED - System Active", self.COLOR_SAFE
        elif status == "warning":
            text, color = f"WARNING - Locking in {time_remaining:.1f}s", self.COLOR_WARNING
        elif status == "danger":
            text, color = "INTRUDER DETECTED!", self.COLOR_DANGER
        else:
            text, color = "MONITORING...", self.COLOR_NEUTRAL
        
        cv.putText(frame, text, (20, 35), cv.FONT_HERSHEY_SIMPLEX, 
                   0.7, color, 2, cv.LINE_AA)
        
        if confidence is not None:
            conf_text = f"Match: {(1 - confidence) * 100:.1f}%"
            cv.putText(frame, conf_text, (20, 60), cv.FONT_HERSHEY_SIMPLEX,
                      0.5, color, 1, cv.LINE_AA)
        
        indicator_color = self.COLOR_SAFE if face_detected else self.COLOR_WARNING
        cv.circle(frame, (w - 30, 40), 10, indicator_color, -1)
        cv.putText(frame, "FACE", (w - 90, 45), cv.FONT_HERSHEY_SIMPLEX, 
                   0.4, self.COLOR_NEUTRAL, 1, cv.LINE_AA)
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        cv.putText(frame, timestamp, (w - 100, 25), cv.FONT_HERSHEY_SIMPLEX,
                  0.4, self.COLOR_NEUTRAL, 1, cv.LINE_AA)
        
        cv.rectangle(frame, (0, h - 30), (w, h), (0, 0, 0), -1)
        cv.putText(frame, "Press 'Q' to quit | 'R' to re-register", 
                   (20, h - 10), cv.FONT_HERSHEY_SIMPLEX, 
                   0.4, self.COLOR_NEUTRAL, 1, cv.LINE_AA)
        
        return frame
    
    def draw_face_box(self, frame, face_location, is_owner, confidence=None):
        top, right, bottom, left = face_location
        color = self.COLOR_SAFE if is_owner else self.COLOR_DANGER
        thickness = 2
        
        length = 30
        cv.line(frame, (left, top), (left + length, top), color, thickness)
        cv.line(frame, (left, top), (left, top + length), color, thickness)
        
        cv.line(frame, (right, top), (right - length, top), color, thickness)
        cv.line(frame, (right, top), (right, top + length), color, thickness)
        
        cv.line(frame, (left, bottom), (left + length, bottom), color, thickness)
        cv.line(frame, (left, bottom), (left, bottom - length), color, thickness)
        
        cv.line(frame, (right, bottom), (right - length, bottom), color, thickness)
        cv.line(frame, (right, bottom), (right, bottom - length), color, thickness)
        
        label = "AUTHORIZED" if is_owner else "INTRUDER"
        label_width = right - left
        cv.rectangle(frame, (left, bottom + 5), (right, bottom + 25), color, -1)
        cv.putText(frame, label, (left + 5, bottom + 20), 
                   cv.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv.LINE_AA)
    
    def register_owner(self):
        print("🔐 REGISTRATION MODE")
        print("=" * 50)
        print("Position your face in the frame and press SPACE to register")
        print("Press 'Q' to quit\n")
        
        registration_samples = []
        required_samples = 3
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                continue
            
            flipped_frame = cv.flip(frame, 1)
            rgb_frame = cv.cvtColor(flipped_frame, cv.COLOR_BGR2RGB)
            
            face_locations = fr.face_locations(rgb_frame, model="hog")
            encodings = fr.face_encodings(rgb_frame, face_locations)
            
            face_detected = len(encodings) > 0
            
            display_frame = self.draw_ui_overlay(flipped_frame, "registering", 
                                                  face_detected=face_detected)
            
            for face_location in face_locations:
                top, right, bottom, left = face_location
                cv.rectangle(display_frame, (left, top), (right, bottom), 
                           self.COLOR_NEUTRAL, 2)
            
            samples_text = f"Samples: {len(registration_samples)}/{required_samples}"
            cv.putText(display_frame, samples_text, (20, 90),
                      cv.FONT_HERSHEY_SIMPLEX, 0.5, self.COLOR_SAFE, 1, cv.LINE_AA)
            
            if face_detected:
                cv.putText(display_frame, "Face detected! Press SPACE to capture sample", 
                          (20, flipped_frame.shape[0] - 40), 
                          cv.FONT_HERSHEY_SIMPLEX, 0.6, self.COLOR_SAFE, 2, cv.LINE_AA)
            else:
                cv.putText(display_frame, "No face detected. Please position yourself.", 
                          (20, flipped_frame.shape[0] - 40), 
                          cv.FONT_HERSHEY_SIMPLEX, 0.6, self.COLOR_WARNING, 2, cv.LINE_AA)
            
            cv.imshow('Security System', display_frame)
            
            key = cv.waitKey(1) & 0xFF
            if key == ord('q'):
                return False
            elif key == ord(' ') and face_detected:
                registration_samples.append(encodings[0])
                print(f"✓ Sample {len(registration_samples)}/{required_samples} captured")
                
                if len(registration_samples) >= required_samples:
                    self.owner_face = np.mean(registration_samples, axis=0)
                    print("✓ Owner registered successfully with multiple samples!")
                    print("=" * 50)
                    time.sleep(0.5)
                    return True
                
                time.sleep(0.3)
        
    def monitor(self):
        print("\n🛡️  SECURITY ACTIVE")
        print("=" * 50)
        print(f"Lockout time: {self.lockout_time} seconds")
        print(f"Confidence threshold: {(1 - self.confidence_threshold) * 100:.1f}%")
        print("System is now monitoring for intruders...\n")
        
        frame_count = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Can't receive frame. Exiting...")
                break
            
            flipped_frame = cv.flip(frame, 1)
            
            if frame_count % self.frame_skip == 0:
                rgb_frame = cv.cvtColor(flipped_frame, cv.COLOR_BGR2RGB)
                self.last_face_locations = fr.face_locations(rgb_frame, model="hog")
                self.last_encodings = fr.face_encodings(rgb_frame, self.last_face_locations)
            
            time_since_last_seen = time.time() - self.last_seen
            time_remaining = max(0, self.lockout_time - time_since_last_seen)
            
            is_owner = False
            face_detected = len(self.last_encodings) > 0
            face_distance = None
            
            if face_detected:
                current_encoding = self.last_encodings[0]
                face_distance = fr.face_distance([self.owner_face], current_encoding)[0]
                is_owner = face_distance < self.confidence_threshold
                
                self.face_history.append(is_owner)
                
                if is_owner:
                    self.last_seen = time.time()
                    self.consecutive_intruder_frames = 0
                    status = "safe"
                    if frame_count % 90 == 0:
                        print("✓ Owner detected - System secure")
                else:
                    self.consecutive_intruder_frames += 1
                    status = "danger"
                    if self.consecutive_intruder_frames >= self.intruder_threshold:
                        if frame_count % 30 == 0:
                            print(f"⚠️  INTRUDER! Locking in {time_remaining:.1f}s (Confidence: {face_distance:.3f})")
            else:
                self.consecutive_intruder_frames = 0
                status = "warning" if time_remaining < self.lockout_time else "safe"
                if frame_count % 60 == 0 and time_remaining < self.lockout_time:
                    print(f"⚠️  No face detected! Locking in {time_remaining:.1f}s")
            
            display_frame = self.draw_ui_overlay(flipped_frame, status, 
                                                  time_remaining, face_detected, face_distance)
            
            if face_detected:
                for i, face_location in enumerate(self.last_face_locations):
                    face_is_owner = is_owner if i == 0 else False
                    self.draw_face_box(display_frame, face_location, face_is_owner, face_distance)
            
            if time_remaining <= 0 and self.consecutive_intruder_frames >= self.intruder_threshold:
                print("\n🔒 LOCKING SYSTEM NOW!")
                print("=" * 50)
                try:
                    subprocess.run("pmset displaysleepnow", shell=True, check=True, timeout=2)
                except (subprocess.SubprocessError, subprocess.TimeoutExpired):
                    print("⚠️  Lock command failed - ensure pmset is available")
                self.last_seen = time.time()
                self.consecutive_intruder_frames = 0
            
            cv.imshow('Security System', display_frame)
            
            key = cv.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                print("\n🔄 Re-registering owner...")
                if self.register_owner():
                    self.last_seen = time.time()
                    self.consecutive_intruder_frames = 0
                    print("\n🛡️  SECURITY ACTIVE - Monitoring resumed\n")
            
            frame_count += 1
    
    def run(self):
        try:
            if self.register_owner():
                self.last_seen = time.time()
                self.monitor()
        except KeyboardInterrupt:
            print("\n\n⚠️  System interrupted by user")
        finally:
            self.cleanup()
    
    def cleanup(self):
        print("\n🔌 Shutting down security system...")
        self.cap.release()
        cv.destroyAllWindows()
        print("✓ System shutdown complete")

if __name__ == "__main__":
    try:
        system = SecuritySystem(lockout_time=5, confidence_threshold=0.6)
        system.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()