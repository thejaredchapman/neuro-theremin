# Neuro-Theremin: Touchless AI Music

Welcome to the **Neuro-Theremin**. This is a project that feels like magic.

You will build a **touchless musical instrument**.
Using Computer Vision (MediaPipe) and Signal Processing (NumPy/SoundDevice), your webcam will track your hand in 3D space and convert its position into real-time audio frequencies.

## The Concept

This project merges two distinct fields of AI engineering:
1.  **Computer Vision (CV)**: Understanding where objects (your hand) are in an image.
2.  **Digital Signal Processing (DSP)**: Generating raw audio waves from mathematical formulas.

## How It Works

1.  **Vision Loop**: The camera sees your hand. The AI model detects your **Index Finger Tip**.
    -   **Y-Axis (Up/Down)** controls **Pitch** (High vs. Low notes).
    -   **X-Axis (Left/Right)** controls **Volume** (Loud vs. Quiet).
2.  **Audio Loop**: A high-performance audio callback generates a sine wave thousands of times per second based on the current Pitch/Volume.

## Setup Instructions

### 1. Install Dependencies
You'll need `portaudio` (system library) and Python packages.

**macOS (Homebrew):**
```bash
brew install portaudio
pip install -r requirements.txt
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get install libportaudio2
pip install -r requirements.txt
```

**Windows:**
```bash
pip install -r requirements.txt
```
*(Windows usually handles portaudio automatically via pip wheels)*

### 2. Run the Instrument
```bash
python main.py
```

### 3. How to Play
-   Hold your **Right Hand** up to the camera.
-   Point your **Index Finger**.
-   Move up/down to change the note.
-   Move left/right to change the volume.
-   Press `q` to quit.

## The Math Behind the Music
The sound you hear is a **Sine Wave**:
`y(t) = Amplitude * sin(2 * PI * Frequency * t)`

Your hand position dynamically updates `Amplitude` and `Frequency` in real-time, 44,100 times per second!
