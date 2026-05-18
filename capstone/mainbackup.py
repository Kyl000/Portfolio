#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#  main.py
#  
#  Copyright 2023 root <root@orangepipc>
#  
#  This program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2 of the License, or
#  (at your option) any later version.
#  
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#  
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA 02110-1301, USA.
#  
#  
import OPi.GPIO as GPIO
import time
import json
import board
from RPLCD import *
from time import sleep
from RPLCD.i2c import CharLCD
import digitalio
import adafruit_matrixkeypad

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

keypad_channels = [13,13,110,68,71,2,67]
GPIO.setup(keypad_channels, GPIO.IN)

lcd = CharLCD('PCF8574', address=0X27, port=1, cols=20, rows=4)
cols = [digitalio.DigitalInOut(x) for x in (board.PC7, board.PA2, board.PC3)]
rows = [digitalio.DigitalInOut(x) for x in (board.PA13, board.PA14, board.PD14, board.PC4)]
keys = ((1, 2, 3), (4, 5, 6), (7, 8, 9), ("*", 0, "#"))
keypad = adafruit_matrixkeypad.Matrix_Keypad(rows, cols, keys)

# set global variables used
update = 1 # causes LCD to be updated while set to 1
mlevel = 1 # current menu level
blevel = 1 # last menu level

        
def level1():
    #main menu
    lcd.cursor_pos = (0, 5)
    lcd.write_string("Main Menu")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Live Data")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Manual Control")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Settings")
        
    
def level2():
    #sub menu 
    lcd.cursor_pos = (0, 5)
    lcd.write_string("Live Data")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Sensor 1")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Sensor 2")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Sensor 3")
    
def level3():
    #sub menu 
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Manual Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Valve 1")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Valve 2")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Valve 3")
    
def level4():
    #sub menu
    lcd.cursor_pos = (0, 5)
    lcd.write_string("Settings")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Calibration")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Target Moisture")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Weather")
    
def level5():
    #sub menu 
    lcd.cursor_pos = (0, 1)
    lcd.write_string("Sensor 1 Live Data")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("Soil Moisture: WIP")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("Water Usage: WIP")
    
def level6():
    #sub menu 
    lcd.cursor_pos = (0, 1)
    lcd.write_string("Sensor 2 Live Data")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("Soil Moisture: WIP")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("Water Usage: WIP") 
    
def level7():
    #sub menu 
    lcd.cursor_pos = (0, 1)
    lcd.write_string("Sensor 3 Live Data")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("Soil Moisture: WIP")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("Water Usage: WIP")   

def level8():
    #sub menu 
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Valve 1 Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Open")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Metering")

def level9():
    #sub menu 
    lcd.write_string("Valve 2 Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Open")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Metering")

def level10():
    #sub menu 
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Valve 3 Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Open")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Metering")
    
def level11():
    #sub menu 
    lcd.cursor_pos = (0, 4)
    lcd.write_string("Calibration")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Soil Sensors")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Flow Meter")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Weather Data")

def level12():
    #sub menu 
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Target Moisture")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Sensor 1")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Sensor 2")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Sensor 3")

def level13():
    #sub menu 
    lcd.cursor_pos = (0, 1)
    lcd.write_string("Mangooooo")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("Mangooooo")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("Mangooooo")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("Mangooooo")

def option1(channel):
    global mlevel, update, blevel
    blevel = mlevel
    mlevel = (mlevel*3)-1
    if mlevel > 11:
        mlevel = int((mlevel+1)/3)
        blevel = int((mlevel+1)/3)
    update = 1
    
    
def option2(channel):
    global mlevel, update, blevel
    blevel = mlevel  
    mlevel = (mlevel*3)
    if mlevel > 12: 
        mlevel = int(mlevel/3)
        blevel = int(mlevel/3)
    update = 1 

def option3(channel):
    global mlevel, update, blevel
    blevel = mlevel  
    mlevel = (mlevel*3)+1
    if mlevel > 13:
        mlevel = int((mlevel-1)/3)
        blevel = int((mlevel-1)/3)
    update = 1
    
def goback(channel):
    global mlevel, update, blevel
    mlevel = blevel
    blevel = int(mlevel/2.5)
    if blevel < 1: blevel = 1
    update = 1    


    
#loop to update menu on LCD
while True:
    
    while update ==0:
        keys = keypad.pressed_keys
        if keys == [1]:      
            option1(1)
            lcd.clear()
    
            if mlevel == 1: level1()
            if mlevel == 2: level2()
            if mlevel == 3: level3()
            if mlevel == 4: level4()
            if mlevel == 5: level5()
            if mlevel == 6: level6()
            if mlevel == 7: level7()
            if mlevel == 8: level8()
            if mlevel == 9: level9()
            if mlevel == 10: level10()
            if mlevel == 11: level11()
            if mlevel == 12: level12()
            if mlevel == 13: level13()
        if keys == [4]:
            option2(1)
            lcd.clear()
    
            if mlevel == 1: level1()
            if mlevel == 2: level2()
            if mlevel == 3: level3()
            if mlevel == 4: level4()
            if mlevel == 5: level5()
            if mlevel == 6: level6()
            if mlevel == 7: level7()
            if mlevel == 8: level8()
            if mlevel == 9: level9()
            if mlevel == 10: level10()
            if mlevel == 11: level11()
            if mlevel == 12: level12()
            if mlevel == 13: level13()
        
        if keys == [7]:
            option3(1)
            lcd.clear()
    
            if mlevel == 1: level1()
            if mlevel == 2: level2()
            if mlevel == 3: level3()
            if mlevel == 4: level4()
            if mlevel == 5: level5()
            if mlevel == 6: level6()
            if mlevel == 7: level7()
            if mlevel == 8: level8()
            if mlevel == 9: level9()
            if mlevel == 10: level10()
            if mlevel == 11: level11()
            if mlevel == 12: level12()
            if mlevel == 13: level13()
        if keys == ['*']:
            goback(1)
            lcd.clear()
    
            if mlevel == 1: level1()
            if mlevel == 2: level2()
            if mlevel == 3: level3()
            if mlevel == 4: level4()
            if mlevel == 5: level5()
            if mlevel == 6: level6()
            if mlevel == 7: level7()
            if mlevel == 8: level8()
            if mlevel == 9: level9()
            if mlevel == 10: level10()
            if mlevel == 11: level11()
            if mlevel == 12: level12()
            if mlevel == 13: level13()
            time.sleep (0.1)
        
     
    lcd.clear()
    
    if mlevel == 1: level1()
    if mlevel == 2: level2()
    if mlevel == 3: level3()
    if mlevel == 4: level4()
    if mlevel == 5: level5()
    if mlevel == 6: level6()
    if mlevel == 7: level7()
    if mlevel == 8: level8()
    if mlevel == 9: level9()
    if mlevel == 10: level10()
    if mlevel == 11: level11()
    if mlevel == 12: level12()
    if mlevel == 13: level13()
            
    update = 0
    
