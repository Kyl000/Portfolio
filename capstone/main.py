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



#  TO-DO LIST
# * Fix target moisture decimal
# * Add keypad delay in target moisture
# * Interface relay and code
# * Interface GSM module and code
# * Azure IOT integration
# * Fix page limits
# * Fix reading percentage for valve trigger



from pyA20.gpio import gpio
from pyA20.gpio import port
from pyA20.gpio import connector
import OPi.GPIO as GPIO
import digitalio
import numpy as np
import time
import json
import board
from RPLCD import *
from time import sleep
from RPLCD.i2c import CharLCD
import adafruit_matrixkeypad
import busio
import adafruit_ads1x15.ads1115 as ADS
from adafruit_ads1x15.analog_in import AnalogIn
from time import strftime
from os.path import exists as file_exists
import threading


lcd = CharLCD('PCF8574', address=0X27, port=1, cols=20, rows=4)
gpio.init()

valve1 = port.PA7
valve2 = port.PA8
valve3 = port.PA9
gpio.setcfg(valve1, gpio.OUTPUT)
gpio.setcfg(valve2, gpio.OUTPUT)
gpio.setcfg(valve3, gpio.OUTPUT)
gpio.output(valve1, 1)
gpio.output(valve2, 1)
gpio.output(valve3, 1)


gpio.setcfg(port.PC7, gpio.INPUT)
gpio.setcfg(port.PA2, gpio.INPUT)
gpio.setcfg(port.PC3, gpio.INPUT)
gpio.setcfg(port.PA13, gpio.INPUT)
gpio.setcfg(port.PA14, gpio.INPUT)
gpio.setcfg(port.PD14, gpio.INPUT)
gpio.pullup(port.PC4, gpio.INPUT)
gpio.pullup(port.PC7, gpio.PULLUP)
gpio.pullup(port.PA2, gpio.PULLUP)
gpio.pullup(port.PC3, gpio.PULLUP)
gpio.pullup(port.PA13, gpio.PULLUP)
gpio.pullup(port.PA14, gpio.PULLUP)
gpio.pullup(port.PD14, gpio.PULLUP)
gpio.pullup(port.PC4, gpio.PULLUP)
cols = [digitalio.DigitalInOut(x) for x in (board.PC7, board.PA2, board.PC3)]
rows = [digitalio.DigitalInOut(x) for x in (board.PA13, board.PA14, board.PD14, board.PC4)]

keys = ((1, 2, 3), (4, 5, 6), (7, 8, 9), ("*", 0, "#"))
keys2 = ((1, 2, 3), (4, 5, 6), (7, 8, 9), ("*", 0, "#"))
keypad = adafruit_matrixkeypad.Matrix_Keypad(rows, cols, keys)

# set global variables used
update = 1 # causes LCD to be updated while set to 1
mlevel = 1 # current menu level
blevel = 1 # last menu level

def startup_check():
    lcd.cursor_pos = (1,8)
    lcd.write_string('Sol')
    lcd.cursor_pos = (2,5)
    lcd.write_string('Industries')
    time.sleep(3)
    auto_control1 = dict()
    auto_control1["status"] = 0
    with open('auto_control1.json', 'w') as outfile:
        json.dump(auto_control1, outfile)
    auto_control2 = dict()
    auto_control2["status"] = 0
    with open('auto_control2.json', 'w') as outfile:
        json.dump(auto_control2, outfile)
    auto_control3 = dict()
    auto_control3["status"] = 0
    with open('auto_control3.json', 'w') as outfile:
        json.dump(auto_control3, outfile)
startup_check()

def automation1():
    while True:
        with open('auto_control1.json') as json_data_file:
            auto_control1 = json.load(json_data_file)
            switch = auto_control1["status"]
        if switch == 1:   
            i2c = busio.I2C(board.SCL, board.SDA)
            ads = ADS.ADS1115(i2c)
            chan1 = AnalogIn(ads, ADS.P0)
            with open("calibration1.json") as json_data_file:
                config_data1 = json.load(json_data_file)
            # print(json.dumps(config_data))
            def percent_translation1(raw_val):
                per_val1 = abs((raw_val- config_data1["zero_saturation1"])/(config_data1["full_saturation1"]-config_data1["zero_saturation1"]))*100
                return round(per_val1, 3)
            print("----------  {:>5}\t{:>5}".format("Saturation", "Voltage\n"))
            print("SOIL SENSOR1: " + "{:>5}%\t{:>5.3f}".format(percent_translation1(chan1.value), chan1.voltage))
            time.sleep(0.1)
            config_data = dict()
            config_data["soil_moisture1"] = percent_translation1(chan1.value)
            config_data["date"] = strftime("%d/%m/%y at %I:%M%p")
            with open('moisture_data1.json', 'w') as outfile:
                json.dump(config_data, outfile)
            print('\n')
            print(config_data)
            time.sleep(0.1)
            with open('s1_target.json') as json_data_file:
                s1_target_data = json.load(json_data_file)
                vc_s1t = s1_target_data["target"]
            print(vc_s1t)
            print(str(percent_translation1(chan1.value)))
            time.sleep(0.1)
            if percent_translation1(chan1.value) > 99:
                lr1 = 99
            if percent_translation1(chan1.value) < 100:
                lr1 = percent_translation1(chan1.value)
            if vc_s1t > str(lr1):
                gpio.output(valve1, 0)
            time.sleep(0.1)
            if vc_s1t < str(lr1):
                gpio.output(valve1, 1)
        if switch == 0:
            time.sleep(0.5)                                              

def automation2():
    while True:
        with open('auto_control2.json') as json_data_file:
            auto_control2 = json.load(json_data_file)
            switch = auto_control2["status"]
        if switch == 1: 
            i2c = busio.I2C(board.SCL, board.SDA)
            ads = ADS.ADS1115(i2c)
            chan2 = AnalogIn(ads, ADS.P1)
            with open("calibration2.json") as json_data_file:
                config_data2 = json.load(json_data_file)
            # print(json.dumps(config_data))
            def percent_translation2(raw_val):
                per_val2 = abs((raw_val- config_data2["zero_saturation2"])/(config_data2["full_saturation2"]-config_data2["zero_saturation2"]))*100
                return round(per_val2, 3)
            print("----------  {:>5}\t{:>5}".format("Saturation", "Voltage\n"))
            print("SOIL SENSOR2: " + "{:>5}%\t{:>5.3f}".format(percent_translation2(chan2.value), chan2.voltage))
            time.sleep(0.1)
            config_data = dict()
            config_data["soil_moisture2"] = percent_translation2(chan2.value)
            config_data["date"] = strftime("%d/%m/%y at %I:%M%p")
            with open('moisture_data2.json', 'w') as outfile:
                json.dump(config_data, outfile)
            print('\n')
            print(config_data)
            time.sleep(0.1)
            with open('s2_target.json') as json_data_file:
                s2_target_data = json.load(json_data_file)
                vc_s2t = s2_target_data["target"]
            print(vc_s2t)
            print(str(percent_translation2(chan2.value)))                                            
            if percent_translation2(chan2.value) > 99:
                lr2 = 99
            if percent_translation2(chan2.value) < 100:
                lr2 = percent_translation2(chan2.value)
            if vc_s2t > str(lr2):
                gpio.output(valve2, 0)
            time.sleep(0.1)
            if vc_s2t < str(lr2):
                gpio.output(valve2, 1)
        if switch == 0:
            time.sleep(0.5)

def automation3():
    while True:
        with open('auto_control3.json') as json_data_file:
            auto_control3 = json.load(json_data_file)
            switch = auto_control3["status"]
        if switch == 1:
            i2c = busio.I2C(board.SCL, board.SDA)
            ads = ADS.ADS1115(i2c)
            chan3 = AnalogIn(ads, ADS.P2)
            with open("calibration3.json") as json_data_file:
                config_data3 = json.load(json_data_file)
            # print(json.dumps(config_data))
            def percent_translation3(raw_val):
                per_val3 = abs((raw_val- config_data3["zero_saturation3"])/(config_data3["full_saturation3"]-config_data3["zero_saturation3"]))*100
                return round(per_val3, 3)
            print("----------  {:>5}\t{:>5}".format("Saturation", "Voltage\n"))
            print("SOIL SENSOR3: " + "{:>5}%\t{:>5.3f}".format(percent_translation3(chan3.value), chan3.voltage))
            time.sleep(0.1)
            config_data = dict()
            config_data["soil_moisture3"] = percent_translation3(chan3.value)
            config_data["date"] = strftime("%d/%m/%y at %I:%M%p")
            with open('moisture_data3.json', 'w') as outfile:
                json.dump(config_data, outfile)
            print('\n')
            print(config_data)
            time.sleep(0.1)
            with open('s3_target.json') as json_data_file:
                s3_target_data = json.load(json_data_file)
                vc_s3t = s3_target_data["target"]
            print(vc_s3t)
            print(str(percent_translation3(chan3.value)))
            if percent_translation3(chan3.value) > 99:
                lr3 = 99
            if percent_translation3(chan3.value) < 100:
                lr3 = percent_translation3(chan3.value)
            if vc_s3t > str(lr3):
                gpio.output(valve3, 0)
            time.sleep(0.1)
            if vc_s3t < str(lr3):
                gpio.output(valve3, 1)
        if switch == 0:
            time.sleep(0.5)

auto1 = threading.Thread(target=automation1)
auto2 = threading.Thread(target=automation2)
auto3 = threading.Thread(target=automation3)
auto1.start()
auto2.start()
auto3.start()

def level1(): #main
    #main menu
    lcd.cursor_pos = (0, 5)
    lcd.write_string("Main Menu")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Live Data")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Manual Control")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Settings")
         
def level2(): # live data
    #sub menu 
    lcd.cursor_pos = (0, 5)
    lcd.write_string("Live Data")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Plant 1")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Plant 2")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Plant 3")
    
def level3(): # manual control
    #sub menu 
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Manual Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Valve 1")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Valve 2")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Valve 3")
    
def level4(): #settings
    #sub menu
    lcd.cursor_pos = (0, 5)
    lcd.write_string("Settings")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Calibration")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Target Moisture")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Automation")
    
def level5(): #s1 live
    #sub menu
    while True:
        if gpio.input(valve1) == 0:
            v1_status = "Open"
        else:
            v1_status = "Closed"
        keys = keypad.pressed_keys
        i2c = busio.I2C(board.SCL, board.SDA)
        ads = ADS.ADS1115(i2c)
        chan1 = AnalogIn(ads, ADS.P0)
        with open("calibration1.json") as json_data_file:
            config_data1 = json.load(json_data_file)
        def percent_translation1(raw_val):
            per_val1 = abs((raw_val- config_data1["zero_saturation1"])/(config_data1["full_saturation1"]-config_data1["zero_saturation1"]))*100
            return round(per_val1, 3)
        s1_data = round(percent_translation1(chan1.value),2)
        lcd.cursor_pos = (0, 1)
        lcd.write_string("Plant 1 Live Data")
        lcd.cursor_pos = (2, 0)
        lcd.write_string("Moisture:  " + f"{s1_data:06.2f}" + "%")
        lcd.cursor_pos = (3, 0)
        lcd.write_string("Valve Status: " + v1_status)
        time.sleep(0.1)
        if keys == ['*']:
            lcd.clear()
            goback(1)
            break

def level6(): #s2 live
    #sub menu 
    while True:
        if gpio.input(valve2) == 0:
            v2_status = "Open"
        else:
            v2_status = "Closed"
        keys = keypad.pressed_keys
        i2c = busio.I2C(board.SCL, board.SDA)
        ads = ADS.ADS1115(i2c)
        chan2 = AnalogIn(ads, ADS.P1)
        with open("calibration2.json") as json_data_file:
            config_data2 = json.load(json_data_file)
        def percent_translation2(raw_val):
            per_val2 = abs((raw_val- config_data2["zero_saturation2"])/(config_data2["full_saturation2"]-config_data2["zero_saturation2"]))*100
            return round(per_val2, 3)
        s2_data = round(percent_translation2(chan2.value),2)
        lcd.cursor_pos = (0, 1)
        lcd.write_string("Plant 2 Live Data")
        lcd.cursor_pos = (2, 0)
        lcd.write_string("Moisture:  " + f"{s2_data:06.2f}" + "%")
        lcd.cursor_pos = (3, 0)
        lcd.write_string("Valve Status: " + v2_status)
        time.sleep(0.1)
        if keys == ['*']:
            lcd.clear()
            goback(1)
            level2()
            break
               
def level7(): #s3 live
    #sub menu 
    while True:        
        if gpio.input(valve3) == 0:
            v3_status = "Open"
        else:
            v3_status = "Closed"
        keys = keypad.pressed_keys
        i2c = busio.I2C(board.SCL, board.SDA)
        ads = ADS.ADS1115(i2c)
        chan3 = AnalogIn(ads, ADS.P2)
        with open("calibration3.json") as json_data_file:
            config_data3 = json.load(json_data_file)
        def percent_translation3(raw_val):
            per_val3 = abs((raw_val- config_data3["zero_saturation3"])/(config_data3["full_saturation3"]-config_data3["zero_saturation3"]))*100
            return round(per_val3, 3)
        s3_data = round(percent_translation3(chan3.value),2)
        lcd.cursor_pos = (0, 1)
        lcd.write_string("Sensor 3 Live Data")
        lcd.cursor_pos = (2, 0)
        lcd.write_string("Moisture:  " + f"{s3_data:06.2f}" + "%")
        lcd.cursor_pos = (3, 0)
        lcd.write_string("Valve Status: " + v3_status)
        time.sleep(0.2)
        if keys == ['*']:
            lcd.clear()
            goback(1)
            level2()
            break
        
def level8(): #v1 control
    #sub menu 
    v1_control= dict()
    v1_control["status"] = 0
    with open('v1_control.json', 'w') as outfile:
        json.dump(v1_control, outfile)
    if gpio.input(valve1) == 0:
        v1_status = "Open"
    else:
        v1_status = "Closed"
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Valve 1 Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Open    Status:")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close    " + v1_status)
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Metering")

def level9(): #v2 control
    #sub menu 
    auto_control2 = dict()
    auto_control2["status"] = 0
    with open('auto_control2.json', 'w') as outfile:
        json.dump(auto_control2, outfile)
    if gpio.input(valve2) == 0:
        v2_status = "Open"
    else:
        v2_status = "Closed"
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Valve 2 Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Open    Status:")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close    " + v2_status)
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Metering")

def level10(): #v3 control
    auto_control3 = dict()
    auto_control3["status"] = 0
    with open('auto_control3.json', 'w') as outfile:
        json.dump(auto_control3, outfile)
    if gpio.input(valve3) == 0:
        v3_status = "Open"
    else:
        v3_status = "Closed"
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Valve 3 Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Open    Status:")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close    " + v3_status)
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Metering")
    
def level11(): #calibration main
    #sub menu 
    lcd.cursor_pos = (0, 4)
    lcd.write_string("Calibration")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Soil Sensors")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Flow Meter")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Weather Data")    

def level12(): #target moisture
    #sub menu 
    if file_exists('s1_target.json'):
        with open('s1_target.json') as json_data_file:
            s1_target_data = json.load(json_data_file)
            s1t = s1_target_data["target"]
    else: 
        s1t = 0
    if file_exists('s2_target.json'):
        with open('s2_target.json') as json_data_file:
            s2_target_data = json.load(json_data_file)
            s2t = s2_target_data["target"]
    else: 
        s2t = 0
        
    if file_exists('s3_target.json'):
        with open('s3_target.json') as json_data_file:
            s3_target_data = json.load(json_data_file)
            s3t = s3_target_data["target"]
    else: 
        s3t = 0
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Target Moisture")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Sensor 1: " + str(s1t) + '%')
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Sensor 2: " + str(s2t) + '%')
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Sensor 3: " + str(s3t) + '%')

def level13(): #automation menu
    with open('auto_control1.json') as json_data_file:
        auto_control1 = json.load(json_data_file)
        switch1 = auto_control1["status"]
    with open('auto_control2.json') as json_data_file:
        auto_control2 = json.load(json_data_file)
        switch2 = auto_control2["status"]
    with open('auto_control3.json') as json_data_file:
        auto_control3 = json.load(json_data_file)
        switch3 = auto_control3["status"]
    if switch1 == 1:
        auto1_status = "Enabled"
    if switch1 == 0:
        auto1_status = "Disabled"
    if switch2 == 1:
        auto2_status = "Enabled"
    if switch2 == 0:
        auto2_status = "Disabled"
    if switch3 == 1:
        auto3_status = "Enabled"
    if switch3 == 0:
        auto3_status = "Disabled"    
    lcd.cursor_pos = (0, 1)
    lcd.write_string("Automation Status")
    lcd.cursor_pos = (1, 0)
    lcd.write_string("[1] Plant 1:" + auto1_status)
    lcd.cursor_pos = (2, 0)
    lcd.write_string("[4] Plant 2:" + auto2_status)
    lcd.cursor_pos = (3, 0)
    lcd.write_string("[7] Plant 3:" + auto3_status)

def level23(): #v1 open
    gpio.output(valve1, 0)
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close          ")
    goback(1)
    level8()

def level24(): #v1 close
    gpio.output(valve1, 1)
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close          ")
    goback(1)
    level8()

def level25(): #v1 metering
    #sub menu 
    lcd.cursor_pos = (0, 3)
    lcd.write_string("Valve 1 Control")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Open")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Metering")

def level26(): #v2 open
    gpio.output(valve2, 0)
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close          ")
    goback(1)
    level9()

def level27(): #v2 close
    gpio.output(valve2, 1)
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close          ")
    goback(1)
    level9()

def level29(): #v3 open
    gpio.output(valve3, 0)
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close          ")
    goback(1)
    level10()

def level30(): #v3 close
    gpio.output(valve3, 1)
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Close          ")
    goback(1)
    level10()
    
def level32(): #soil sensors calibration
    #sub menu 
    lcd.cursor_pos = (0, 4)
    lcd.write_string("Calibration")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("[1] Sensor 1")
    lcd.cursor_pos = (2, 1)
    lcd.write_string("[4] Sensor 2")
    lcd.cursor_pos = (3, 1)
    lcd.write_string("[7] Sensor 3")
    
def level35(): #s1 target
    #sub menu 
    lcd.cursor_pos = (0, 1)
    lcd.write_string("S1 Target Moisture")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("Target: ")
    input = ""
    lcd.cursor_pos = (2, 1)
    time.sleep(0.2)
    while True:        
        keys = keypad.pressed_keys
        if keys == ['#']:
            s1_target_data = dict()
            s1_target_data["target"] = input
            with open('s1_target.json', 'w') as outfile:
                json.dump(s1_target_data, outfile)
            lcd.clear()
            lcd.cursor_pos = (1,7)
            lcd.write_string('Target')
            lcd.cursor_pos = (2,9)
            lcd.write_string('Set')
            time.sleep(2)
            goback(1)
            level12()
            break
        if keys:
            time.sleep(0.2)
            lcd
            input = input + (str(keys).replace('[','').replace(']',''))
            lcd.cursor_pos = (1, 1)
            lcd.write_string("Target: " + input + "%")
            if int(input) > 100:
                lcd.cursor_pos = (3,0)
                lcd.write_string('Must not exceed 100%')
                time.sleep(2)
                lcd.clear()
                level35()
                break

def level36(): #s2 target
    #sub menu 
    lcd.cursor_pos = (0, 1)
    lcd.write_string("S2 Target Moisture")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("Target: ")
    input = ""
    lcd.cursor_pos = (2, 1)
    time.sleep(0.2)
    while True:        
        keys = keypad.pressed_keys
        if keys == ['#']:
            s2_target_data = dict()
            s2_target_data["target"] = input
            with open('s2_target.json', 'w') as outfile:
                json.dump(s2_target_data, outfile)
            lcd.clear()
            lcd.cursor_pos = (1,7)
            lcd.write_string('Target')
            lcd.cursor_pos = (2,9)
            lcd.write_string('Set')
            time.sleep(2)
            goback(1)
            level12()
            break
        if keys:
            time.sleep(0.1)
            lcd
            input = input + (str(keys).replace('[','').replace(']',''))
            lcd.cursor_pos = (1, 1)
            lcd.write_string("Target: " + input + "%")
            if int(input) > 100:
                lcd.cursor_pos = (3,0)
                lcd.write_string('Must not exceed 100%')
                time.sleep(2)
                lcd.clear()
                level35()
                break                    

def level37(): #s3 target
    #sub menu 
    lcd.cursor_pos = (0, 1)
    lcd.write_string("S3 Target Moisture")
    lcd.cursor_pos = (1, 1)
    lcd.write_string("Target: ")
    input = ""
    lcd.cursor_pos = (2, 1)
    time.sleep(0.2)
    while True:        
        keys = keypad.pressed_keys
        if keys == ['#']:
            s3_target_data = dict()
            s3_target_data["target"] = input
            with open('s3_target.json', 'w') as outfile:
                json.dump(s3_target_data, outfile)
            lcd.clear()
            lcd.cursor_pos = (1,7)
            lcd.write_string('Target')
            lcd.cursor_pos = (2,9)
            lcd.write_string('Set')
            time.sleep(2)
            goback(1)
            level12()
            break
        if keys:
            time.sleep(0.1)
            lcd
            input = input + (str(keys).replace('[','').replace(']',''))
            lcd.cursor_pos = (1, 1)
            lcd.write_string("Target: " + input + "%")
            if int(input) > 100:
                lcd.cursor_pos = (3,0)
                lcd.write_string('Must not exceed 100%')
                time.sleep(2)
                lcd.clear()
                level35()
                break
       
def level38(): #auto1 toggle
    with open('auto_control1.json') as json_data_file:
        auto_control1 = json.load(json_data_file)
        switch = auto_control1["status"]
    if switch == 1:
        auto_control1 = dict()
        auto_control1["status"] = 0
        with open('auto_control1.json', 'w') as outfile:
            json.dump(auto_control1, outfile)
        lcd.cursor_pos = (1, 7)
        lcd.write_string("Plant 1")
        lcd.cursor_pos = (2, 0)
        lcd.write_string("Automation Disabled")
        time.sleep(2)
        gpio.input(valve1, 1)
        lcd.clear()
        goback(1)
        level13()
    elif switch == 0:
        auto_control1 = dict()
        auto_control1["status"] = 1
        with open('auto_control1.json', 'w') as outfile:
            json.dump(auto_control1, outfile)
        lcd.cursor_pos = (1, 7)
        lcd.write_string("Plant 1")
        lcd.cursor_pos = (2, 1)
        lcd.write_string("Automation Enabled")
        time.sleep(2)
        lcd.clear()
        goback(1)
        level13()
        time.sleep(1)
    
def level39(): #auto2 toggle
    with open('auto_control2.json') as json_data_file:
        auto_control2 = json.load(json_data_file)
        switch = auto_control2["status"]
    if switch == 1:
        auto_control2 = dict()
        auto_control2["status"] = 0
        with open('auto_control2.json', 'w') as outfile:
            json.dump(auto_control2, outfile)
        lcd.cursor_pos = (1, 7)
        lcd.write_string("Plant 2")
        lcd.cursor_pos = (2, 0)
        lcd.write_string("Automation Disabled")
        time.sleep(2)
        lcd.clear()
        goback(1)
        level13()
    elif switch == 0:
        auto_control2 = dict()
        auto_control2["status"] = 1
        with open('auto_control2.json', 'w') as outfile:
            json.dump(auto_control2, outfile)
        lcd.cursor_pos = (1, 7)
        lcd.write_string("Plant 2")
        lcd.cursor_pos = (2, 1)
        lcd.write_string("Automation Enabled")
        time.sleep(2)
        lcd.clear()
        goback(1)
        level13()
        time.sleep(1)

def level40(): #auto3 toggle
    with open('auto_control3.json') as json_data_file:
        auto_control3 = json.load(json_data_file)
        switch = auto_control3["status"]
    if switch == 1:
        auto_control3 = dict()
        auto_control3["status"] = 0
        with open('auto_control3.json', 'w') as outfile:
            json.dump(auto_control3, outfile)
        lcd.cursor_pos = (1, 7)
        lcd.write_string("Plant 3")
        lcd.cursor_pos = (2, 0)
        lcd.write_string("Automation Disabled")
        time.sleep(2)
        lcd.clear()
        goback(1)
        level13()
    elif switch == 0:
        auto_control3 = dict()
        auto_control3["status"] = 1
        with open('auto_control3.json', 'w') as outfile:
            json.dump(auto_control3, outfile)
        lcd.cursor_pos = (1, 7)
        lcd.write_string("Plant 3")
        lcd.cursor_pos = (2, 1)
        lcd.write_string("Automation Enabled")
        time.sleep(2)
        lcd.clear()
        goback(1)
        level13()
        time.sleep(1)

def level95(): #s1 calibration
    #sub menu 
    lcd.clear()
    lcd.cursor_pos = (0,3)
    lcd.write_string('S1 Calibration')
    lcd.cursor_pos = (1,0)
    lcd.write_string('Ensure Sensor is Dry')
    lcd.cursor_pos = (2,1)
    lcd.write_string('Proceed     Cancel')
    lcd.cursor_pos = (3,3)
    lcd.write_string('[5]         [0]')
    max_val = None
    min_val = None
    i2c = busio.I2C(board.SCL, board.SDA)
    ads = ADS.ADS1115(i2c)
    chan = AnalogIn(ads, ADS.P0)
    while True:
        keys = keypad.pressed_keys
        if keys == [0]:
            lcd.clear()
            goback(1)
            level32()
            break
        if keys == [5]:      
            max_val = chan.value
            for x in range(0, 10):
                if chan.value > max_val:
                    max_val = chan.value
            print("CHAN 0: "+"{:>5}\t{:>5.3f}".format(chan.value, chan.voltage))
            lcd.clear()
            lcd.cursor_pos = (0,3)
            lcd.write_string('S1 Calibration')
            lcd.cursor_pos = (1,0)
            lcd.write_string('Sensor 1 Reading: ')
            lcd.cursor_pos = (2,8)
            lcd.write_string(str(chan.value))
            time.sleep(3)
            lcd.cursor_pos = (3,3)
            lcd.write_string('Proceeding...')
            time.sleep(2)
            lcd.clear()
            break
    lcd.cursor_pos = (0,2)
    lcd.write_string('Submerge Sensor')
    lcd.cursor_pos = (1,5)
    lcd.write_string('in Water')
    lcd.cursor_pos = (2,1)
    lcd.write_string('Proceed     Cancel')
    lcd.cursor_pos = (3,3)
    lcd.write_string('[5]         [0]')       
    while True:
        keys = keypad.pressed_keys
        if keys == [0]:
            lcd.clear()
            goback(1)
            level32()
            break
        if keys == [5]:      
            min_val = chan.value
            for x in range(0, 10):
                if chan.value < min_val:
                    min_val = chan.value
            time.sleep(0.5)
            config_data = dict()
            config_data["full_saturation1"] = min_val
            config_data["zero_saturation1"] = max_val
            with open('calibration1.json', 'w') as outfile:
                json.dump(config_data, outfile)
            max_volt = round(min_val, 2)
            min_volt = round(max_val, 2)
            lcd.clear()
            lcd.cursor_pos = (0,3)
            lcd.write_string('S1 Calibration')
            lcd.cursor_pos = (1,1)
            lcd.write_string('Sensor Reading')
            lcd.cursor_pos = (2,1)
            lcd.write_string('Full: ' + str(max_volt))
            lcd.cursor_pos = (3,1)
            lcd.write_string('Zero: ' + str(min_volt))
            print(config_data)
            time.sleep(3)
            lcd.clear()
            lcd.cursor_pos = (1,5)
            lcd.write_string('Calibration')
            lcd.cursor_pos = (2,5)
            lcd.write_string('Completed')
            time.sleep(2)
            lcd.clear()
            goback(1)
            level32()
            break

def level96(): #s2 calibration
    #sub menu 
    lcd.clear()
    lcd.cursor_pos = (0,3)
    lcd.write_string('S2 Calibration')
    lcd.cursor_pos = (1,0)
    lcd.write_string('Ensure Sensor is Dry')
    lcd.cursor_pos = (2,1)
    lcd.write_string('Proceed     Cancel')
    lcd.cursor_pos = (3,3)
    lcd.write_string('[5]         [0]')
    max_val = None
    min_val = None
    i2c = busio.I2C(board.SCL, board.SDA)
    ads = ADS.ADS1115(i2c)
    chan = AnalogIn(ads, ADS.P1)
    while True:
        keys = keypad.pressed_keys
        if keys == [0]:
            lcd.clear()
            goback(1)
            level32()
            break
        if keys == [5]:      
            max_val = chan.value
            for x in range(0, 10):
                if chan.value > max_val:
                    max_val = chan.value
            print("CHAN 0: "+"{:>5}\t{:>5.3f}".format(chan.value, chan.voltage))
            lcd.clear()
            lcd.cursor_pos = (0,3)
            lcd.write_string('S2 Calibration')
            lcd.cursor_pos = (1,0)
            lcd.write_string('Sensor 2 Reading: ')
            lcd.cursor_pos = (2,8)
            lcd.write_string(str(chan.value))
            time.sleep(3)
            lcd.cursor_pos = (3,3)
            lcd.write_string('Proceeding...')
            time.sleep(2)
            lcd.clear()
            break
    lcd.cursor_pos = (0,2)
    lcd.write_string('Submerge Sensor')
    lcd.cursor_pos = (1,5)
    lcd.write_string('in Water')
    lcd.cursor_pos = (2,1)
    lcd.write_string('Proceed     Cancel')
    lcd.cursor_pos = (3,3)
    lcd.write_string('[5]         [0]')       
    while True:
        keys = keypad.pressed_keys
        if keys == [0]:
            lcd.clear()
            goback(1)
            level32()
            break
        if keys == [5]:      
            min_val = chan.value
            for x in range(0, 10):
                if chan.value < min_val:
                    min_val = chan.value
            time.sleep(0.5)
            config_data = dict()
            config_data["full_saturation2"] = min_val
            config_data["zero_saturation2"] = max_val
            with open('calibration2.json', 'w') as outfile:
                json.dump(config_data, outfile)
            max_volt = round(min_val, 2)
            min_volt = round(max_val, 2)
            lcd.clear()
            lcd.cursor_pos = (0,3)
            lcd.write_string('S2 Calibration')
            lcd.cursor_pos = (1,1)
            lcd.write_string('Sensor Reading')
            lcd.cursor_pos = (2,1)
            lcd.write_string('Full: ' + str(max_volt))
            lcd.cursor_pos = (3,1)
            lcd.write_string('Zero: ' + str(min_volt))
            print(config_data)
            time.sleep(3)
            lcd.clear()
            lcd.cursor_pos = (1,5)
            lcd.write_string('Calibration')
            lcd.cursor_pos = (2,5)
            lcd.write_string('Completed')
            time.sleep(2)
            lcd.clear()
            goback(1)
            level32()
            break
            
def level97(): #s3 calibration
    #sub menu 
    lcd.clear()
    lcd.cursor_pos = (0,3)
    lcd.write_string('S3 Calibration')
    lcd.cursor_pos = (1,0)
    lcd.write_string('Ensure Sensor is Dry')
    lcd.cursor_pos = (2,1)
    lcd.write_string('Proceed     Cancel')
    lcd.cursor_pos = (3,3)
    lcd.write_string('[5]         [0]')
    max_val = None
    min_val = None
    i2c = busio.I2C(board.SCL, board.SDA)
    ads = ADS.ADS1115(i2c)
    chan = AnalogIn(ads, ADS.P2)
    while True:
        keys = keypad.pressed_keys
        if keys == [0]:
            lcd.clear()
            goback(1)
            level32()
            break
        if keys == [5]:      
            max_val = chan.value
            for x in range(0, 10):
                if chan.value > max_val:
                    max_val = chan.value
            print("CHAN 0: "+"{:>5}\t{:>5.3f}".format(chan.value, chan.voltage))
            lcd.clear()
            lcd.cursor_pos = (0,3)
            lcd.write_string('S3 Calibration')
            lcd.cursor_pos = (1,0)
            lcd.write_string('Sensor 3 Reading: ')
            lcd.cursor_pos = (2,8)
            lcd.write_string(str(chan.value))
            time.sleep(2)
            lcd.cursor_pos = (3,3)
            lcd.write_string('Proceeding...')
            time.sleep(2)
            lcd.clear()
            break
    lcd.cursor_pos = (0,2)
    lcd.write_string('Submerge Sensor')
    lcd.cursor_pos = (1,5)
    lcd.write_string('in Water')
    lcd.cursor_pos = (2,1)
    lcd.write_string('Proceed     Cancel')
    lcd.cursor_pos = (3,3)
    lcd.write_string('[5]         [0]')       
    while True:
        keys = keypad.pressed_keys
        if keys == [0]:
            lcd.clear()
            goback(1)
            level32()
            break        
        if keys == [5]:      
            min_val = chan.value
            for x in range(0, 10):
                if chan.value < min_val:
                    min_val = chan.value
            time.sleep(0.5)
            config_data = dict()
            config_data["full_saturation3"] = min_val
            config_data["zero_saturation3"] = max_val
            with open('calibration3.json', 'w') as outfile:
                json.dump(config_data, outfile)
            max_volt = round(min_val, 2)
            min_volt = round(max_val, 2)
            lcd.clear()
            lcd.cursor_pos = (0,3)
            lcd.write_string('S3 Calibration')
            lcd.cursor_pos = (1,1)
            lcd.write_string('Sensor Reading')
            lcd.cursor_pos = (2,1)
            lcd.write_string('Full: ' + str(max_volt))
            lcd.cursor_pos = (3,1)
            lcd.write_string('Zero: ' + str(min_volt))
            print(config_data)
            time.sleep(3)
            lcd.clear()
            lcd.cursor_pos = (1,5)
            lcd.write_string('Calibration')
            lcd.cursor_pos = (2,5)
            lcd.write_string('Completed')
            time.sleep(2)
            lcd.clear()
            goback(1)
            level32()
            break       

def option1(channel):
    global mlevel, update, blevel
    blevel = mlevel
    mlevel = (mlevel*3)-1
    if blevel == 5: opt1_max = 5        
    else: opt1_max = 95     
    if mlevel > opt1_max:
        mlevel = int((mlevel+1)/3)
        blevel = int((mlevel+1)/3)
    update = 1
 
def option2(channel):
    global mlevel, update, blevel
    blevel = mlevel  
    mlevel = (mlevel*3)
    if blevel == 5: opt2_max = 5        
    else: opt2_max = 96     
    if mlevel > opt2_max: 
        mlevel = int(mlevel/3)
        blevel = int(mlevel/3)
    update = 1 

def option3(channel):
    global mlevel, update, blevel
    blevel = mlevel  
    mlevel = (mlevel*3)+1
    if blevel == 5: opt3_max = 5        
    else: opt3_max = 97     
    if mlevel > opt3_max:
        mlevel = int((mlevel-1)/3)
        blevel = int((mlevel-1)/3)
    update = 1
    
def goback(channel):
    global mlevel, update, blevel
    mlevel = blevel
    blevel = int(mlevel/2.65)
    if blevel < 1: blevel = 1
    update = 1    

def check_page():
    if mlevel == 1:  level1()
    if mlevel == 2:  level2()
    if mlevel == 3:  level3()
    if mlevel == 4:  level4()
    if mlevel == 5:  level5()
    if mlevel == 6:  level6()
    if mlevel == 7:  level7()
    if mlevel == 8:  level8()
    if mlevel == 9:  level9()
    if mlevel == 10: level10()
    if mlevel == 11: level11()
    if mlevel == 12: level12()
    if mlevel == 13: level13()
    if mlevel == 23: level23()
    if mlevel == 24: level24()
    if mlevel == 26: level26()
    if mlevel == 27: level27()
    if mlevel == 29: level29()
    if mlevel == 30: level30()
    if mlevel == 32: level32()
    if mlevel == 35: level35()
    if mlevel == 36: level36()
    if mlevel == 37: level37()
    if mlevel == 38: level38()
    if mlevel == 39: level39()
    if mlevel == 40: level40()
    if mlevel == 95: level95()
    if mlevel == 96: level96()  
    if mlevel == 97: level97()   
def check_keypad():   
    #loop to update menu on LCD
    while True:
        keys = keypad.pressed_keys  
        if keys == [1]:      
            option1(1)
            lcd.clear()
            check_page()
            
        if keys == [4]:
            option2(1)
            lcd.clear()
            check_page()
        
        if keys == [7]:
            option3(1)
            lcd.clear()
            check_page()
            
        if keys == ['*']:
            goback(1)
            lcd.clear()
            check_page()
            time.sleep (0.1)
        check_page()
while True: 
    check_page()
    check_keypad()
    while update ==0:      
       
        
                
        update = 0


