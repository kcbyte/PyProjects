import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
import json

# ---------------------- CONFIG ----------------------
API_KEY = 'c6e301bc7d4b480c691ff8f5eb802c7a'
LAT = 38.6270  # St. Louis latitude
LON = -90.1994  # St. Louis longitude

EMAIL_TO = ['kevinrconnel@gmail.com', 'kevin.connelly@purina.nestle.com']
EMAIL_FROM = 'gardenwaterbot@gmail.com'  # replace with your sender email
EMAIL_PASS = 'nvam cqmk kzti ndcx'     # replace with your app password

SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 465

# Soil moisture model settings
CAPACITY = 50.0        # max soil moisture in mm
THRESHOLD = 15.0       # minimum moisture before watering
MOISTURE_FILE = "C:\\temp\\soil_moisture.json"
# -----------------------------------------------------


# ---------------- WEATHER ----------------
def get_weather():
    url = (
        f'https://api.openweathermap.org/data/3.0/onecall?lat={LAT}&lon={LON}&exclude=minutely,hourly,alerts&appid={API_KEY}'
    )
    
    response = requests.get(url)
    print(response.status_code)
    print(response.json())
    # Check if the request was successful
    if response.status_code != 200:
        print("Failed to fetch weather data. HTTP Status Code:", response.status_code)
        return None
    
    data = response.json()
    
    # Check if 'daily' field exists in the response
    if 'daily' not in data:
        print("Error: 'daily' field not found in API response. Response data:", data)
        return None
    
    return data
# ---------------- SOIL MODEL ----------------
def load_moisture():
    if os.path.exists(MOISTURE_FILE):
        with open(MOISTURE_FILE, "r") as f:
            data = json.load(f)
            return data.get("moisture", CAPACITY)
    return CAPACITY  # default to full if no data

def save_moisture(value):
    with open(MOISTURE_FILE, "w") as f:
        json.dump({"moisture": value}, f)

def calculate_evaporation(temp_f, humidity):
    """
    Estimate evaporation rate based on temp and humidity.
    Higher temp + lower humidity = faster evaporation.
    Output in mm/day.
    """
    evap = max(1.5, min(5.0, 0.1 * temp_f + (1 - humidity / 100) * 2))
    return round(evap, 2)

def should_water(weather_data):
    today = weather_data['daily'][0]
    yesterday = weather_data['daily'][1]

    today_rain = today.get('rain', 0.0)
    yesterday_rain = yesterday.get('rain', 0.0)

    temp = today['temp']['max']
    humidity = today['humidity']

    evap = calculate_evaporation(temp, humidity)

    # Load and update soil moisture
    moisture = load_moisture()
    moisture += yesterday_rain
    moisture -= evap
    moisture = max(0, min(CAPACITY, moisture))

    # Save for next run
    save_moisture(moisture)

    if moisture < THRESHOLD and today_rain < 1:
        return True, (
            f"Soil moisture is low ({moisture:.1f} mm) and no rain is expected. "
            f"Evaporation: {evap} mm. Water your garden."
        )
    else:
        return False, (
            f"Soil moisture is sufficient ({moisture:.1f} mm). "
            f"Evaporation: {evap} mm. Rain today: {today_rain:.1f} mm."
        )
def predict_watering_needs(weather_data, starting_moisture):
    forecast_results = []
    moisture = starting_moisture

    for day in weather_data['daily'][:4]:
        dt = datetime.fromtimestamp(day['dt']).strftime('%A')
        desc = day['weather'][0]['description'].capitalize()
        temp = day['temp']['max']
        humidity = day['humidity']
        rain = day.get('rain', 0.0)

        evap = calculate_evaporation(temp, humidity)

        moisture += rain
        moisture -= evap
        moisture = max(0, min(CAPACITY, moisture))

        if moisture < THRESHOLD and rain < 1.0:
            watering = "Likely water needed"
        else:
            watering = "No watering needed"

        forecast_results.append({
            "day": dt,
            "desc": desc,
            "high": round(temp),
            "moisture": round(moisture, 1),
            "watering": watering
        })

    return forecast_results
# ---------------- EMAIL ----------------
def create_email(should_water_today, reason, weather_data):
    subject = "Garden Watering Alert"

    if should_water_today:
        title = "<h2 style='color:green'>Watering Needed</h2>"
    else:
        title = "<h2 style='color:blue'>No Watering Needed</h2>"

    # Load current moisture and simulate forward
    current_moisture = load_moisture()
    forecast = predict_watering_needs(weather_data, current_moisture)

    forecast_html = "<h3>4-Day Forecast with Watering Estimate:</h3><ul>"
    for day in forecast:
        forecast_html += (
            f"<li><b>{day['day']}</b>: {day['desc']}, High: {day['high']}°F, "
            f"Soil Moisture: {day['moisture']} mm — <i>{day['watering']}</i></li>"
        )
    forecast_html += "</ul>"

    html = f"""
    <html>
      <body>
        {title}
        <p>{reason}</p>
        {forecast_html}
      </body>
    </html>
    """
    return subject, html

def send_email(subject, html):
    # Create the message
    msg = MIMEMultipart("alternative")
    msg['Subject'] = subject
    msg['From'] = EMAIL_FROM
    msg['To'] = ", ".join(EMAIL_TO)

    # Attach the HTML content
    msg.attach(MIMEText(html, "html"))

    try:
        # Set up the SMTP connection
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            #server.starttls()
            server.login(EMAIL_FROM, EMAIL_PASS)
            
            # Use sendmail instead of send_message
            server.sendmail(
                from_addr=EMAIL_FROM,
                to_addrs=EMAIL_TO,
                msg=msg.as_string()
            )
            print("Email sent.")
    except Exception as e:
        print("Failed to send email:", e)

# ---------------- MAIN ----------------
def main():
    try:
        weather_data = get_weather()
        should_water_today, reason = should_water(weather_data)
        subject, html = create_email(should_water_today, reason, weather_data)
        send_email(subject, html)
    except Exception as e:
        print("Error:", e)

if __name__ == '__main__':
    main()