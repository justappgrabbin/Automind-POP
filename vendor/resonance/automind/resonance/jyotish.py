"""Independent sidereal Jyotish calculations using Swiss Ephemeris (Lahiri).

This is not Bazi and does not delegate its calculations to a language model.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import swisseph as swe

SIGNS = ("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces")
NAKSHATRAS = ("Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati")
GRAHAS = {"Sun":swe.SUN,"Moon":swe.MOON,"Mars":swe.MARS,"Mercury":swe.MERCURY,"Jupiter":swe.JUPITER,"Venus":swe.VENUS,"Saturn":swe.SATURN,"Rahu":swe.MEAN_NODE}
DASHA_SEQUENCE = (("Ketu",7),("Venus",20),("Sun",6),("Moon",10),("Mars",7),("Rahu",18),("Jupiter",16),("Saturn",19),("Mercury",17))
LIFE_DOMAINS = {1:"embodiment and direction",2:"resources and speech",3:"skills, courage, and communication",4:"home and foundations",5:"creativity and learning",6:"service, obstacles, and health practices",7:"partnership and agreements",8:"shared resources and transformation",9:"philosophy, teachers, and long journeys",10:"career and public contribution",11:"community, networks, and gains",12:"retreat, rest, and release"}


def _jd(chart: dict) -> float:
    utc = datetime.fromisoformat(chart["utc_datetime"]).astimezone(UTC)
    hour = utc.hour + utc.minute / 60 + utc.second / 3600 + utc.microsecond / 3_600_000_000
    return swe.julday(utc.year, utc.month, utc.day, hour, swe.GREG_CAL)


def _position(jd: float, name: str, code: int) -> dict[str, Any]:
    result = swe.calc_ut(jd, code, swe.FLG_SWIEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL)[0]
    longitude = result[0] % 360
    nakshatra_float = longitude / (360 / 27)
    nakshatra = int(nakshatra_float)
    within = (nakshatra_float - nakshatra) * 4
    return {"name":name,"longitude":round(longitude,9),"sign":SIGNS[int(longitude//30)],"sign_index":int(longitude//30),
            "degree":round(longitude%30,9),"nakshatra":NAKSHATRAS[nakshatra],"nakshatra_index":nakshatra,
            "pada":min(4,int(within)+1),"retrograde":result[3]<0,"speed":result[3]}


def _navamsha(longitude: float) -> dict[str, Any]:
    sign = int(longitude // 30); degree = longitude % 30; part = min(8, int(degree / (10/3)))
    modality = sign % 3
    start = sign if modality == 0 else ((sign + 8) % 12 if modality == 1 else (sign + 4) % 12)
    d9 = (start + part) % 12
    return {"sign":SIGNS[d9],"sign_index":d9,"pada":part+1}


def _dashas(moon: dict, birth_utc: datetime) -> list[dict[str, Any]]:
    start_index = moon["nakshatra_index"] % 9
    fraction_elapsed = ((moon["longitude"] % (360/27)) / (360/27))
    periods = []; cursor = birth_utc
    for offset in range(18):
        index = (start_index + offset) % 9; lord, years = DASHA_SEQUENCE[index]
        duration = years * (1 - fraction_elapsed if offset == 0 else 1)
        end = cursor + timedelta(days=duration * 365.2425)
        periods.append({"lord":lord,"full_years":years,"start":cursor.isoformat(),"end":end.isoformat(),
                        "initial_balance":offset==0})
        cursor = end
    return periods


def calculate_jyotish(chart: dict) -> dict[str, Any]:
    jd = _jd(chart); location = chart["location"]
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    positions = {name:_position(jd,name,code) for name,code in GRAHAS.items()}
    positions["Ketu"] = dict(positions["Rahu"])
    ketu_longitude = (positions["Rahu"]["longitude"] + 180) % 360
    ketu = _position(jd,"Rahu",swe.MEAN_NODE); ketu.update(_position(jd,"Rahu",swe.MEAN_NODE))
    positions["Ketu"].update({"name":"Ketu","longitude":round(ketu_longitude,9),"sign":SIGNS[int(ketu_longitude//30)],"sign_index":int(ketu_longitude//30),
        "degree":round(ketu_longitude%30,9),"nakshatra":NAKSHATRAS[int(ketu_longitude/(360/27))],"nakshatra_index":int(ketu_longitude/(360/27)),
        "pada":min(4,int(((ketu_longitude/(360/27))%1)*4)+1)})
    cusps, angles = swe.houses_ex(jd,location["latitude"],location["longitude"],b"P",swe.FLG_SIDEREAL)
    asc = angles[0] % 360; asc_sign = int(asc // 30)
    for position in positions.values():
        position["house"] = (position["sign_index"] - asc_sign) % 12 + 1
        position["navamsha"] = _navamsha(position["longitude"])
        position["life_domain"] = LIFE_DOMAINS[position["house"]]
    birth = datetime.fromisoformat(chart["utc_datetime"]).astimezone(UTC)
    dashas = _dashas(positions["Moon"],birth)
    now = datetime.now(UTC)
    current = next((p for p in dashas if datetime.fromisoformat(p["start"]) <= now < datetime.fromisoformat(p["end"])),None)
    houses = [{"house":n,"sign":SIGNS[(asc_sign+n-1)%12],"domain":LIFE_DOMAINS[n],
               "grahas":[name for name,p in positions.items() if p["house"]==n]} for n in range(1,13)]
    return {"schema":"resonance.jyotish.v1","calculation":{"engine":"Swiss Ephemeris","zodiac":"sidereal","ayanamsha":"Lahiri",
            "ayanamsha_degrees":swe.get_ayanamsa_ut(jd),"house_system":"whole sign from sidereal ascendant","nodes":"mean"},
            "ascendant":{"longitude":round(asc,9),"sign":SIGNS[asc_sign],"degree":round(asc%30,9),
                         "nakshatra":NAKSHATRAS[int(asc/(360/27))]},
            "positions":positions,"houses":houses,"vimshottari":dashas,"current_mahadasha":current,
            "interpretation_boundary":"Astronomical and traditional calendrical structure only; no deterministic life or health claim."}


def compare_systems(chart: dict) -> dict[str, Any]:
    jyotish = calculate_jyotish(chart)
    return {"human_design_sun":chart["personality"]["Sun"],"jyotish_sun":jyotish["positions"]["Sun"],
            "human_design_moon":chart["personality"]["Moon"],"jyotish_moon":jyotish["positions"]["Moon"],
            "comparison":"Distinct tropical/gate and sidereal/nakshatra coordinates are shown side by side; neither validates the other.",
            "jyotish":jyotish}
