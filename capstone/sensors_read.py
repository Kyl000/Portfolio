#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#  sensors_read.py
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


#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#  soil_moisture.py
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


import time
import json
import board
import busio
import adafruit_ads1x15.ads1115 as ADS
from adafruit_ads1x15.analog_in import AnalogIn
from time import strftime
# Create the I2C bus
i2c = busio.I2C(board.SCL, board.SDA)
# Create the ADC object using the I2C bus
ads = ADS.ADS1115(i2c)
# Create single-ended input on channel 0
chan1 = AnalogIn(ads, ADS.P0)
chan2 = AnalogIn(ads, ADS.P1)
chan3 = AnalogIn(ads, ADS.P2)
with open("calibration1.json") as json_data_file:
    config_data1 = json.load(json_data_file)
with open("calibration2.json") as json_data_file:
    config_data2 = json.load(json_data_file)
with open("calibration3.json") as json_data_file:
    config_data3 = json.load(json_data_file)
# print(json.dumps(config_data))
def percent_translation1(raw_val):
    per_val1 = abs((raw_val- config_data1["zero_saturation1"])/(config_data1["full_saturation1"]-config_data1["zero_saturation1"]))*100
    return round(per_val1, 3)
def percent_translation2(raw_val):
    per_val2 = abs((raw_val- config_data2["zero_saturation2"])/(config_data2["full_saturation2"]-config_data2["zero_saturation2"]))*100
    return round(per_val2, 3)
def percent_translation3(raw_val):
    per_val3 = abs((raw_val- config_data3["zero_saturation3"])/(config_data3["full_saturation3"]-config_data3["zero_saturation3"]))*100
    return round(per_val3, 3)
print("----------  {:>5}\t{:>5}".format("Saturation", "Voltage\n"))
print("SOIL SENSOR1: " + "{:>5}%\t{:>5.3f}".format(percent_translation1(chan1.value), chan1.voltage))
print("SOIL SENSOR2: " + "{:>5}%\t{:>5.3f}".format(percent_translation2(chan2.value), chan2.voltage))
print("SOIL SENSOR3: " + "{:>5}%\t{:>5.3f}".format(percent_translation3(chan3.value), chan3.voltage))
time.sleep(0.5)
config_data = dict()
config_data["soil_moisture1"] = percent_translation1(chan1.value)
config_data["soil_moisture2"] = percent_translation2(chan2.value)
config_data["soil_moisture3"] = percent_translation1(chan3.value)
config_data["date"] = strftime("%d/%m/%y at %I:%M%p")
with open('moisture_data.json', 'w') as outfile:
	json.dump(config_data, outfile)
print('\n')
print(config_data)
time.sleep(0.5)
