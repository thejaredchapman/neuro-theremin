import cv2
import mediapipe as mp
import numpy as np
import sounddevice as sd
import time
import math

# --- Audio Configuration ---
SAMPLE_RATE = 44100
current_freq = 440.0  # Hz (A4)
current_vol = 0.0     # 0.0 to 1.0
phase = 0.0           # Current phase of the sine wave

def audio_callback(outdata, frames, time, status):
    """
    This function is called by the sound card whenever it needs more audio data.
    It generates a sine wave based on the global frequency and volume.
    """
    global phase, current_freq, current_vol

    if status:
        print(status)

    # Generate time array for this buffer chunk
    t = (np.arange(frames) + phase) / SAMPLE_RATE
    t = t.reshape(-1, 1)

    # Generate Sine Wave: sin(2 * pi * freq * time)
    # We use a smooth transition for frequency to avoid clicking
    # (For a simple version, we just use current_freq directly)
    wave = current_vol * np.sin(2 * np.pi * current_freq * t)

    # Fill the output buffer with our wave
    outdata[:] = wave

    # Update phase so the next chunk continues smoothly
    phase += frames
    # Keep phase small to avoid floating point errors
    phase %= SAMPLE_RATE

# --- Vision Configuration ---
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

def main():
    global current_freq, current_vol

    # Start the Audio Stream (Non-blocking)
    stream = sd.OutputStream(
        channels=1,
        callback=audio_callback,
        samplerate=SAMPLE_RATE,
        blocksize=1024 # Buffer size
    )
    stream.start()

    # Start Video Capture
    cap = cv2.VideoCapture(0)

    # Initialize Hand Tracker
    with mp_hands.Hands(
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
        max_num_hands=1
    ) as hands:

        print("\n=== Neuro-Theremin Initialized ===")
        print("Point your INDEX FINGER to play.")
        print("Vertical (Y) = Pitch")
        print("Horizontal (X) = Volume")
        print("Press 'q' to quit.\n")

        while cap.isOpened():
            success, image = cap.read()
            if not success:
                print("Ignoring empty camera frame.")
                continue

            # Flip image horizontally for a mirror effect (more intuitive)
            image = cv2.flip(image, 1)
            h, w, _ = image.shape

            # Convert to RGB for MediaPipe
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = hands.process(image_rgb)

            # Draw Hand & Update Audio
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(
                        image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    # Get Index Finger Tip coordinates (Landmark #8)
                    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]

                    # Map Y-coordinate (0 top, 1 bottom) to Frequency (Pitch)
                    # Higher position (low Y) -> Higher Pitch
                    # Lower position (high Y) -> Lower Pitch
                    # Range: 200Hz to 1000Hz
                    freq_min, freq_max = 200, 1000
                    current_freq = freq_min + (1.0 - index_tip.y) * (freq_max - freq_min)

                    # Map X-coordinate (0 left, 1 right) to Volume
                    # Left (low X) -> Quiet
                    # Right (high X) -> Loud
                    current_vol = max(0.0, min(1.0, index_tip.x))

                    # Visualize the data on screen
                    cv2.circle(image, (int(index_tip.x * w), int(index_tip.y * h)),
                               15, (0, 255, 255), -1)
                    cv2.putText(image, f"Freq: {int(current_freq)}Hz", (10, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.putText(image, f"Vol: {int(current_vol*100)}%", (10, 60),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                # Silence if no hand detected
                current_vol = 0.0

            # Show the View
            cv2.imshow('Neuro-Theremin', image)

            if cv2.waitKey(5) & 0xFF == ord('q'):
                break

    stream.stop()
    stream.close()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"An error occurred: {e}")
