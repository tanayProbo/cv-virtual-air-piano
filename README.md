# CV Virtual Air Piano

![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-5C3EE8?logo=opencv&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

> **Optical 8-key virtual piano overlay triggered by motion across keyboard zones.**

Category: **Interactive Games & Gesture Apps**

## Features

- C-major octave (C D E F G A B C) rendered across the top frame
- Highlights active pressed keys with live motion intensity
- Displays current triggered note name on screen

## Installation

```bash
git clone https://github.com/tanayProbo/cv-virtual-air-piano.git
cd cv-virtual-air-piano
pip install -r requirements.txt
```

## Usage

Run with live webcam:

```bash
python main.py
```

Run with an image or video file:

```bash
python main.py --input path/to/video_or_image
```

Run in built-in synthetic demo mode (no webcam required):

```bash
python main.py --demo --save-frame output.png --max-frames 30
```

## Controls

- Move over any key to trigger notes
- `q` or `Esc`: Quit
- `s`: Save a snapshot PNG

## Tech Stack

- Python 3
- OpenCV (`cv2`)
- NumPy

## License

MIT © 2026 [tanayProbo](https://github.com/tanayProbo)
