# Results & Field Validation

Vigil was assembled, calibrated, and validated across lab bench tests and outdoor field trials to verify power savings, hardware power-gating behavior, multi-modal classification accuracy, and continuous forensic logging.

## 1. Hardware Prototypes

### Field Node (Raspberry Pi Pico + Solar/Battery + Sensing Suite)
The field node integrates the Raspberry Pi Pico, SX1278 435 MHz LoRa transceiver, BC107B low-side power gate, HC-SR501 PIR, RCWL-0516 microwave radar, LM358-amplified 35 mm piezoelectric disc, solar charging module, and Li-ion battery cells.

![Field Node Hardware](../assets/hardware_node.png)

### Command Gateway (Raspberry Pi 4B + LoRa + OLED + Toggle Switch)
The command gateway pairs a Raspberry Pi 4B with an SX1278 LoRa module, a `0.96"` I2C OLED display for real-time alert readouts, and a physical hardware toggle switch (`GPIO 21`) to arm or disarm the remote node.

![Controller Gateway Hardware](../assets/hardware_controller.png)

## 2. Operational Verification

| Continuous Scanning State | Armed (`NODE_ON`) Activation |
| :---: | :---: |
| ![Continuous Scanning](../assets/results_scanning.png) | ![Node On State](../assets/results_node_on.png) |

### Gateway Shell Execution
Toggling the hardware switch dispatches `CONTROL_CMD` packets (`NODE_OFF` / `NODE_ON`) over 435 MHz LoRa and immediately confirms persistence in the console output:

![Controller Shell Output](../assets/results_shell_output.png)

### Forensic CSV Audit Trail
Every command and classified perimeter alert is timestamped and logged to `defense_node_records.csv` (`Timestamp, Type, Message`) without interrupting LoRa reception. Below is a captured log from field validation showing confirmed `HUMAN_INTRUDER`, `TANKER_DETECTED`, and `BOMB_BLAST` detections:

![CSV Audit Records](../assets/results_csv_records.png)

## 3. Performance Summary

- **Duty-Cycle Energy Savings:** Transitioning from continuous listening (which drained early test batteries to instability within ~18–22 hours) to the `1.8 s` sleep / `200 ms` wake cycle reduced node radio power consumption by **over 75%**.
- **Zero Idle Sensor Leakage:** Driving the BC107B NPN transistor into cutoff while disarmed physically floated the sensor ground, eliminating idle current drain, while cutoff-to-saturation transitions occurred in microseconds upon arming.
- **False-Alarm Suppression:** Requiring seismic confirmation (`> 500` deviation for humans; `> 10,000` for vehicles/blasts) alongside PIR/Doppler radar eliminated environmental false triggers from wind, foliage, and ambient heat shifts.
- **Through-Obstacle Detection:** In outdoor trials, the RCWL-0516 microwave radar reliably detected movement through brush and wooden barriers where line-of-sight PIR alone was obstructed.
- **Continuous Logging Stability:** 24-hour continuous logging tests confirmed corruption-free CSV writes on the Raspberry Pi 4B even under rapid alert bursts, supporting multi-week off-grid operation with solar recharge.
