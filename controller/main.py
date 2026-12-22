# ============================================================
# IMPORTS
# ============================================================
import time
import csv
import RPi.GPIO as GPIO
from datetime import datetime
from SX127x.LoRa import *
from SX127x.board_config import BOARD
from luma.oled.device import ssd1306
from luma.core.interface.serial import i2c
from luma.core.render import canvas


# ============================================================
# HARDWARE SETUP
# ============================================================
GPIO.setwarnings(False)
BOARD.setup()
BOARD.reset()

# OLED Setup
serial = i2c(port=1, address=0x3C)
device = ssd1306(serial)

# Switch Setup
SWITCH_PIN = 21
GPIO.setup(SWITCH_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)


# ============================================================
# LOGGING SETUP
# ============================================================
LOG_FILE = "defense_node_records.csv"


# ============================================================
# FUNCTION: LOG EVENT
# ============================================================
def log_event(event_type, details):
    """Saves timestamps and events to a CSV file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([timestamp, event_type, details])
    print(f"Log Saved: {timestamp} - {event_type}: {details}")


# ============================================================
# FUNCTION: UPDATE DISPLAY
# ============================================================
def update_display(msg1, msg2=""):
    with canvas(device) as draw:
        draw.rectangle(device.bounding_box, outline="white", fill="black")
        draw.text((10, 10), msg1, fill="white")
        draw.text((10, 30), msg2, fill="white")


# ============================================================
# CLASS: CONTROLLER LORA
# ============================================================
class ControllerLoRa(LoRa):
    def __init__(self, verbose=False):
        super(ControllerLoRa, self).__init__(verbose)
        self.set_mode(MODE.SLEEP)
        self.set_pa_config(pa_select=1)
        self.set_freq(435.0)

    # --------------------------------------------------------
    # RECEIVE HANDLER
    # --------------------------------------------------------
    def on_rx_done(self):
        payload = self.read_payload(nocheck=True)
        message = "".join([chr(c) for c in payload])

        # Action: Update Display and Log the alert
        update_display("ALERT DETECTED:", message)
        log_event("NODE_ALERT", message)

        self.set_mode(MODE.RXCONT)

    # --------------------------------------------------------
    # SEND COMMAND FUNCTION
    # --------------------------------------------------------
    def send_command(self, cmd):
        self.set_mode(MODE.STDBY)
        self.write_payload([ord(c) for c in cmd])

        # Action: Log the command sent
        update_display("COMMAND SENT:", cmd)
        log_event("CONTROL_CMD", cmd)

        self.set_mode(MODE.TX)
        time.sleep(0.5)

        if cmd == "NODE_ON":
            self.set_mode(MODE.RXCONT)
        else:
            self.set_mode(MODE.STDBY)


# ============================================================
# MAIN LOGIC
# ============================================================
lora = ControllerLoRa(verbose=False)
current_state = None

# ------------------------------------------------------------
# INITIALIZE CSV WITH HEADERS (IF NOT EXISTS)
# ------------------------------------------------------------
try:
    with open(LOG_FILE, 'x', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Type", "Message"])
except FileExistsError:
    pass


# ------------------------------------------------------------
# MAIN LOOP
# ------------------------------------------------------------
try:
    update_display("SYSTEM READY", "LOGGING ACTIVE")

    while True:
        switch_on = not GPIO.input(SWITCH_PIN)

        if switch_on != current_state:
            if switch_on:
                lora.send_command("NODE_ON")
            else:
                lora.send_command("NODE_OFF")
            current_state = switch_on

        time.sleep(0.2)

# ------------------------------------------------------------
# CLEANUP ON EXIT
# ------------------------------------------------------------
except KeyboardInterrupt:
    GPIO.cleanup()
    lora.set_mode(MODE.SLEEP)
