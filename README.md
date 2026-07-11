## Range-Doppler Processing for Gesture Recognition
 
**Student:** Dimitrios Stamatis  
 
---
 
### Description
 
This project implements the classic FMCW radar signal processing chain in MATLAB to compute **range-Doppler matrices** from raw data. The resulting range-Doppler matrices are used to visually distinguish different hand and finger gestures (e.g. swipes, closing the hand, virtual sliders).
 
---

### Range-Doppler maps per gesture

All 40 frames at 10 frames per second, about three times slower than real time.

<table>
  <tr>
    <td align="center">Swipe left to right<br><img src="figures/horizontal-swipe-left-right.gif" width="360"></td>
    <td align="center">Swipe right to left<br><img src="figures/horizontal-swipe-right-left.gif" width="360"></td>
  </tr>
  <tr>
    <td align="center">Swipe up<br><img src="figures/vertical-swipe-up.gif" width="360"></td>
    <td align="center">Swipe down<br><img src="figures/vertical-swipe-down.gif" width="360"></td>
  </tr>
  <tr>
    <td align="center">Virtual slider up<br><img src="figures/virtual-slider-up.gif" width="360"></td>
    <td align="center">Virtual slider down<br><img src="figures/virtual-slider-down.gif" width="360"></td>
  </tr>
  <tr>
    <td align="center">Closing hand<br><img src="figures/closing-hand.gif" width="360"></td>
    <td></td>
  </tr>
</table>

### Velocity over time

![Velocity over time for all seven gestures](figures/velocity_over_time.png)

Each panel sums the range-Doppler maps of one gesture over range, frame by frame. Swipe up moves to positive velocities, and swipe down comes from negative ones. The sliders and the closing hand move less, so they stay close to 0 m/s. The line at 0 m/s comes from static reflections.

---
 
### Dataset
 
The raw data is located in `m_data/` as `.mat` files, one file per gesture:
 
- `closing-hand.mat`
- `horizontal-swipe-left-right.mat`
- `horizontal-swipe-right-left.mat`
- `vertical-swipe-down.mat`
- `vertical-swipe-up.mat`
- `virtual-slider-down.mat`
- `virtual-slider-up.mat`

Each file contains a variable `raw` with dimensions `[Frames, Chirps, Samples, Channels] = [40, 32, 32, 3]`. Only one of the three receive channels is used for processing.
 
Sensor parameters (see `m_data/settings.txt`), recorded with the Infineon **BGT60TR13C**:

- Frequency 58.0–63.0 GHz (FMCW, 1 transmit and 3 receive antennas)
- 32 chirps per frame, 32 samples per chirp, 28.3 frames per second
- Range resolution 3.5 cm, max range 0.56 m
- Velocity resolution 0.068 m/s, max velocity ±1.09 m/s
 
---
 
### Project Structure
 
```
DSP_RADAR/
├── radar.m              # Main script: processing & visualization
├── radar_figures.py     # Figures and GIFs for this README (Python, AI-generated)
├── m_data/
│   ├── settings.txt     # Sensor/recording parameters
│   └── *.mat            # Raw data per gesture
└── figures/
    ├── velocity_over_time.png
    └── *.gif            # Range-Doppler maps per gesture
```
 
---
 
### Required Software
 
* MATLAB
* Signal Processing Toolbox (for `hann`)
* For `radar_figures.py`: Python with `numpy`, `scipy` and `matplotlib`

Setup: clone or download the repository and open it in MATLAB.
 
---
 
### Usage
 
1. Open `radar.m` in MATLAB
2. In line 3, select the desired gesture via the `gesture_name` variable (e.g. `'closing-hand'`, `'vertical-swipe-up'`, ...)
3. Run the script
4. While running, the range-Doppler matrix is displayed frame by frame as a contour plot; at the same time, a video `<gesture_name>.avi` is generated in the current MATLAB working directory

To recreate the figures and GIFs in `figures/`, run `python radar_figures.py m_data figures`.

---
 
### Note on AI Use

`radar_figures.py` was generated with the AI assistant Claude (Anthropic). It repeats the processing steps of `radar.m` in Python and creates the figures and GIFs in `figures/`. Parts of this README were also written with its help.

---
 
### Source / Context
 
Created as part of the Radar Lab of the course *Introduction to Digital Signal Processing (IN2061)*, Chair of Robotics, Artificial Intelligence and Real-Time Systems, Technical University of Munich, SS 2026.
