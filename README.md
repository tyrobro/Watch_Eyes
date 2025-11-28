# watch_eyes

> Advanced Biometric Intruder Defense Framework

**watch_eyes** is a production-grade biometric security solution designed for macOS environments. Leveraging advanced computer vision heuristics and facial recognition algorithms, it provides robust endpoint protection by continuously verifying user identity.

This framework mitigates physical security risks by enforcing system lockout protocols when an unauthorized subject is detected within the camera's field of view.

---

## Table of Contents

- [Core Capabilities](#core-capabilities)
- [Technical Architecture](#technical-architecture)
- [System Requirements](#system-requirements)
- [Deployment](#deployment)
- [Operational Guide](#operational-guide)
- [Configuration](#configuration)
- [Security Protocol](#security-protocol)
- [License](#license)

---

## Core Capabilities

### Active Intruder Defense

The system maintains a continuous confidence score for any subject in the frame. If a face is detected that fails the Euclidean distance threshold against the registered biometric signature, the system initiates a lockout protocol.

### Ensemble Registration Logic

To ensure robustness against variable lighting conditions and pose variations, watch_eyes employs a multi-sample registration process. This creates a centroid biometric encoding derived from multiple vectors, significantly reducing false rejection rates (FRR) for the authorized user.

### Adaptive UI Overlay

Includes a non-intrusive, HUD-style overlay providing real-time telemetry, including confidence intervals, intruder warnings, and system status, designed for minimal cognitive load.

### Intelligent Debouncing

Utilizes a consecutive-frame threshold mechanism to filter out transient visual noise, ensuring that lockout actions are only triggered by confirmed unauthorized presence.

---

## Technical Architecture

The application is architected on a modular Python stack, utilizing industry-standard libraries for vision processing and linear algebra.

**Image Acquisition:** High-throughput frame capture via OpenCV (cv2)

**Preprocessing:** Real-time frame flipping, BGR-to-RGB color space conversion, and resolution downscaling for optimized CPU throughput

**Feature Extraction:** Utilizes Histogram of Oriented Gradients (HOG) for face localization and a Deep ResNet (via dlib) for 128-D facial encoding generation

**Decision Engine:**
- *Authentication:* Calculates the Euclidean distance between the live vector and the stored owner vector
- *Heuristics:* Implements debouncing logic (consecutive_intruder_frames) to confirm threat persistence before triggering executive actions

---

## System Requirements

| Component | Requirement |
|-----------|-------------|
| **Operating System** | macOS 11.0 (Big Sur) or higher |
| **Architecture** | Intel (x86_64) or Apple Silicon (arm64) |
| **Hardware** | Integrated or external webcam |
| **Runtime** | Python 3.9+ |

---

## Deployment

### 1. Repository Cloning

Establish a local copy of the codebase:

```bash
git clone https://github.com/tyrobro/Watch_Eyes.git
cd watch_eyes
```

### 2. Dependency Resolution

This project relies on dlib for machine learning operations. Ensure CMake is available for compilation.

```bash
# Install build tools
brew install cmake

# Install Python requirements
pip install opencv-python face_recognition numpy
```

---

## Operational Guide

### Initialization

Execute the entry point script to initialize the security daemon:

```bash
python3 face_lock_final.py
```

> **Note:** Ensure terminal permissions are granted for Camera access via System Preferences.

### Registration Phase

Upon startup, the system enters **Enrollment Mode**.

1. Align the subject's face within the capture region
2. Press `SPACE` to capture a biometric sample
3. Repeat for a total of 3 samples to complete the ensemble generation

### Monitoring Phase

The system will transition to **Active Monitoring**.

- **Status Green:** Authorized user detected. System Secure.
- **Status Amber:** No subject detected. Monitoring active.
- **Status Red:** Unauthorized subject detected. Lockout protocol armed.

**Controls:**
- `Q` — Terminate the daemon
- `R` — Re-initiate Enrollment Mode

---

## Configuration

System parameters can be tuned within the `SecuritySystem` class constructor (`__init__`) to match specific security policies.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lockout_time` | 5 | Duration (seconds) of non-owner presence before arming lockout |
| `confidence_threshold` | 0.6 | Euclidean distance tolerance. Lower values indicate stricter matching |
| `intruder_threshold` | 3 | Number of consecutive frames required to confirm an intruder |

---

## Security Protocol

For watch_eyes to function as a security control, the host OS must be configured to require authentication immediately upon display sleep.

1. Navigate to **System Settings > Lock Screen**
2. Set "Require password after screen saver begins or display is turned off" to **Immediately**

---

## License

Copyright © 2025. This software is released under the MIT License.  
See the [LICENSE](LICENSE) file for full terms and conditions.

---

<div align="center">

[Report Bug](https://github.com/tyrobro/Watch_Eyes/issues) • [Request Feature](https://github.com/tyrobro/Watch_Eyes/issues)

</div>
