# Vigil

**Autonomous, Solar-Powered Multi-Modal LoRa Perimeter Surveillance Node**

`Embedded Networking · IoT · Autonomous Sensing & Robotics`

Vigil is an off-grid perimeter intrusion detection and classification system built around a dual-node architecture: a solar-assisted **Raspberry Pi Pico** field node running MicroPython and a **Raspberry Pi 4B** command gateway running Python 3. It combines hardware low-side power gating, duty-cycled 435 MHz LoRa communication, and multi-modal edge sensor fusion (PIR + Doppler microwave radar + amplified seismic piezoelectric sensing) to classify threats locally while cutting idle power consumption by over 75%.

![End-to-End System Workflow](assets/workflow_system.png)

![Node Design](assets/vigil-node.png)

![Controller Design](assets/vigil-controller.png)

## Key Engineering Highlights

- **Duty-Cycled LoRa Polling (>75% Power Reduction):** While disarmed, the field node keeps its SX1278 LoRa radio in deep sleep for `1.8 s` and wakes for a `200 ms` receive window to listen for gateway commands (`NODE_ON`), maintaining an ultra-low RF footprint.
- **Zero-Leakage Hardware Power Gating:** A **BC107B NPN transistor** acts as a low-side ground switch controlled by Pico `GPIO 22`. In cutoff, the sensor array's ground floats, eliminating idle leakage current; in saturation, ground is anchored in microseconds to bring the sensing suite online.
- **Edge Multi-Modal Threat Classification:** Rather than relying on noisy single-sensor triggers, the Pico fuses an **HC-SR501 PIR**, an **RCWL-0516 Doppler Microwave Radar**, and an **LM358-amplified 35 mm piezoelectric sensor** to distinguish `HUMAN_INTRUDER`, `TANKER_DETECTED`, and `BOMB_BLAST` events locally.
- **Real-Time Operator Feedback & Forensic Audit Trail:** The Raspberry Pi 4B gateway provides a physical hardware arm/disarm switch (`GPIO 21`), live threat readout on a `0.96"` I2C SSD1306 OLED display, and timestamped persistent logging to `defense_node_records.csv`.

## System Prototypes

| Field Node (Raspberry Pi Pico) | Command Gateway (Raspberry Pi 4B) |
| :---: | :---: |
| ![Field Node Prototype](assets/hardware_node.png) | ![Controller Prototype](assets/hardware_controller.png) |

## Repository Structure

```text
vigil/
├── README.md
├── requirements.txt
├── .gitignore
├── controller/
│   └── main.py                 # Raspberry Pi 4B gateway (LoRa RX/TX, OLED, switch, CSV logger)
├── node/
│   └── main.py                 # Raspberry Pi Pico MicroPython firmware (duty cycle, power gate, fusion)
├── docs/
│   ├── methodology.md          # System architecture, pinout, power gating & classification logic
│   ├── results.md              # Hardware validation, OLED states, shell logs & CSV audit records
│   └── future_work.md          # TinyML edge models, LoRa mesh, adaptive sleep, AES-256 & FHSS
└── assets/                     # Extracted architecture flowcharts, hardware photos & test captures
```

## Hardware Stack

| Subsystem | Component | Role |
| :--- | :--- | :--- |
| **Edge MCU** | Raspberry Pi Pico (RP2040) | Local sensor fusion, duty-cycle scheduling, power-gate control |
| **Gateway SBC** | Raspberry Pi 4B | Operator command hub, LoRa transceiver host, CSV forensic logger |
| **RF Link** | Semtech SX1278 (435 MHz LoRa) | Long-range, low-power Chirp Spread Spectrum wireless bridge |
| **Power Gate** | BC107B NPN Transistor | Low-side ground switching (cutoff = zero idle sensor drain) |
| **Motion / Thermal** | HC-SR501 PIR Sensor | Passive infrared human heat-signature detection |
| **Motion / Radar** | RCWL-0516 Microwave Radar | Doppler motion detection through brush and non-metallic barriers |
| **Seismic** | 35 mm Piezoelectric Disc + LM358 | Soil vibration sensing and analog signal amplification (12-bit ADC) |
| **Operator UI** | 0.96" SSD1306 I2C OLED + Toggle Switch | Real-time threat status display and physical arm/disarm control |
| **Field Power** | Solar Panel + Li-ion Battery Pack | Off-grid energy harvesting for multi-week autonomous operation |

## Quick Start

### 1. Field Node (Raspberry Pi Pico — MicroPython)
1. Flash MicroPython onto the Raspberry Pi Pico and copy the `ulora` library (`ulora.py`) to the board.
2. Wire the SX1278 (SPI), BC107B power gate (`GPIO 22`), HC-SR501 (`GPIO 15`), RCWL-0516 (`GPIO 14`), and LM358 piezo output (`ADC 26`) as detailed in [docs/METHODOLOGY.md](docs/METHODOLOGY.md).
3. Upload `node/main.py` to the Pico root directory so it launches automatically on boot.

### 2. Command Gateway (Raspberry Pi 4B — Python 3)
1. Enable **SPI** and **I2C** via `sudo raspi-config`.
2. Install Python dependencies and the `pySX127x` LoRa driver:
   ```bash
   pip install -r requirements.txt
   ```
3. Connect the SX1278 module (SPI), SSD1306 OLED (I2C port `1`, address `0x3C`), and hardware toggle switch (`GPIO 21` with internal pull-up).
4. Start the gateway controller:
   ```bash
   python3 controller/main.py
   ```

## Documentation

- **[Methodology & Architecture](docs/METHODOLOGY.md)** — Hardware pinout, low-side transistor power gating, LoRa duty-cycling, sensor fusion decision tree, and design trade-offs.
- **[Results & Validation](docs/RESULTS.md)** — Prototype builds, field test states, controller shell logs, and CSV forensic audit records.
- **[Future Work](docs/FUTURE_WORK.md)** — Roadmap for TinyML seismic classification, multi-hop LoRa mesh networking, adaptive sleep, AES-256/FHSS security, and 8×8 thermal imaging.

## Author
Manu Sharma
