# GuardianIR: CircuitPython Crash Detection and IR Warning System

**Programmers:** Caden Hendrickson and Dylan Marozzo  
**Course:** ENSC 201-03 — Engineering Computing  
**Term:** Fall 2026  
**Platform:** Adafruit Circuit Playground Express (CPX) using CircuitPython  

---

##  Project Overview & Motivation

[GuardianIR system]<img width="975" height="731" alt="image" src="https://github.com/user-attachments/assets/ab2e41c4-b11e-40c5-b6ea-8c170fd0c82b" />


**GuardianIR** is a prototype dual-board embedded system designed to demonstrate how technology can improve safety for outdoor enthusiasts who enjoy activities like mountain biking, skiing, and hiking.

* **The Problem:** After an accident in remote or outdoor locations, individuals may be injured, stranded, or unable to call for help.
* **Our Motivation:** We want to improve safety for outdoor enthusiasts by providing automated distress signaling when manual communication is impossible.
* **Our Solution:** GuardianIR sends an automatic infrared (IR) distress signal following a severe impact crash, helping rescuers locate individuals who need assistance.
* **Our Goal:** Help people in remote areas get the attention and assistance they need during an emergency.
* **Prototype Scope Note:** While a production-grade system would be intended for mounting directly onto a user's gear or vehicle with long-range radio/IR hardware, our prototype uses two Circuit Playground Express (CPX) boards to validate the core engineering concepts—dynamic impact sensing, ambient optical filtering, and wireless signal response.

---

##  System Architecture

The project consists of two distinct hardware modules working together:

1. **Crash Transmitter Module (`sender.py` / `code.py` on Board 1):**
   * Continuously monitors 3-axis acceleration using the CPX accelerometer.
   * Subtracts static 1g gravity using an **Exponential Moving Average (EMA)** baseline filter ($0.99 \times \text{old} + 0.01 \times \text{new}$).
   * Calculates the 3D dynamic acceleration vector magnitude ($\sqrt{\Delta x^2 + \Delta y^2 + \Delta z^2}$).
   * Triggers when dynamic force exceeds the crash threshold ($\ge 17.88\text{ m/s}^2$, derived from a 10 mph impact over 0.25 s).
   * Latches into an alarm state, flashing orange NeoPixels `(255, 102, 0)`, sounding an 880 Hz beep, and broadcasting encoded 56 kHz IR pulses.

2. **IR Receiver Module (`receiver.py` / `code.py` on Board 2):**
   * Listens for 56 kHz infrared signals using the onboard optical receiver.
   * Dynamically adapts to changing ambient lighting conditions (`ambient_level += (reading - ambient_level) * 0.001`).
   * Applies **hysteresis thresholding** (`DETECT_DELTA = 4`, `CLEAR_DELTA = 2`) to eliminate false alarms and rapid flickering at boundary limits.
   * Flashes blue NeoPixels `(0, 0, 127)` and plays a 440 Hz alert tone, scaling the pulse period non-blockingly from 0.60 s (slow) down to 0.15 s (fast) as proximity increases.

---

##  Repository Structure

```text
├── README.md                 # Project documentation and user guide
├── CPX_Receiver_Final_V1.py               # Complete CircuitPython code for the IR Receiver CPX
├── CPX_Sender_Final_V1.py                 # Complete CircuitPython code for the Crash Transmitter CPX
├── cpx_structure_charts.png  # Functional software structure chart
└── Caden and Dylan - Programming final project report # Comprehensive technical report (Sections 1–5)
```

---

##  Hardware Requirements

* **2× Adafruit Circuit Playground Express (CPX) Boards**
* **2× Micro-USB Cables** (data-capable for programming and power)
* **Onboard Hardware Interfaced:**
  * **3-Axis Accelerometer:** Tracks dynamic physical forces on the sender.
  * **Infrared Transmitter (`board.IR_TX`):** Emits 56 kHz encoded IR pulses on the sender.
  * **Infrared Receiver (`board.IR_RX`):** Detects 56 kHz optical pulses on the receiver.
  * **10× NeoPixel RGB LEDs:** Visual alerts (Flashing Orange for Sender, Pulsing Blue for Receiver).
  * **Piezo Speaker:** Acoustic alerts (880 Hz beep on Sender, 440 Hz tone on Receiver).
  * **Slide Switch:** Master hardware ON/OFF safety cutoff on both boards.
  * **Red Status LED (`board.L`):** Hardware monitoring indicator.

---

##  Required CircuitPython Libraries

Ensure CircuitPython (v8.x or later) is loaded on both CPX boards. Copy the following modules from the **Adafruit CircuitPython Library Bundle** into the `lib/` directory of each `CIRCUITPY` drive:

* `adafruit_circuitplayground/` — High-level hardware abstraction layer (`cp`).
* `adafruit_irremote.mpy` — Infrared signal encoding and packet transmission (`GenericTransmit`).
* `pulseio` & `board` — Microcontroller core hardware interface packages.

---

##  Testing and Verification

The system was physically verified on CPX hardware across normal operations and real-world edge cases:

| Test Type | Description | Expected Result | Actual Result |
| :---: | :--- | :--- | :--- |
| **Normal** | With the sender switch on, we roll the car into the wall | check_for_crash() returns True. The sender latches the alarm state, flashes yellow at 0.25s intervals, plays a beeping sound, and turns on the IR signal. | **PASS**: The sender detected the deceleration impact immediately and started flashing yellow lights, playing a beeping noise, and continuously transmitting IR signals. The receiver synchronized with the Sender and started flashing blue  |
| **Edge** | With the sender switch on, we gently shook the board and tapped it to simulate rough driving. | The dynamic acceleration remains below the threshold of (17.88 m/s²) and returns False, and no false alarms are triggered.| **PASS**: Light bumps were ignored without false alarms, whereas rough terrain exceeded the threshold and triggered the crash alarm. (A fix would be to raise the threshold)| 
| **Edge** | While the Sender is actively broadcasting a crash alarm, place a paper or hand barrier directly between the Sender and Receiver. | Physical obstacles block the IR pulses. The Receiver’s signal delta drops to 0, signal_detect becomes False, and blue lights/tones turn off. | **PASS**: Placing a barrier between the boards blocked the IR signal, causing the receiver to immediately stop flashing and turn off its alert tone |

---

##  Current Limitations & Future Improvements

* **Current Limitation:** The physical communication range of the onboard CPX IR LEDs and receiver sensors is restricted to ~1–2 meters under direct line-of-sight.
* **Future Enhancements:**
  1. **External High-Power IR Hardware:** Integrating transistor-driven external IR LED arrays to extend optical range across outdoor distances.
  2. **RF Radio Communication:** Supplementing IR with 2.4 GHz RF radio transceivers (e.g., nRF24L01) or LoRa for long-range, non-line-of-sight signaling.
  3. **GPS Telemetry:** Adding a GPS module and microSD card logger for emergency location tagging during collisions.

---

##  How to Run the Program

1. **Sender Setup:** Copy `sender.py` to Board 1's `CIRCUITPY` drive and rename it to `code.py`. Slide the switch **ON** (red LED turns on).
2. **Receiver Setup:** Copy `receiver.py` to Board 2's `CIRCUITPY` drive and rename it to `code.py`. Slide the switch **ON** (red LED turns on).
3. **Operation:** Position boards in line-of-sight within 1–2 meters. Tap or decelerate the Sender board to trigger the crash alert. Moving the boards closer increases Receiver pulsing speed. Slide switch **OFF** at any time to instantly silence audio and turn off LEDs.

---

##  Authors & Acknowledgments

Developed by **Caden Hendrickson** and **Dylan Marozzo** for **ENSC 201-03 (Fall 2026)**. Special thanks to Adafruit and the CircuitPython open-source community for driver libraries.


**Scope of AI Assistance:**
* **Accelerometer Logic &:** Assisting with the mathematical formulation for 3D dynamic acceleration vector magnitude and Exponential Moving Average (EMA) baseline gravity filtering.
* **Function Documentation:** Structuring and writing concise function descriptions, docstrings, and code comments for `sender.py` and `receiver.py`.
* **Grammar & Proofreading:** Cleaning up grammar, refining text clarity, and formatting markdown tables for the final technical report and documentation.
* **Human Verification & Authorship:** All software logic, mathematical threshold constants, hardware configurations, and test edge cases were reviewed, deployed, and physically verified on the CPX hardware by the project team.
