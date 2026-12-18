
import { useState } from 'react'
import './App.css'

function getAQIInfo(aqi) {
  if (aqi <= 50) {
    return {
      category: 'Good',
      color: 'good',
      advice: 'Air quality is generally suitable for outdoor activities.'
    }
  }

  if (aqi <= 100) {
    return {
      category: 'Moderate',
      color: 'moderate',
      advice: 'Most people can enjoy outdoor activities. Sensitive individuals should take care.'
    }
  }

  if (aqi <= 150) {
    return {
      category: 'Unhealthy for Sensitive Groups',
      color: 'caution',
      advice: 'Sensitive individuals should reduce prolonged outdoor activity.'
    }
  }

  if (aqi <= 200) {
    return {
      category: 'Unhealthy',
      color: 'unhealthy',
      advice: 'Reduce outdoor activities and consider staying indoors.'
    }
  }

  if (aqi <= 300) {
    return {
      category: 'Very Unhealthy',
      color: 'very-unhealthy',
      advice: 'Avoid outdoor activities.'
    }
  }

  return {
    category: 'Hazardous',
    color: 'hazardous',
    advice: 'Stay indoors and follow official health guidance.'
  }
}

function getWeatherInfo(code) {
  if (code === 0) return 'Clear sky'
  if ([1, 2].includes(code)) return 'Partly cloudy'
  if (code === 3) return 'Overcast'
  if ([45, 48].includes(code)) return 'Foggy'
  if ([51, 53, 55, 56, 57].includes(code)) return 'Drizzle'
  if ([61, 63, 65, 66, 67].includes(code)) return 'Rainy'
  if ([71, 73, 75, 77].includes(code)) return 'Snowy'
  if ([80, 81, 82].includes(code)) return 'Rain showers'
  if ([85, 86].includes(code)) return 'Snow showers'
  if ([95, 96, 99].includes(code)) return 'Thunderstorm'
  return 'Weather information unavailable'
}

function getActivityRecommendation(aqi, weather, activity) {
  const temperature = weather?.temperature
  const wind = weather?.wind_speed
  const code = weather?.weather_code

  const highIntensity = [
    'Outdoor Sports',
    'Running',
    'Cycling',
    'Outdoor Exercise'
  ].includes(activity)

  let title = 'Conditions look suitable'
  let advice = `${activity} may be suitable. Check local conditions before going outdoors.`

  if (aqi > 200) {
    title = 'Avoid outdoor activity'
    advice = 'Air pollution is very high. Choose an indoor activity and follow official health guidance.'
  } else if (aqi > 150) {
    title = 'Choose indoor activity'
    advice = 'Air quality is unhealthy. Avoid outdoor exercise, especially strenuous activities.'
  } else if (aqi > 100) {
    title = 'Reduce outdoor exertion'

    if (highIntensity) {
      advice = `Consider moving ${activity.toLowerCase()} indoors, especially if you are sensitive to air pollution.`
    } else {
      advice = 'Consider a shorter, less strenuous walk. Sensitive individuals should choose an indoor option.'
    }
  } else if (aqi > 50) {
    title = 'Some caution is advised'

    if (highIntensity) {
      advice = 'Consider reducing the duration or intensity of your workout.'
    } else {
      advice = 'Most people can enjoy outdoor activities. Sensitive individuals should take care.'
    }
  }

  if (temperature != null && temperature >= 40) {
    title = 'High temperature warning'
    advice += ' Extreme heat may increase heat stress. Avoid strenuous outdoor activity.'
  } else if (temperature != null && temperature >= 35) {
    advice += ' High temperatures may increase heat stress. Stay hydrated and avoid strenuous activity in the heat.'
  } else if (temperature != null && temperature <= 10) {
    advice += ' It is cold outside. Wear suitable warm clothing.'
  }

  if (wind != null && wind >= 30) {
    advice += ' Strong winds may make outdoor activities uncomfortable.'
  }

  if ([45, 48].includes(code)) {
    advice += ' Fog is present, so visibility may be reduced.'
  }

  if ([61, 63, 65, 80, 81, 82].includes(code)) {
    advice += ' Rain is possible, so take care on slippery surfaces.'
  }

  if ([95, 96, 99].includes(code)) {
    advice += ' Thunderstorms are indicated. Avoid outdoor activities.'
  }

  return { title, advice }
}

function App() {
  const [location, setLocation] = useState('Hyderabad')
  const [activity, setActivity] = useState('Outdoor Sports')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const checkConditions = async () => {
    if (!location.trim()) {
      setError('Please enter a city name.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/air-quality?city=${encodeURIComponent(location.trim())}`
      )

      if (!response.ok) {
        throw new Error('Unable to fetch air quality information.')
      }

      const data = await response.json()

      if (data.error) {
        throw new Error(data.error)
      }

      setResult(data)
    } catch (err) {
      setError(
        err.message || 'Something went wrong. Please check your backend.'
      )
    } finally {
      setLoading(false)
    }
  }

  const aqiInfo = result ? getAQIInfo(result.aqi) : null

  const recommendation = result
    ? getActivityRecommendation(result.aqi, result.weather, activity)
    : null

  const weather = result?.weather

  return (
    <div className="app">

      <nav className="navbar">
        <div className="logo">
          <span>🌿</span> ClearAir AI
        </div>

        <div className="nav-label">
          SMART WINTER ACTIVITY PLANNER
        </div>
      </nav>

      <main className="container">

        <section className="hero">
          <div className="hero-text">
            <span className="tag">SMART WINTER LIVING</span>

            <h1>
              BREATHE BETTER.
              <br />
              LIVE BETTER.
            </h1>

            <p>
              Make every outdoor moment safer with live air quality,
              weather insights and intelligent activity recommendations.
            </p>
          </div>

          <div className="weather-card">
            <div className="weather-icon">🌤️</div>
            <h3>Plan your day smarter</h3>
            <p>
              Check your city's air quality and weather before
              heading outdoors.
            </p>
          </div>
        </section>

        <section className="planner">
          <div className="section-heading">
            <div>
              <span className="live-label">YOUR DAILY PLANNER</span>
              <h2>Check Outdoor Conditions</h2>
            </div>
          </div>

          <div className="form-grid">
            <div className="field">
              <label>LOCATION</label>

              <input
                type="text"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="Enter your city"
              />
            </div>

            <div className="field">
              <label>SELECT ACTIVITY</label>

              <select
                value={activity}
                onChange={(e) => setActivity(e.target.value)}
              >
                <option>Outdoor Sports</option>
                <option>Walking</option>
                <option>Running</option>
                <option>Cycling</option>
                <option>Outdoor Exercise</option>
              </select>
            </div>

            <button
              className="check-button"
              onClick={checkConditions}
              disabled={loading}
            >
              {loading ? 'Checking...' : 'Check Conditions →'}
            </button>
          </div>

          {error && (
            <div className="error-result">
              {error}
            </div>
          )}
        </section>

        {result && (
          <section className="air-result">

            <div className="result-heading">
              <div>
                <span className="live-label">LIVE AIR QUALITY REPORT</span>

                <h2>
                  {result.city}, {result.country}
                </h2>
              </div>

              <span className="result-time">
                Updated: {weather?.time || 'Latest available data'}
              </span>
            </div>

            <div className={`aqi-category ${aqiInfo.color}`}>
              {aqiInfo.category}
            </div>

            <div className="aqi-main">
              <div>
                <span className="aqi-number">{result.aqi}</span>
                <p>US AQI</p>
              </div>

              <div className="recommendation">
                <h3>SMART ACTIVITY GUIDANCE</h3>

                <h2>{recommendation.title}</h2>

                <p>
                  <strong>Selected activity:</strong> {activity}
                </p>

                <p>{recommendation.advice}</p>
              </div>
            </div>

            <h3 className="section-heading">
              Air Pollutant Levels
            </h3>

            <div className="pollutant-grid">
              <div className="pollutant">
                <h4>PM2.5</h4>
                <h2>{result.pm2_5 ?? '--'}</h2>
                <p>μg/m³</p>
              </div>

              <div className="pollutant">
                <h4>PM10</h4>
                <h2>{result.pm10 ?? '--'}</h2>
                <p>μg/m³</p>
              </div>

              <div className="pollutant">
                <h4>Ozone</h4>
                <h2>{result.ozone ?? '--'}</h2>
                <p>μg/m³</p>
              </div>
            </div>

            <div className="weather-section">
              <div className="section-heading">
                <div>
                  <span className="live-label">LIVE WEATHER</span>
                  <h2>Current Weather Conditions</h2>
                </div>
              </div>

              <div className="pollutant-grid">
                <div className="pollutant">
                  <h4>🌡️ Temperature</h4>
                  <h2>{weather?.temperature ?? '--'}°C</h2>
                </div>

                <div className="pollutant">
                  <h4>🤗 Feels Like</h4>
                  <h2>{weather?.feels_like ?? '--'}°C</h2>
                </div>

                <div className="pollutant">
                  <h4>💧 Humidity</h4>
                  <h2>{weather?.humidity ?? '--'}%</h2>
                </div>

                <div className="pollutant">
                  <h4>💨 Wind Speed</h4>
                  <h2>{weather?.wind_speed ?? '--'} km/h</h2>
                </div>

                <div className="pollutant">
                  <h4>☁️ Conditions</h4>
                  <h2 className="weather-condition">
                    {getWeatherInfo(weather?.weather_code)}
                  </h2>
                </div>
              </div>
            </div>

            <p className="data-note">
              Air quality and weather information are provided by
              Open-Meteo APIs. Values are model-based estimates and
              may differ from local monitoring stations.
            </p>

          </section>
        )}

        <section className="features">
          <div className="feature">
            <span>🌫️</span>
            <h3>Air Quality</h3>
            <p>Monitor AQI and important air pollutants.</p>
          </div>

          <div className="feature">
            <span>🌦️</span>
            <h3>Weather Insights</h3>
            <p>Understand temperature, humidity and wind conditions.</p>
          </div>

          <div className="feature">
            <span>🤖</span>
            <h3>Smart Suggestions</h3>
            <p>Get activity recommendations based on live conditions.</p>
          </div>
        </section>

        <p className="attribution">
          Built for Amazon Winter Hacks 2026
        </p>

        <footer>
          ClearAir AI · Breathe Better. Live Better.
        </footer>

      </main>
    </div>
  )
}

export default App
