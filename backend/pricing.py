import math
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from typing import Optional, Dict
from dataclasses import dataclass


@dataclass
class PricingConfig:
    BASE_PRICE: float = 6.0
    PRICE_PER_KM: float = 2.0
    PRICE_PER_KG: float = 1.0
    FREE_WEIGHT: float = 5.0
    NIGHT_START_HOUR: int = 22
    NIGHT_END_HOUR: int = 6
    NIGHT_SURCHARGE_RATE: float = 0.3
    WEATHER_SURCHARGE_RATE: float = 0.2
    URGENT_SURCHARGE_RATE: float = 0.3
    PLATFORM_FEE_RATE: float = 0.2
    MIN_DELIVERY_FEE: float = 6.0


class PricingCalculator:
    def __init__(self, config: Optional[PricingConfig] = None):
        self.config = config or PricingConfig()

    def calculate_distance(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        R = 6371.0

        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)

        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad

        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        distance = R * c
        return round(distance, 2)

    def is_night_time(self, check_time: Optional[datetime] = None) -> bool:
        check_time = check_time or datetime.now()
        hour = check_time.hour
        return hour >= self.config.NIGHT_START_HOUR or hour < self.config.NIGHT_END_HOUR

    def is_bad_weather(self, weather: Optional[str] = None) -> bool:
        if weather is None:
            return False
        bad_weather_list = ['rain', 'snow', 'storm', 'heavy_rain', 'heavy_snow']
        return weather.lower() in bad_weather_list

    def calculate_base_price(self, order_type: str) -> float:
        base_prices = {
            'buy': 8.0,
            'pickup': 6.0,
            'queue': 5.0,
            'delivery': 7.0
        }
        return base_prices.get(order_type, self.config.BASE_PRICE)

    def calculate_distance_price(self, distance: float) -> float:
        if distance <= 2.0:
            return 0.0
        extra_distance = max(0, distance - 2.0)
        return round(extra_distance * self.config.PRICE_PER_KM, 2)

    def calculate_weight_price(self, weight: float) -> float:
        if weight <= self.config.FREE_WEIGHT:
            return 0.0
        extra_weight = max(0, weight - self.config.FREE_WEIGHT)
        return round(extra_weight * self.config.PRICE_PER_KG, 2)

    def calculate_night_surcharge(
        self,
        base_total: float,
        check_time: Optional[datetime] = None
    ) -> float:
        if self.is_night_time(check_time):
            return round(base_total * self.config.NIGHT_SURCHARGE_RATE, 2)
        return 0.0

    def calculate_weather_surcharge(
        self,
        base_total: float,
        weather: Optional[str] = None
    ) -> float:
        if self.is_bad_weather(weather):
            return round(base_total * self.config.WEATHER_SURCHARGE_RATE, 2)
        return 0.0

    def calculate_urgent_surcharge(
        self,
        base_total: float,
        is_urgent: bool = False
    ) -> float:
        if is_urgent:
            return round(base_total * self.config.URGENT_SURCHARGE_RATE, 2)
        return 0.0

    def calculate_price(
        self,
        order_type: str,
        pickup_latitude: float,
        pickup_longitude: float,
        delivery_latitude: float,
        delivery_longitude: float,
        item_weight: float = 0,
        appointment_time: Optional[datetime] = None,
        is_urgent: bool = False,
        weather: Optional[str] = None
    ) -> Dict:
        distance = self.calculate_distance(
            pickup_latitude, pickup_longitude,
            delivery_latitude, delivery_longitude
        )

        base_price = self.calculate_base_price(order_type)
        distance_price = self.calculate_distance_price(distance)
        weight_price = self.calculate_weight_price(item_weight)

        base_total = base_price + distance_price + weight_price

        night_surcharge = self.calculate_night_surcharge(base_total, appointment_time)
        weather_surcharge = self.calculate_weather_surcharge(base_total, weather)
        urgent_surcharge = self.calculate_urgent_surcharge(base_total, is_urgent)

        total_price = base_total + night_surcharge + weather_surcharge + urgent_surcharge
        total_price = max(total_price, self.config.MIN_DELIVERY_FEE)

        return {
            'distance': distance,
            'base_price': Decimal(str(base_price)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'distance_price': Decimal(str(distance_price)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'weight_price': Decimal(str(weight_price)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'night_surcharge': Decimal(str(night_surcharge)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'weather_surcharge': Decimal(str(weather_surcharge)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'urgent_surcharge': Decimal(str(urgent_surcharge)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_price': Decimal(str(total_price)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        }

    def calculate_rider_earning(self, order_amount: Decimal) -> Dict:
        platform_fee = order_amount * Decimal(str(self.config.PLATFORM_FEE_RATE))
        actual_amount = order_amount - platform_fee
        return {
            'order_amount': order_amount,
            'platform_fee': platform_fee.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'actual_amount': actual_amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        }


pricing_calculator = PricingCalculator()
