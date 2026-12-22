# ============================================================
# IMPORTS
# ============================================================
import machine
import time
from ulora import LoRa, SPIConfig


# ============================================================
# THRESHOLDS & TIMING CONFIGURATION
# ============================================================
PIEZO_BIAS = 32768
HUMAN_THRESH = 500
TANKER_THRESH = 10000

LISTEN_WINDOW = 0.2   # 200 ms listening for "ON"
SLEEP_WINDOW = 1.8    # 1.8 s deep sleep for power saving


# ============================================================
# HARDWARE SETUP
# ============================================================
mosfet = machine.Pin(22, machine.Pin.OUT)
mosfet.value(0)

pir = machine.Pin(15, machine.Pin.IN)
radar = machine.Pin(14, machine.Pin.IN)
piezo = machine.ADC(26)


# ============================================================
# LORA CONFIGURATION
# ============================================================
LORA_CONF = SPIConfig(res=20, cs=17, sck=18, mosi=19, miso=16)
lora = LoRa(LORA_CONF, frequency=435)

system_active = False


# ============================================================
# FUNCTION: SEND ALERT
# ============================================================
def send_alert(msg):
    print(f"ALERT: Sending {msg}")
    lora.send(msg)
    lora.set_mode_rx()   # Return to RX mode after sending


# ============================================================
# MAIN DUTY-CYCLE LOOP
# ============================================================
print("Node entry: Starting Duty-Cycle Mode...")

while True:

    # --------------------------------------------------------
    # POWER SAVING MODE (SYSTEM INACTIVE)
    # --------------------------------------------------------
    if not system_active:
        lora.set_mode_rx()
        start_listen = time.ticks_ms()

        # Listen for "NODE_ON" command
        while time.ticks_diff(time.ticks_ms(), start_listen) < (LISTEN_WINDOW * 1000):
            if lora.received_packet():
                payload = lora.recv()
                if payload == b"NODE_ON":
                    print("Command Recv: ARMING SYSTEM")
                    mosfet.value(1)
                    system_active = True
                    time.sleep(2)   # PIR warm-up delay
                    break

        # If still inactive -> go to sleep
        if not system_active:
            lora.set_mode_sleep()
            time.sleep(SLEEP_WINDOW)

    # --------------------------------------------------------
    # ACTIVE SENSING MODE (SYSTEM ARMED)
    # --------------------------------------------------------
    else:
        # Check for "NODE_OFF" command
        if lora.received_packet():
            payload = lora.recv()
            if payload == b"NODE_OFF":
                print("Command Recv: DISARMING SYSTEM")
                mosfet.value(0)
                system_active = False
                continue

        # ---------------- SENSOR LOGIC ----------------
        vibe_diff = abs(piezo.read_u16() - PIEZO_BIAS)
        pir_state = pir.value()
        radar_state = radar.value()

        # Tanker / Blast Detection
        if vibe_diff > TANKER_THRESH:
            if pir_state == 1 or radar_state == 1:
                send_alert("TANKER_DETECTED")
            else:
                send_alert("BOMB_BLAST")
            time.sleep(2)

        # Human Intruder Detection
        elif (pir_state == 1 or radar_state == 1) and vibe_diff > HUMAN_THRESH:
            send_alert("HUMAN_INTRUDER")
            time.sleep(1)

        # Small delay to stabilize readings
        time.sleep(0.1)
