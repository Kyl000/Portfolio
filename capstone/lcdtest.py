from RPLCD import *
from time import sleep
import board
import digitalio
import time
from RPLCD.i2c import CharLCD
import adafruit_matrixkeypad

lcd = CharLCD('PCF8574', address=0X27, port=1, cols=20, rows=4)
cols = [digitalio.DigitalInOut(x) for x in (board.PC7, board.PA2, board.PC3)]
rows = [digitalio.DigitalInOut(x) for x in (board.PA13, board.PA14, board.PD14, board.PC4)]
keys = ((1, 2, 3), (4, 5, 6), (7, 8, 9), ("*", 0, "#"))

keypad = adafruit_matrixkeypad.Matrix_Keypad(rows, cols, keys)
def scankeys():
    keys = keypad.pressed_keys
    if keys == [8]:
        lcd.cursor_pos = (0, 0)
        lcd.write_string('8 is pressed')
    if keys == [9]:
        lcd.cursor_pos = (0, 0)
        lcd.write_string('9 is pressed')
    time.sleep(1)
    lcd.clear()
    time.sleep(1)
    
while True:
    scankeys()
 

