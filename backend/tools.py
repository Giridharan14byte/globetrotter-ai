from typing import Any, Dict, List

FX_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "INR": 84.0,
    "JPY": 152.0,
}


def _round_money(amount: float, currency: str) -> int:
    if currency == "JPY":
        return int(round(amount / 100.0) * 100)
    if currency == "INR":
        return int(round(amount / 50.0) * 50)
    return int(round(amount))


def search_flights(
    origin: str,
    destination: str,
    travelers: int,
    currency: str,
) -> List[Dict[str, Any]]:
    fx = FX_RATES.get(currency.upper(), 1.0)
    base_usd = 760.0 if "tokyo" in destination.lower() else 650.0
    return [
        {
            "id": "flt_value",
            "airline": "Value Connect Air",
            "flight_no": "VC 418",
            "origin": origin,
            "destination": destination,
            "stops": 1,
            "duration": "10h 25m",
            "price_per_person": _round_money(base_usd * 0.78 * fx, currency),
            "total_price": _round_money(base_usd * 0.78 * fx * travelers, currency),
            "currency": currency,
        },
        {
            "id": "flt_balanced",
            "airline": "ANA / Flagship",
            "flight_no": "NH 804",
            "origin": origin,
            "destination": destination,
            "stops": 0,
            "duration": "8h 25m",
            "price_per_person": _round_money(base_usd * fx, currency),
            "total_price": _round_money(base_usd * fx * travelers, currency),
            "currency": currency,
        },
        {
            "id": "flt_flex",
            "airline": "Express Direct",
            "flight_no": "ED 212",
            "origin": origin,
            "destination": destination,
            "stops": 0,
            "duration": "7h 45m",
            "price_per_person": _round_money(base_usd * 1.24 * fx, currency),
            "total_price": _round_money(base_usd * 1.24 * fx * travelers, currency),
            "currency": currency,
        },
    ]


def search_hotels(
    destination: str,
    days: int,
    travelers: int,
    currency: str,
) -> List[Dict[str, Any]]:
    fx = FX_RATES.get(currency.upper(), 1.0)
    nights = max(1, days - 1)
    rooms = max(1, (travelers + 1) // 2)
    base_usd = 160.0 if "tokyo" in destination.lower() else 145.0
    return [
        {
            "id": "htl_budget",
            "name": f"{destination} Central Inn",
            "style": "budget",
            "nights": nights,
            "rooms": rooms,
            "price_per_night": _round_money(base_usd * 0.74 * fx, currency),
            "total_price": _round_money(base_usd * 0.74 * fx * nights * rooms, currency),
            "currency": currency,
        },
        {
            "id": "htl_boutique",
            "name": f"{destination} Design House",
            "style": "boutique",
            "nights": nights,
            "rooms": rooms,
            "price_per_night": _round_money(base_usd * 1.08 * fx, currency),
            "total_price": _round_money(base_usd * 1.08 * fx * nights * rooms, currency),
            "currency": currency,
        },
        {
            "id": "htl_comfort",
            "name": f"{destination} Grand Suites",
            "style": "comfort",
            "nights": nights,
            "rooms": rooms,
            "price_per_night": _round_money(base_usd * 1.38 * fx, currency),
            "total_price": _round_money(base_usd * 1.38 * fx * nights * rooms, currency),
            "currency": currency,
        },
    ]


def compute_budget(
    cap: float,
    flight_total: float,
    hotel_total: float,
    days: int,
    travelers: int,
    currency: str,
) -> Dict[str, Any]:
    fx = FX_RATES.get(currency.upper(), 1.0)
    food = _round_money(50.0 * days * travelers * fx, currency)
    transit = _round_money(14.0 * days * travelers * fx, currency)
    activities = _round_money(30.0 * days * travelers * fx, currency)
    subtotal = flight_total + hotel_total + food + transit + activities
    contingency = _round_money(subtotal * 0.08, currency)
    projected_total = subtotal + contingency
    remaining = round(cap - projected_total)
    utilization_pct = round((projected_total / cap) * 100) if cap > 0 else 0

    return {
        "currency": currency,
        "total_cap": cap,
        "flights": flight_total,
        "hotels": hotel_total,
        "food_and_dining": food,
        "local_transit": transit,
        "activities": activities,
        "contingency_reserve": contingency,
        "projected_total": projected_total,
        "remaining": remaining,
        "utilization_pct": utilization_pct,
        "over_budget": projected_total > cap,
    }