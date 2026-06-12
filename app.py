import webview
import requests
import json
import os
import sys

class Api:
    def __init__(self):
        self._window = None 

    def close_app(self):
        if self._window:
            self._window.destroy()
        sys.exit()

    def minimize(self):
        if self._window:
            self._window.minimize()

    # MANUEL SURUKLEME MOTORU (JS-PYTHON BRIDGE)
    def start_drag(self):
        if self._window:
            self._window.move(self._window.x, self._window.y) # Stabilite için

    def get_weather(self, city):
        try:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=5&language=tr&format=json"
            geo_res = requests.get(geo_url).json()
            if 'results' not in geo_res:
                return {'error': 'Şehir bulunamadı.'}
            
            results = geo_res['results']
            loc = next((item for item in results if item.get('country_code') == 'TR'), results[0])
            
            lat, lon = loc['latitude'], loc['longitude']
            w_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min&hourly=temperature_2m&timezone=auto"
            weather_res = requests.get(w_url).json()
            
            return {
                'loc': {
                    'name': loc['name'],
                    'country_code': loc.get('country_code', '??'),
                    'admin1': loc.get('admin1', ''),
                    'lat': lat,
                    'lon': lon
                },
                'weather': weather_res
            }
        except Exception as e:
            print(f"Error: {e}")
            return {'error': 'API Hatası.'}

def main():
    api = Api()
    html_file = os.path.join(os.path.dirname(__file__), 'index.html')
    
    window = webview.create_window(
        'SkyTrack | Hava Durumu Tahmini', 
        html_file, 
        js_api=api,
        width=1400,
        height=950,
        min_size=(1200, 800),
        background_color='#fcf8fb',
        frameless=False
    )
    
    api._window = window
    webview.start(debug=False)

if __name__ == "__main__":
    main()
