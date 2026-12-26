
import streamlit as st
import pandas as pd
from datetime import datetime, timezone, timedelta

from streamlit_geolocation import streamlit_geolocation

from weather import (
    get_current_weather,
    get_forecast,
    get_weather_by_coordinates,
    get_forecast_by_coordinates
)


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Weather Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================================
# 2. CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background: linear-gradient(
        135deg,
        #0b1225 0%,
        #172554 55%,
        #1e3a8a 100%
    );
    color: white;
}

/* Main content */

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Header */

header[data-testid="stHeader"] {
    background: transparent;
}

/* Headings */

h1, h2, h3, h4 {
    color: #ffffff !important;
}

/* Hero section */

.hero-title {
    background: linear-gradient(
        120deg,
        #2563eb,
        #7c3aed
    );
    padding: 38px;
    border-radius: 22px;
    margin-bottom: 28px;
    box-shadow: 0 12px 35px rgba(0,0,0,0.25);
}

/* Metrics */

div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 16px;
    padding: 18px;
    min-height: 115px;
}

div[data-testid="stMetricLabel"] {
    color: #bfdbfe !important;
}

div[data-testid="stMetricValue"] {
    color: white !important;
}

/* Input */

.stTextInput input {
    background: rgba(255,255,255,0.08);
    color: blue;
    border: 1px solid #64748b;
    border-radius: 10px;
}

/* Buttons */

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed
    );
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    border: 1px solid white;
}

/* Forecast containers */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.055);
    border-radius: 15px;
    border-color: rgba(255,255,255,0.15);
}

/* Captions */

.stCaption {
    color: #cbd5e1 !important;
}

/* Divider */

hr {
    border-color: rgba(255,255,255,0.18);
}

/* Footer */

.footer-text {
    color: #94a3b8;
    text-align: center;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)



# ==========================================================
# 3. DASHBOARD HEADER
# ==========================================================

with st.container(border=True):

    st.caption("YOUR PERSONAL WEATHER ASSISTANT")

    st.title("🌤️ Weather Dashboard")

    st.markdown(
        "Discover real-time weather conditions "
        "and explore your five-day forecast."
    )

    st.caption(
        "LIVE WEATHER  •  SMART LOCATION DETECTION  •  FORECAST"
    )



# ==========================================================
# 4. HELPER FUNCTIONS
# ==========================================================

def get_weather_icon(icon_code):

    return (
        f"https://openweathermap.org/img/wn/"
        f"{icon_code}@2x.png"
    )


def local_datetime(timestamp, offset):

    return (
        datetime.fromtimestamp(
            timestamp,
            tz=timezone.utc
        ) + timedelta(seconds=offset)
    )


def format_time(timestamp, offset):

    return local_datetime(
        timestamp,
        offset
    ).strftime("%I:%M %p")


def validate_weather_data(current, forecast):

    if not isinstance(current, dict):
        raise ValueError("Invalid current weather response.")

    if not isinstance(forecast, dict):
        raise ValueError("Invalid forecast response.")

    if current.get("cod") not in (None, 200, "200"):
        raise ValueError(
            current.get("message", "Unable to retrieve weather.")
        )

    if forecast.get("cod") not in (None, 200, "200"):
        raise ValueError(
            forecast.get("message", "Unable to retrieve forecast.")
        )

    if not current.get("main") or not current.get("weather"):
        raise ValueError("Current weather data is incomplete.")

    if not forecast.get("list"):
        raise ValueError("Forecast data is unavailable.")


# ==========================================================
# 5. SUNRISE AND SUNSET
# ==========================================================

def display_sun_information(current):

    st.subheader("🌅 Sunrise & Sunset")

    offset = current.get("timezone", 0)

    sunrise = current.get("sys", {}).get("sunrise")
    sunset = current.get("sys", {}).get("sunset")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.markdown("### 🌄 Sunrise")

            if sunrise:
                st.markdown(
                    f"## {format_time(sunrise, offset)}"
                )
            else:
                st.write("Unavailable")

            st.caption("Local sunrise time")

    with col2:

        with st.container(border=True):

            st.markdown("### 🌇 Sunset")

            if sunset:
                st.markdown(
                    f"## {format_time(sunset, offset)}"
                )
            else:
                st.write("Unavailable")

            st.caption("Local sunset time")


# ==========================================================
# 6. FIVE-DAY FORECAST
# ==========================================================

def display_forecast(forecast, offset):

    st.subheader("🗓️ Five-Day Forecast")

    forecast_list = forecast.get("list", [])

    if not forecast_list:

        st.warning("Forecast information is unavailable.")
        return

    daily_data = {}

    # Group readings by local date

    for item in forecast_list:

        date_time = local_datetime(
            item["dt"],
            offset
        )

        date_key = date_time.date()

        if date_key not in daily_data:
            daily_data[date_key] = []

        daily_data[date_key].append(item)

    dates = sorted(daily_data.keys())[:5]

    columns = st.columns(5)

    for index, date_key in enumerate(dates):

        readings = daily_data[date_key]

        # Select reading closest to noon

        representative = min(
            readings,
            key=lambda item: abs(
                local_datetime(
                    item["dt"],
                    offset
                ).hour - 12
            )
        )

        temperatures = [
            item["main"]["temp"]
            for item in readings
        ]

        minimum = min(temperatures)
        maximum = max(temperatures)

        weather_info = representative["weather"][0]

        icon = weather_info.get("icon", "01d")

        description = weather_info.get(
            "description", "Unknown"
        ).title()

        temperature = representative["main"]["temp"]

        with columns[index]:

            with st.container(border=True):

                st.markdown(
                    f"**{date_key.strftime('%a, %d %b')}**"
                )

                st.image(
                    get_weather_icon(icon),
                    width=75
                )

                st.markdown(
                    f"### {temperature:.1f} °C"
                )

                st.caption(description)

                st.markdown("---")

                st.caption(
                    f"🔻 Min: {minimum:.1f} °C"
                )

                st.caption(
                    f"🔺 Max: {maximum:.1f} °C"
                )


# ==========================================================
# 7. TEMPERATURE TREND
# ==========================================================

def display_temperature_chart(forecast, offset):

    st.subheader("📈 Temperature Trend")

    forecast_list = forecast.get("list", [])

    chart_data = []

    # Next 24 hours: 8 readings at 3-hour intervals

    for item in forecast_list[:8]:

        date_time = local_datetime(
            item["dt"],
            offset
        )

        chart_data.append({
            "Time": date_time.strftime("%d %b, %I %p"),
            "Temperature (°C)": item["main"]["temp"]
        })

    if chart_data:

        df = pd.DataFrame(chart_data)

        df = df.set_index("Time")

        st.line_chart(
            df,
            height=300
        )

        st.caption(
            "Temperature forecast for approximately the next 24 hours."
        )


# ==========================================================
# 8. MAIN WEATHER DASHBOARD
# ==========================================================

def display_weather_dashboard(current, forecast):

    validate_weather_data(current, forecast)

    # Location details

    city_name = current.get("name", "Unknown")

    country = current.get(
        "sys", {}
    ).get("country", "")

    offset = current.get("timezone", 0)

    st.success(
        f"📍 Weather for {city_name}, {country}"
    )

    st.divider()

    # ------------------------------------------------------
    # CURRENT WEATHER
    # ------------------------------------------------------

    st.header("🌤️ Current Weather")

    col1, col2 = st.columns([1, 2])

    with col1:

        weather_info = current["weather"][0]

        icon = weather_info.get("icon", "01d")

        description = weather_info.get(
            "description", "Unknown"
        ).title()

        temperature = current["main"]["temp"]

        feels_like = current["main"]["feels_like"]

        st.image(
            get_weather_icon(icon),
            width=140
        )

        st.markdown(
            f"# {temperature:.1f} °C"
        )

        st.markdown(
            f"**{description}**"
        )

        st.caption(
            f"Feels like {feels_like:.1f} °C"
        )

    # ------------------------------------------------------
    # WEATHER STATISTICS
    # ------------------------------------------------------

    with col2:

        st.markdown("#### Weather Details")

        main = current["main"]

        wind = current.get("wind", {})

        clouds = current.get("clouds", {})

        a, b = st.columns(2)

        with a:

            st.metric(
                "💧 Humidity",
                f"{main.get('humidity', 0)}%"
            )

            st.metric(
                "🌡️ Pressure",
                f"{main.get('pressure', 0)} hPa"
            )

        with b:

            st.metric(
                "🌬️ Wind Speed",
                f"{wind.get('speed', 0)} m/s"
            )

            st.metric(
                "☁️ Cloudiness",
                f"{clouds.get('all', 0)}%"
            )

    # ------------------------------------------------------
    # SUN INFORMATION
    # ------------------------------------------------------

    st.divider()

    display_sun_information(current)

    # ------------------------------------------------------
    # FIVE-DAY FORECAST
    # ------------------------------------------------------

    st.divider()

    display_forecast(forecast, offset)

    # ------------------------------------------------------
    # TEMPERATURE CHART
    # ------------------------------------------------------

    st.divider()

    display_temperature_chart(forecast, offset)


# ==========================================================
# 9. CITY SEARCH
# ==========================================================

st.divider()

st.header("🔎 Search Weather by City")

with st.form("weather_search"):

    city = st.text_input(
        "Enter City Name",
        placeholder="Example: Pune, Mumbai, Delhi, London"
    )

    search = st.form_submit_button(
        "🔍 Get Weather",
        type="primary",
        use_container_width=True
    )


# ==========================================================
# 10. CURRENT LOCATION DETECTION
# ==========================================================

st.divider()

st.header("📍 Use My Location")

st.write(
    "Allow browser location access to automatically "
    "detect your current location and weather."
)

location = streamlit_geolocation()

location_valid = (
    isinstance(location, dict)
    and location.get("latitude") is not None
    and location.get("longitude") is not None
)


# ==========================================================
# 11. FETCH WEATHER
# ==========================================================

if search:

    if not city.strip():

        st.warning(
            "Please enter a city name before searching."
        )

    else:

        try:

            with st.spinner(
                f"Fetching weather for {city.strip()}..."
            ):

                current = get_current_weather(city.strip())

                forecast = get_forecast(city.strip())

            display_weather_dashboard(
                current,
                forecast
            )

        except Exception as e:

            st.error(
                f"Unable to retrieve city weather: {e}"
            )


elif location_valid:

    lat = location["latitude"]

    lon = location["longitude"]

    try:

        with st.spinner(
            "Detecting your location and fetching weather..."
        ):

            current = get_weather_by_coordinates(
                lat,
                lon
            )

            forecast = get_forecast_by_coordinates(
                lat,
                lon
            )

        display_weather_dashboard(
            current,
            forecast
        )

    except Exception as e:

        st.error(
            f"Unable to retrieve location weather: {e}"
        )


else:

    st.info(
        "Search for a city above or click the location "
        "button to detect your current location."
    )



# ==========================================================
# 12. PROFESSIONAL FOOTER
# ==========================================================

st.divider()

with st.container(border=True):

    st.markdown(
        "<h3>🌤️ Weather Detection App</h3>",
        unsafe_allow_html=True
    )

    st.markdown(
        "Your personal weather companion. "
        "Stay informed, wherever you go."
    )

    st.caption("Powered by OpenWeather API")

    st.caption(
        "Real-Time Weather  •  Smart Location Detection  "
        "•  Five-Day Forecast"
    )

    st.divider()

    st.caption(
        "© 2026 Weather Detection App | All Rights Reserved"
    )
