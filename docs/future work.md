# Future Work

Planned next-generation upgrades for Vigil focus on edge intelligence, multi-hop networking, adaptive energy management, RF/cryptographic hardening, and higher-resolution sensing:

1. **Edge TinyML Seismic Classification:** Replace static seismic thresholds (`500` and `10,000`) with a lightweight TinyML model running on the Raspberry Pi Pico (RP2040) to classify distinct vibration signatures (footsteps, wheeled/tracked vehicles, wind, and rain) locally while keeping the 435 MHz radio silent on clutter.
2. **Multi-Hop LoRa Mesh Networking:** Extend the current star topology (single node to gateway) into a decentralized multi-hop mesh where Pico nodes relay alerts across neighbors, expanding perimeter coverage over rugged terrain.
3. **Adaptive Battery-Aware Duty Cycling:** Upgrade the fixed `1.8 s` sleep / `200 ms` wake schedule to a dynamic duty cycle that scales sleep duration based on real-time battery state-of-charge and solar harvesting conditions.
4. **Firmware Cryptographic Layering & Anti-Jamming:**
   - Encrypt currently clear-text LoRa payloads using **AES-256** (or lightweight 128-bit packet authentication) backed by a **Hardware Root of Trust / Secure Element** to prevent interception, spoofing, and replay attacks.
   - Implement **Frequency Hopping Spread Spectrum (FHSS)** across the 435 MHz band to mitigate narrowband jamming and RF interference in contested environments.
5. **Low-Power 8×8 Thermal Array Upgrade:** Replace the single-zone HC-SR501 PIR sensor with a low-power 8×8 infrared thermal array to resolve heat shapes and target profiles rather than simple binary heat motion.
6. **Automated Log Rotation & Offloading:** Add size- and entry-count-based rotation on the Raspberry Pi 4B gateway to archive, compress, prune, or securely upload historical `defense_node_records.csv` logs during extended field deployments.
