# GuardianIR: CircuitPython Crash Detection and IR Warning System

**Programmers:** Caden Hendrickson and Dylan Marozzo

**Course:** ENSC 201-03 — Programming for Engineers

**Term:** Fall 2026

**Platform:** Adafruit Circuit Playground Express (CPX) using CircuitPython

---

## Project Overview &amp; Motivation

**GuarduanIR** is a demo dual-board embedded system designed to demonstrate how technology can improve safety for outdoor enthusiasts who enjoy activities like mountain biking, skiing, and hiking.

* **The Problem:** After an accident in remote or outdoor locations, individuals may be injured, stranded, or unable to call for help.
* **Our Motivation:** We want to improve safety for outdoor enthusiasts by providing automated distress signaling when manual communication is impossible.
* **Our Solution:** GuardianIR sends an automatic infrared (IR) distress signal following a severe impact crash, helping rescuers locate individuals who need assistance.
* **Our Goal:** Help people in remote areas get the attention and assistance they need during an emergency.
* **Prototype Scope Note:** While a production-grade system would be intended for mounting directly onto a user's gear or vehicle with long-range radio/IR hardware, our prototype uses two Circuit Playground Express (CPX) boards to validate the core engineering concepts—dynamic impact sensing, ambient optical filtering, and wireless signal response.

---

* ## System Architecture

* The project consists of two distinct hardware module working together:

1. **Crash Transmitter Module (`sender.py` / `code.py` on Board 1):**
   * Continuously monitors 3-axis acceleration using the CPX accelerometer.
   * Subtracts static 1g gravity using an **Exponential Moving Average (EMA)** baseline filter (\\(0.99 \times \text{old} + 0.01 \times \text{new}\\)).
   * Calculates the 3D dynamic acceleration vector magnitude (\\(\sqrt{\Delta x^2 + \Delta y^2 + \Delta z^2}\\)).
   * Triggers when dynamic force exceeds the crash threshold (\\(\ge 17.88\text{ m/s}^2\\), derived from a 10 mph impact over 0.25 s).
   * Latches into an alarm state, flashing orange NeoPixels `(255, 102, 0)`, sounding an 880 Hz beep, and broadcasting encoded 56 kHz IR pulses.

2. **IR Receiver Module (`receiver.py` / `code.py` on Board 2):**
   * Listens for 56 kHz infrared signals using the onboard optical receiver.
   * Dynamically adapts to changing ambient lighting conditions (`ambient_level += (reading - ambient_level) * 0.001`).
   * Applies **hysteresis thresholding** (`DETECT_DELTA = 4`, `CLEAR_DELTA = 2`) to eliminate false alarms and rapid flickering at boundary limits.
   * Flashes blue NeoPixels `(0, 0, 127)` and plays a 440 Hz alert tone, scaling the pulse period non-blockingly from 0.60 s (slow) down to 0.15 s (fast) as proximity increases.

---

## Repository Structure
'''text
├── README.md                  # Project documentation and user guide
├── CPX_Receiver_Final_V1.py   # Complete CircuitPython code for the IR Receiver CPX
├── CPX_Sender_final_V1.py     # Complete CircuitPython code for the Crash Transmitter CPX
├── cpx_structure_charts.png   # Functional software structure chart
└── Final_Technical_Report.pdf # Comprehensive technical report (Sections 1–5)
  

