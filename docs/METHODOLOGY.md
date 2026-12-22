# Methodology & System Architecture

Vigil addresses four core constraints of remote, off-grid perimeter monitoring: **battery endurance**, **idle sensor leakage**, **single-sensor false alarms**, and **RF signature minimization**.

## 1. System Architecture

The system splits sensing and supervision across an edge-processing node and a local command gateway linked over a **435 MHz LoRa** channel (operating within the unlicensed 433 MHz ISM band using Chirp Spread Spectrum modulation):

- **Edge Field Node (`node/main.py`):** Runs on a Raspberry Pi Pico (MicroPython). All sensor reads and threat classification execute locally so the radio remains silent until a confirmed threat occurs.
- **Command Gateway (`controller/main.py`):** Runs on a Raspberry Pi 4B (Python 3). Reads the physical arm/disarm switch, transmits `NODE_ON` / `NODE_OFF` control packets, displays live alerts on an I2C SSD1306 OLED, and appends every command and alert to `defense_node_records.csv`.

![System Workflow](../assets/workflow_system.png)

## 2. Low-Side Hardware Power Gating

Leaving PIR, radar, and op-amp circuits powered in software idle still drains a battery pack over multi-week deployments. Vigil uses a **BC107B NPN transistor** wired as a low-side power gate on the sensor array's ground path (driven by Pico `GPIO 22`, referenced as `mosfet` in `node/main.py`):

- **Disarmed (`GPIO 22 = LOW`):** The BC107B enters **cutoff**, physically severing the ground return path (floating ground) and forcing idle sensor current draw to zero.
- **Armed (`GPIO 22 = HIGH`):** Upon receiving `NODE_ON`, the Pico drives the BC107B into **saturation** (microsecond-scale transition), anchoring ground and powering the sensor array, followed by a 2-second PIR stabilization delay (`time.sleep(2)`).

**Layout considerations:** Keep the BC107B close to the sensor array's ground point with short ground traces, shielded wiring, and physical separation from the 435 MHz RF lines to minimize switching noise on the analog seismic channel.

## 3. Duty-Cycled LoRa Polling

To solve the idle-listening energy trap, the disarmed node alternates between deep sleep and a brief receive window:

| Parameter | Value | Purpose |
| :--- | :--- | :--- |
| `LISTEN_WINDOW` | `0.2 s` (`200 ms`) | SX1278 enters `RX` mode to capture `NODE_ON` command |
| `SLEEP_WINDOW` | `1.8 s` | SX1278 enters `SLEEP` mode (`lora.set_mode_sleep()`) |
| **Cycle Period** | `2.0 s` (10% active window) | Cuts radio power consumption by **>75%** |
| **Carrier Frequency** | `435.0 MHz` | Long-range, high-sensitivity SX1278 LoRa link |

## 4. Multi-Modal Sensor Fusion & Threat Classification

Single-sensor PIR setups trigger excessively under sunlight shifts, wind, and moving foliage. Vigil cross-checks three complementary modalities:

1. **HC-SR501 PIR (`GPIO 15`):** Detects infrared heat signatures in open brush.
2. **RCWL-0516 Microwave Radar (`GPIO 14`):** Uses Doppler shift to confirm physical movement through foliage and non-metallic barriers.
3. **35 mm Piezoelectric Disc + LM358 (`ADC 26`):** Measures ground seismic vibrations sampled via the Pico's ADC (`piezo.read_u16()`), evaluated as deviation from a midpoint bias (`PIEZO_BIAS = 32768`):

```python
vibe_diff = abs(piezo.read_u16() - PIEZO_BIAS)
```

### Decision Matrix

| Seismic Deviation (`vibe_diff`) | Motion Confirmation (`PIR` or `Radar`) | Classified Event | LoRa Alert Payload |
| :--- | :--- | :--- | :--- |
| `<= 500` | Any | Secure / Ambient Noise | *(None — radio stays silent)* |
| `> 500` and `<= 10,000` | `pir == 1` or `radar == 1` | Human Intrusion | `HUMAN_INTRUDER` |
| `> 10,000` | `pir == 1` or `radar == 1` | Heavy Vehicle / Tanker | `TANKER_DETECTED` |
| `> 10,000` | `pir == 0` and `radar == 0` | Blast / Seismic Shock | `BOMB_BLAST` |

### Sub-Workflow Diagrams

| Secure / Motion Check | Human Intrusion | Heavy Vehicle / Tanker | Blast / Seismic Event |
| :---: | :---: | :---: | :---: |
| ![Motion Workflow](../assets/workflow_motion.png) | ![Human Workflow](../assets/workflow_human.png) | ![Tanker Workflow](../assets/workflow_tanker.png) | ![Blast Workflow](../assets/workflow_blast.png) |

## 5. Hardware Pinout

### Field Node (Raspberry Pi Pico)

| Signal / Module | Pico GPIO | Interface |
| :--- | :--- | :--- |
| BC107B Power Gate Control | `GPIO 22` | Digital Output |
| HC-SR501 PIR Output | `GPIO 15` | Digital Input |
| RCWL-0516 Radar Output | `GPIO 14` | Digital Input |
| LM358 Piezo Amplifier Output | `GPIO 26` (`ADC0`) | Analog Input |
| SX1278 LoRa `MISO` / `CS` / `SCK` / `MOSI` / `RST` | `16` / `17` / `18` / `19` / `20` | SPI |

### Command Gateway (Raspberry Pi 4B)

| Signal / Module | Raspberry Pi 4B Interface | Configuration |
| :--- | :--- | :--- |
| Hardware Arm/Disarm Toggle Switch | `GPIO 21` | Input with internal `PUD_UP` (active-low) |
| 0.96" SSD1306 OLED Display | I2C Port `1` | Address `0x3C` (`luma.oled`) |
| SX1278 LoRa Module | SPI (`SX127x.board_config`) | `435.0 MHz`, `pa_select=1` |

## 6. Key Design Trade-Offs

- **LoRa (435 MHz) vs. Wi-Fi:** Wi-Fi draws high continuous current and drops rapidly over open perimeter distances; SX1278 LoRa provides long-range, high-sensitivity links with minimal RF energy per packet.
- **Hardware Power Gating vs. Software Idle:** Software sleep alone leaves analog/sensor rails drawing leakage current; BC107B low-side switching achieves true zero current draw when disarmed.
- **Duty-Cycled Polling vs. Continuous RX:** Always-on listening exhausted batteries within ~18–22 hours in early trials; the `1.8 s` sleep / `200 ms` wake schedule stabilizes power draw at >75% savings with at most a 2-second arming latency.
- **Multi-Modal Thresholds vs. Binary Triggers:** Cross-verifying PIR/radar motion against seismic deviation filters out wind, foliage, and heat-drift false positives.

## 7. Engineering Standards & References

- **Wireless PHY / RF:** LoRa Physical Layer (CSS); ISM Band 433 MHz unlicensed low-power regulations (WPC/ETSI)
- **Interfacing:** SPI (SX1278), I2C (SSD1306 OLED), 12-bit SAR ADC (RP2040)
- **Foundational Literature:** Adelantado et al. (IEEE Comm. Mag., 2017); Ye et al. (S-MAC, IEEE INFOCOM, 2002); Polastre et al. (B-MAC, ACM SenSys, 2004); Hall & Llinas (Proc. IEEE, 1997); Khaleghi et al. (Information Fusion, 2013); Centenaro et al. (IEEE Wireless Comm., 2016); Kansal et al. (ACM TECS, 2007); Augustin et al. (Sensors, 2016).
