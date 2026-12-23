// Execute the two statements separately, after the baseline profiles.
CREATE RANGE INDEX solar_moon_name IF NOT EXISTS FOR (m:SolarMoon) ON (m.name);
CREATE RANGE INDEX solar_planet_name IF NOT EXISTS FOR (p:SolarPlanet) ON (p.name);
