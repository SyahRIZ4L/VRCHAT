import cv2
import numpy as np
import pygame
from pygame import gfxdraw
import math

class VTuberSystem:
    def __init__(self):
        # Initialize face detector (Haar Cascade - built into OpenCV)
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        self.mouth_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        
        # Initialize webcam
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Initialize Pygame for avatar rendering
        pygame.init()
        self.screen_width = 800
        self.screen_height = 600
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("VTuber System - Simple Face Tracking")
        self.clock = pygame.time.Clock()
        
        # Avatar parameters
        self.head_pos = [400, 300]
        self.head_rotation = 0
        self.target_head_rotation = 0
        self.eye_left_openness = 1.0
        self.eye_right_openness = 1.0
        self.mouth_openness = 0.0
        self.eyebrow_left = 0.0
        self.eyebrow_right = 0.0
        
        # Smoothing
        self.smoothing_factor = 0.3
        
        # Colors
        self.skin_color = (255, 220, 177)
        self.eye_color = (50, 50, 50)
        self.mouth_color = (200, 100, 100)
        self.hair_color = (139, 69, 19)
        
        # For blink detection
        self.blink_counter = 0
        self.prev_eyes = []
        
        print("✓ VTuber System initialized with OpenCV face detection")
    
    def detect_features(self, frame):
        """Detect face features using OpenCV Haar Cascades"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return None
        
        # Get the largest face
        face = max(faces, key=lambda x: x[2] * x[3])
        x, y, w, h = face
        
        # Draw face rectangle (debug)
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
        
        # Extract face ROI
        roi_gray = gray[y:y+h, x:x+w]
        roi_color = frame[y:y+h, x:x+w]
        
        # Detect eyes
        eyes = self.eye_cascade.detectMultiScale(roi_gray, 1.1, 10)
        
        # Detect mouth/smile
        mouth = self.mouth_cascade.detectMultiScale(roi_gray, 1.8, 20)
        
        # Calculate face center relative to frame center
        face_center_x = x + w // 2
        frame_center_x = frame.shape[1] // 2
        
        # Calculate head rotation based on face position
        rotation = (face_center_x - frame_center_x) / frame.shape[1] * 100
        
        return {
            'face': (x, y, w, h),
            'face_center': (face_center_x, y + h // 2),
            'eyes': eyes,
            'mouth': mouth,
            'rotation': rotation,
            'roi_gray': roi_gray,
            'roi_color': roi_color
        }
    
    def update_avatar_parameters(self, features):
        """Update avatar parameters based on detected features"""
        if features is None:
            # Slowly return to neutral position
            self.target_head_rotation *= 0.95
            return
        
        # Head rotation with smoothing
        self.target_head_rotation = features['rotation']
        self.head_rotation += (self.target_head_rotation - self.head_rotation) * self.smoothing_factor
        
        # Eye openness
        num_eyes = len(features['eyes'])
        
        if num_eyes >= 2:
            # Both eyes detected - eyes are open
            self.eye_left_openness = 1.0
            self.eye_right_openness = 1.0
            self.blink_counter = 0
        elif num_eyes == 1:
            # One eye detected - might be blinking or turning
            self.eye_left_openness = 0.7
            self.eye_right_openness = 0.7
        else:
            # No eyes detected - blinking or eyes closed
            self.blink_counter += 1
            if self.blink_counter > 2:  # Confirmed blink
                self.eye_left_openness = 0.0
                self.eye_right_openness = 0.0
        
        # Mouth openness based on smile/mouth detection
        if len(features['mouth']) > 0:
            # Mouth is open/smiling
            mouth_area = features['mouth'][0][2] * features['mouth'][0][3]
            face_area = features['face'][2] * features['face'][3]
            self.mouth_openness = min(mouth_area / (face_area * 0.1), 1.0)
        else:
            self.mouth_openness *= 0.8  # Slowly close mouth
    
    def draw_circle_aa(self, surface, color, center, radius):
        """Draw anti-aliased circle"""
        gfxdraw.aacircle(surface, int(center[0]), int(center[1]), radius, color)
        gfxdraw.filled_circle(surface, int(center[0]), int(center[1]), radius, color)
    
    def draw_avatar(self):
        """Draw the VTuber avatar"""
        # Clear screen
        self.screen.fill((240, 240, 255))
        
        # Calculate head position with rotation
        head_x = self.head_pos[0] + self.head_rotation * 2
        head_y = self.head_pos[1]
        
        # Draw hair (behind head)
        hair_points = [
            (head_x - 80, head_y - 50),
            (head_x - 90, head_y - 80),
            (head_x - 70, head_y - 120),
            (head_x, head_y - 140),
            (head_x + 70, head_y - 120),
            (head_x + 90, head_y - 80),
            (head_x + 80, head_y - 50)
        ]
        pygame.draw.polygon(self.screen, self.hair_color, hair_points)
        
        # Draw head (ellipse)
        head_rect = pygame.Rect(head_x - 70, head_y - 90, 140, 180)
        pygame.draw.ellipse(self.screen, self.skin_color, head_rect)
        
        # Draw eyes
        eye_left_x = head_x - 30 + self.head_rotation * 0.5
        eye_right_x = head_x + 30 + self.head_rotation * 0.5
        eye_y = head_y - 20
        
        # Eye whites
        self.draw_circle_aa(self.screen, (255, 255, 255), 
                           (eye_left_x, eye_y), 20)
        self.draw_circle_aa(self.screen, (255, 255, 255), 
                           (eye_right_x, eye_y), 20)
        
        # Eye pupils (with openness)
        if self.eye_left_openness > 0.2:
            pupil_size = int(15 * self.eye_left_openness)
            self.draw_circle_aa(self.screen, self.eye_color,
                               (eye_left_x, eye_y), pupil_size)
            # Eye shine
            self.draw_circle_aa(self.screen, (255, 255, 255),
                               (eye_left_x - 5, eye_y - 5), 5)
        else:
            # Closed eye
            pygame.draw.line(self.screen, self.eye_color,
                           (int(eye_left_x - 20), int(eye_y)),
                           (int(eye_left_x + 20), int(eye_y)), 3)
        
        if self.eye_right_openness > 0.2:
            pupil_size = int(15 * self.eye_right_openness)
            self.draw_circle_aa(self.screen, self.eye_color,
                               (eye_right_x, eye_y), pupil_size)
            # Eye shine
            self.draw_circle_aa(self.screen, (255, 255, 255),
                               (eye_right_x - 5, eye_y - 5), 5)
        else:
            # Closed eye
            pygame.draw.line(self.screen, self.eye_color,
                           (int(eye_right_x - 20), int(eye_y)),
                           (int(eye_right_x + 20), int(eye_y)), 3)
        
        # Draw eyebrows
        eyebrow_left_y = eye_y - 25 - self.eyebrow_left * 3
        eyebrow_right_y = eye_y - 25 - self.eyebrow_right * 3
        
        pygame.draw.arc(self.screen, self.hair_color,
                       pygame.Rect(eye_left_x - 25, eyebrow_left_y - 10, 50, 20),
                       0, math.pi, 4)
        pygame.draw.arc(self.screen, self.hair_color,
                       pygame.Rect(eye_right_x - 25, eyebrow_right_y - 10, 50, 20),
                       0, math.pi, 4)
        
        # Draw nose (simple)
        nose_x = head_x + self.head_rotation * 0.3
        nose_y = head_y + 10
        pygame.draw.circle(self.screen, (200, 150, 120), (int(nose_x), int(nose_y)), 5)
        
        # Draw mouth
        mouth_x = head_x + self.head_rotation * 0.4
        mouth_y = head_y + 50
        mouth_width = 40
        mouth_height = int(20 * self.mouth_openness)
        
        if mouth_height < 5:
            # Closed mouth - smile
            pygame.draw.arc(self.screen, self.mouth_color,
                          pygame.Rect(int(mouth_x - mouth_width//2), int(mouth_y - 10),
                                    mouth_width, 20),
                          0, math.pi, 3)
        else:
            # Open mouth
            pygame.draw.ellipse(self.screen, self.mouth_color,
                              pygame.Rect(int(mouth_x - mouth_width//2), int(mouth_y - mouth_height//2),
                                        mouth_width, mouth_height))
        
        # Draw info text
        font = pygame.font.Font(None, 24)
        info_text = [
            f"Head Rotation: {self.head_rotation:.1f}",
            f"Left Eye: {self.eye_left_openness:.2f}",
            f"Right Eye: {self.eye_right_openness:.2f}",
            f"Mouth: {self.mouth_openness:.2f}",
            f"FPS: {int(self.clock.get_fps())}"
        ]
        
        for i, text in enumerate(info_text):
            text_surface = font.render(text, True, (0, 0, 0))
            self.screen.blit(text_surface, (10, 10 + i * 25))
        
        # Instructions
        instructions = font.render("Press 'Q' to quit | OpenCV Face Tracking", True, (100, 100, 100))
        self.screen.blit(instructions, (10, self.screen_height - 30))
        
        pygame.display.flip()
    
    def run(self):
        """Main loop"""
        print("\n=== VTuber System Starting ===")
        print("Controls:")
        print("- Q: Quit")
        print("- ESC: Quit")
        print("\nMengikuti gerakan wajah Anda...")
        print("Pastikan wajah Anda terlihat jelas di webcam!\n")
        
        running = True
        frame_count = 0
        
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                        running = False
            
            # Capture frame from webcam
            ret, frame = self.cap.read()
            
            if ret:
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Detect face features
                features = self.detect_features(frame)
                
                # Update avatar parameters
                self.update_avatar_parameters(features)
                
                # Show webcam feed
                cv2.imshow('Webcam Feed (Press Q to close)', frame)
                
                frame_count += 1
            else:
                print("⚠ Cannot read from webcam")
            
            # Draw avatar
            self.draw_avatar()
            
            # Control frame rate
            self.clock.tick(30)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                running = False
        
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        self.cap.release()
        cv2.destroyAllWindows()
        pygame.quit()
        print("\n=== VTuber System stopped ===")

def main():
    try:
        vtuber = VTuberSystem()
        vtuber.run()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"\n⚠ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
