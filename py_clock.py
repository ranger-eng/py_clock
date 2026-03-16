import time
import board
from adafruit_ht16k33.segments import BigSeg7x4

# Initialize I2C and display
i2c = board.I2C()
display = BigSeg7x4(i2c, address=0x70, auto_write=False)

display.brightness = 0.1
display.blink_rate = 0  # turn off hardware blink

blink_val = True
def blink_bottom_left(display, current_value):
    current_value = not current_value
    print(current_value)
    display.bottom_left_dot = current_value
    return current_value

while True:
    now = time.localtime()
    hour = now.tm_hour
    minute = now.tm_min

    disp_hour = hour

    # 12-hour format
    if hour == 0:
        disp_hour = 12
    elif hour > 12:
        disp_hour -= 12

    # Display as HH:MM
    display.print(f"{disp_hour:02d}:{minute:02d}")

    # pm indicator
    if hour >= 12:
        display.top_left_dot = True
    else:
        display.top_left_dor = False

    display.show()

    time.sleep(1)
    
