import requests
import json
import time
import numpy as np
import pandas as pd
import statsmodels.api as sm

# Set up WeatherAPI API key and location
api_key = 'c84001d7007d45daa7531746231604'
location = 'Iloilo'

# Set up initial data frame
columns = ['time', 'temp_c', 'wind_mph', 'humidity', 'pressure_mb', 'precip_mm', 'rain']
data = pd.DataFrame(columns=columns)

# Function to get weather data from WeatherAPI
def get_weather_data(api_key, location):
    url = 'http://api.weatherapi.com/v1/current.json?key=' + api_key + '&q=' + location + '&aqi=no'
    response = requests.get(url)
    current_data = json.loads(response.text)
    url = 'http://api.weatherapi.com/v1/forecast.json?key=' + api_key + '&q=' + location + '&days=1&aqi=no&alerts=no'
    response = requests.get(url)
    forecast_data = json.loads(response.text)
    return current_data, forecast_data

# Function to extract relevant data from WeatherAPI response and add to data frame
def update_data(current_data, forecast_data):
    time_str = current_data['location']['localtime']
    time_unix = time.mktime(time.strptime(time_str, '%Y-%m-%d %H:%M'))
    temp_c = current_data['current']['temp_c']
    wind_mph = current_data['current']['wind_mph']
    humidity = current_data['current']['humidity']
    pressure_mb = current_data['current']['pressure_mb']
    precip_mm = forecast_data['forecast']['forecastday'][0]['day']['totalprecip_mm']
    rain = forecast_data['forecast']['forecastday'][0]['day']['daily_will_it_rain']
    data.loc[len(data)] = [time_unix, temp_c, wind_mph, humidity, pressure_mb, precip_mm, rain]

# Function to preprocess data before training model
def preprocess_data(data):
    X = data.drop(['time', 'rain'], axis=1)
    y = data['rain']
    return X, y

# Initialize model
model = sm.Logit(np.zeros(1), np.zeros((1, 6)))
model_initialized = False

# Continuously update data and train model
while True:
    current_data, forecast_data = get_weather_data(api_key, location)
    update_data(current_data, forecast_data)
    if len(data) > 50:
        X, y = preprocess_data(data)
        model_new = sm.Logit(y, X).fit()
        if model_initialized:
            model_new.params = model.params
            model_new.bse = model.bse
        model = model_new
        model_initialized = True
        print('Rain probability: ' + str(round(model.predict(X.iloc[-1:])[0] * 100, 2)) + '%')
    time.sleep(60)