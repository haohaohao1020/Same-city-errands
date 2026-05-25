import math
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass
from models import Rider, Order


@dataclass
class DispatchConfig:
    MAX_DISPATCH_RADIUS_KM: float = 5.0
    MIN_RIDER_RATING: float = 3.5
    MAX_ACTIVE_ORDERS: int = 3
    DISPATCH_TIMEOUT_SECONDS: int = 30
    RATING_WEIGHT: float = 0.3
    DISTANCE_WEIGHT: float = 0.4
    ORDERS_WEIGHT: float = 0.2
    ONTIME_WEIGHT: float = 0.1


class OrderDispatcher:
    def __init__(self, config: Optional[DispatchConfig] = None):
        self.config = config or DispatchConfig()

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

    def calculate_ontime_score(self, rider: Rider) -> float:
        if rider.total_orders == 0:
            return 1.0
        return min(rider.total_orders / 100, 1.0)

    def calculate_rider_score(
        self,
        rider: Rider,
        order: Order,
        active_orders_count: int = 0
    ) -> Dict:
        if rider.current_latitude is None or rider.current_longitude is None:
            return {
                'rider_id': rider.id,
                'score': 0,
                'distance': float('inf'),
                'eligible': False
            }

        distance = self.calculate_distance(
            rider.current_latitude, rider.current_longitude,
            order.pickup_latitude, order.pickup_longitude
        )

        if distance > self.config.MAX_DISPATCH_RADIUS_KM:
            return {
                'rider_id': rider.id,
                'score': 0,
                'distance': distance,
                'eligible': False
            }

        if rider.rating < self.config.MIN_RIDER_RATING:
            return {
                'rider_id': rider.id,
                'score': 0,
                'distance': distance,
                'eligible': False
            }

        if active_orders_count >= self.config.MAX_ACTIVE_ORDERS:
            return {
                'rider_id': rider.id,
                'score': 0,
                'distance': distance,
                'eligible': False
            }

        distance_score = 1.0 - (distance / self.config.MAX_DISPATCH_RADIUS_KM)
        rating_score = (rider.rating - 3.5) / 1.5
        rating_score = max(0, min(rating_score, 1.0))
        orders_score = 1.0 - (active_orders_count / self.config.MAX_ACTIVE_ORDERS)
        ontime_score = self.calculate_ontime_score(rider)

        total_score = (
            self.config.DISTANCE_WEIGHT * distance_score
            + self.config.RATING_WEIGHT * rating_score
            + self.config.ORDERS_WEIGHT * orders_score
            + self.config.ONTIME_WEIGHT * ontime_score
        )

        return {
            'rider_id': rider.id,
            'score': round(total_score, 4),
            'distance': distance,
            'eligible': True
        }

    def find_best_rider(
        self,
        riders: List[Rider],
        order: Order,
        rider_active_orders: Dict[int, int]
    ) -> Optional[Dict]:
        eligible_riders = []

        for rider in riders:
            if not rider.is_online:
                continue
            active_count = rider_active_orders.get(rider.id, 0)
            result = self.calculate_rider_score(rider, order, active_count)
            if result['eligible']:
                eligible_riders.append(result)

        if not eligible_riders:
            return None

        eligible_riders.sort(key=lambda x: x['score'], reverse=True)
        return eligible_riders[0]

    def get_nearby_riders(
        self,
        riders: List[Rider],
        order: Order,
        rider_active_orders: Dict[int, int],
        limit: int = 10
    ) -> List[Dict]:
        eligible_riders = []

        for rider in riders:
            if not rider.is_online:
                continue
            active_count = rider_active_orders.get(rider.id, 0)
            result = self.calculate_rider_score(rider, order, active_count)
            if result['eligible']:
                eligible_riders.append(result)

        eligible_riders.sort(key=lambda x: x['score'], reverse=True)
        return eligible_riders[:limit]


order_dispatcher = OrderDispatcher()
