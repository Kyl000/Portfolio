#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#  calibration3.py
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
#  calibration2.py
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
import adafruit_ads1x15.ads1015 as ADS
from adafruit_ads1x15.analog_in import AnalogIn
max_val = None
min_val = None
# Create the I2C bus
i2c = busio.I2C(board.SCL, board.SDA)
# Create the ADC object using the I2C bus
ads = ADS.ADS1015(i2c)
# Create single-ended input on channel 0
chan = AnalogIn(ads, ADS.P2)
baseline_check = input("Is Capacitive Sensor Dry? (enter 'y' to proceed): ")
if baseline_check == 'y':
	max_val = chan.value
	print("------{:>5}\t{:>5}".format("raw", "v"))
	for x in range(0, 10):
		if chan.value > max_val:
			max_val = chan.value
	print("CHAN 0: "+"{:>5}\t{:>5.3f}".format(chan.value, chan.voltage))
	time.sleep(0.5)
print('\n')
water_check = input("Is Capacitive Sensor in Water? (enter 'y' to proceed): ")
if water_check == 'y':
	min_val = chan.value
	print("------{:>5}\t{:>5}".format("raw", "v"))
	for x in range(0, 10):
		if chan.value < min_val:
			min_val = chan.value
		print("CHAN 1: "+"{:>5}\t{:>5.3f}".format(chan.value, chan.voltage))
	time.sleep(0.5)
config_data = dict()
config_data["full_saturation3"] = min_val
config_data["zero_saturation3"] = max_val
with open('calibration3.json', 'w') as outfile:
	json.dump(config_data, outfile)
print('\n')
print(config_data)
time.sleep(0.5)
