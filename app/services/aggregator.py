import asyncio
import logging
import time
from typing import List, Dict, Optional
from app.models import SearchParams, SearchResponse, HotelGroup, TourItem
from app.connectors.base import BaseTourConnector
from app.connectors.samo import SamoConnector

logger = logging.getLogger(__name__)

class SearchCacheEntry:
    def __init__(self, data: SearchResponse, expires_at: float):
        self.data = data
        self.expires_at = expires_at

class TourAggregatorService:
    def __init__(self):
        self.connectors: List[BaseTourConnector] = []
        self._register_default_connectors()
        self._search_cache: Dict[str, SearchCacheEntry] = {}

    def _register_default_connectors(self):
        # 1. Kompas Tour (Узбекистан)
        self.connectors.append(
            SamoConnector(
                operator_id="kompas",
                name="Kompas Tour",
                base_url="https://online.uz.kompastour.com",
                towns_map={
                    "ташкент": "26",
                    "tashkent": "26",
                    "самарканд": "917",
                    "бухара": "913",
                    "фергана": "1819",
                    "ургенч": "2071"
                },
                states_map={
                    "оаэ": "23",
                    "дубай": "23",
                    "турция": "17",
                    "египет": "37",
                    "мальдивы": "40",
                    "таиланд": "28",
                    "шри-ланка": "27",
                    "вьетнам": "32",
                    "маврикий": "86",
                    "сейшелы": "77",
                    "сейшельские острова": "77",
                    "катар": "111",
                    "азербайджан": "61",
                    "грузия": "30",
                    "китай": "31",
                    "хайнань": "31",
                    "оман": "78",
                    "индия": "6",
                    "япония": "94",
                    "южная корея": "57",
                    "малайзия": "12",
                    "индонезия": "11",
                    "бали": "11"
                }
            )
        )
        # 2. EasyBooking Tours
        self.connectors.append(
            SamoConnector(
                operator_id="easybooking",
                name="EasyBooking",
                base_url="https://tours.easybooking.uz",
                towns_map={
                    "ташкент": "1853",
                    "tashkent": "1853",
                    "самарканд": "1949",
                    "ургенч": "2074"
                },
                states_map={
                    "оаэ": "13",
                    "дубай": "13",
                    "турция": "9",
                    "египет": "10",
                    "мальдивы": "50",
                    "таиланд": "19",
                    "грузия": "29",
                    "азербайджан": "36",
                    "маврикий": "54",
                    "сейшелы": "78",
                    "сейшельские острова": "78",
                    "малайзия": "41",
                    "индонезия": "69",
                    "бали": "69",
                    "китай": "31",
                    "хайнань": "31",
                    "занзибар": "88",
                    "чехия": "28"
                }
            )
        )
        # 3. Selfie Travel
        self.connectors.append(
            SamoConnector(
                operator_id="selfietravel",
                name="Selfie Travel",
                base_url="https://b2b.selfietravel.kz",
                towns_map={
                    "ташкент": "1853",
                    "tashkent": "1853",
                    "самарканд": "2005"
                },
                states_map={
                    "оаэ": "13",
                    "дубай": "13",
                    "египет": "10",
                    "турция": "9",
                    "мальдивы": "50",
                    "катар": "63",
                    "грузия": "29",
                    "азербайджан": "36",
                    "китай": "31",
                    "хайнань": "31",
                    "малайзия": "41",
                    "индонезия": "69",
                    "бали": "69",
                    "чехия": "82"
                }
            )
        )
        # 4. Kazunion
        self.connectors.append(
            SamoConnector(
                operator_id="kazunion",
                name="Kazunion",
                base_url="https://online.kazunion.com",
                towns_map={
                    "ташкент": "839",
                    "tashkent": "839",
                    "самарканд": "838",
                    "ургенч": "1451",
                    "андижан": "1319"
                },
                states_map={
                    "оаэ": "11",
                    "дубай": "11",
                    "турция": "6",
                    "таиланд": "12",
                    "катар": "95",
                    "китай": "19",
                    "хайнань": "19",
                    "вьетнам": "22",
                    "грузия": "43",
                    "азербайджан": "48",
                    "малайзия": "13",
                    "маврикий": "56",
                    "мальдивы": "33",
                    "сейшелы": "52",
                    "сейшельские острова": "52",
                    "оман": "77"
                }
            )
        )
        # 5. Fly Khiva
        self.connectors.append(
            SamoConnector(
                operator_id="flykhiva",
                name="Fly Khiva",
                base_url="https://b2b.flykhiva.travel",
                towns_map={
                    "ташкент": "1853",
                    "tashkent": "1853",
                    "самарканд": "2478"
                },
                states_map={
                    "египет": "10",
                    "турция": "9",
                    "мальдивы": "50",
                    "таиланд": "19",
                    "грузия": "29",
                    "азербайджан": "36",
                    "оман": "76"
                }
            )
        )
        # 6. Right Flight
        self.connectors.append(
            SamoConnector(
                operator_id="rightflight",
                name="Right Flight",
                base_url="https://online.right-flight.org",
                towns_map={
                    "ташкент": "1853",
                    "tashkent": "1853"
                },
                states_map={
                    "оаэ": "13",
                    "дубай": "13",
                    "турция": "9",
                    "китай": "31",
                    "хайнань": "31"
                }
            )
        )
        # 7. Malva Tour
        self.connectors.append(
            SamoConnector(
                operator_id="malva",
                name="Malva Tour",
                base_url="https://malvatouroperator.uz",
                towns_map={
                    "ташкент": "1853",
                    "tashkent": "1853"
                },
                states_map={
                    "турция": "9",
                    "таиланд": "19",
                    "мальдивы": "50",
                    "малайзия": "41",
                    "индонезия": "69",
                    "бали": "69",
                    "азербайджан": "36",
                    "шри-ланка": "52",
                    "филиппины": "79",
                    "кения": "83",
                    "финляндия": "18"
                }
            )
        )
        # 8. Uz-Prestige
        self.connectors.append(
            SamoConnector(
                operator_id="uzprestige",
                name="Uz-Prestige",
                base_url="https://online.uz-prestige.com",
                towns_map={
                    "ташкент": "1853",
                    "tashkent": "1853",
                    "самарканд": "2200"
                },
                states_map={
                    "азербайджан": "36",
                    "вьетнам": "43",
                    "фукуок": "43",
                    "грузия": "29",
                    "египет": "10",
                    "китай": "31",
                    "хайнань": "31",
                    "маврикий": "54",
                    "оаэ": "13",
                    "дубай": "13",
                    "япония": "32"
                }
            )
        )
        # 9. Crystal Bay
        self.connectors.append(
            SamoConnector(
                operator_id="crystalbay",
                name="Crystal Bay",
                base_url="https://booking-uz.crystalbay.com",
                towns_map={
                    "ташкент": "1853",
                    "tashkent": "1853"
                },
                states_map={
                    "вьетнам": "43",
                    "фукуок": "43"
                }
            )
        )

    def get_registered_operators(self) -> List[Dict[str, str]]:
        return [
            {"id": c.operator_id, "name": c.name, "url": c.base_url}
            for c in self.connectors
        ]

    async def search_all(self, params: SearchParams) -> SearchResponse:
        # 1. Сверхбыстрый кэш в памяти (0.001s) — включает ВСЕ параметры поиска
        ages_key = ",".join(str(a) for a in (params.child_ages or []))
        ops_key = ",".join(params.operators or [])
        cache_key = (
            f"{params.city_from}_{params.country}_{params.checkin_from}_{params.checkin_to}_"
            f"{params.nights_from}_{params.nights_to}_{params.adults}_{params.children}_{ages_key}_"
            f"{params.selected_operator}_{ops_key}_{params.hotel_query or ''}_"
            f"{params.only_available_flights}_{params.stars_filter}_{params.meal_filter}_{params.currency}_{params.sort_order}"
        )
        now = time.time()
        if cache_key in self._search_cache:
            entry = self._search_cache[cache_key]
            if now < entry.expires_at:
                logger.info(f"⚡ Мгновенный ответ из кэша (0.001s) для {params.country}")
                return entry.data
            else:
                del self._search_cache[cache_key]

        logger.info(f"Запуск параллельного метапоиска: {params.city_from} -> {params.country} (Оператор: {params.selected_operator}, Сортировка: {params.sort_order})")

        # Выбор туроператоров для запуска
        connectors_to_run = self.connectors
        
        # Если выбран конкретный туроператор в фильтре
        if params.selected_operator and params.selected_operator.lower() not in ["all", "все"]:
            target_id = params.selected_operator.lower()
            connectors_to_run = [c for c in self.connectors if c.operator_id.lower() == target_id or target_id in c.name.lower()]
            if not connectors_to_run:
                return SearchResponse(
                    total_tours=0,
                    total_hotels=0,
                    operators_queried=[params.selected_operator],
                    operators_successful=[],
                    hotels=[],
                    raw_tours_count=0,
                    filter_warning=f"Шлюз туроператора '{params.selected_operator}' требует индивидуальную B2B-авторизацию (API-ключ или логин/пароль агентства). Выберите «Все туроператоры» для мгновенного поиска по открытым шлюзам.",
                )
        elif params.operators:
            op_set = set(o.lower() for o in params.operators)
            connectors_to_run = [c for c in self.connectors if c.operator_id.lower() in op_set or c.name.lower() in op_set]

        tasks = [self._safe_connector_search(c, params) for c in connectors_to_run]
        results_list = await asyncio.gather(*tasks)

        all_tours: List[TourItem] = []
        successful_ops: List[str] = []

        for connector, tours in zip(connectors_to_run, results_list):
            if tours:
                successful_ops.append(connector.name)
                all_tours.extend(tours)

        # Сохраняем доступные категории звезд и типы питания до фильтрации
        available_meals = sorted(list(set(t.meal_type.strip().upper() for t in all_tours if t.meal_type)))
        available_stars = sorted(list(set(t.hotel_stars.strip().upper() for t in all_tours if t.hotel_stars)))

        # Фильтрация по питанию / звездам
        filtered_tours = all_tours

        # 1. Фильтрация по звёздности отеля
        if params.stars_filter and params.stars_filter.upper() != "ALL":
            sf = params.stars_filter.strip().upper()
            allowed_stars = []
            if sf in ["5", "5*", "5★"]:
                allowed_stars = ["5*", "5", "5★", "DELUXE"]
            elif sf in ["4", "4*", "4★"]:
                allowed_stars = ["4*", "4", "4★"]
            elif sf in ["3", "3*", "3★"]:
                allowed_stars = ["3*", "3", "3★"]
            elif sf in ["4_5", "4,5", "4-5"]:
                allowed_stars = ["5*", "5", "5★", "DELUXE", "4*", "4", "4★"]
            elif sf in ["1_2", "1,2", "1-2"]:
                allowed_stars = ["1*", "2*", "1", "2", "HV-2", "APARTMENT"]
            else:
                allowed_stars = [sf]

            def match_stars(hotel_stars: str) -> bool:
                hs = (hotel_stars or "").upper()
                for target in allowed_stars:
                    if target in hs:
                        return True
                return False

            filtered_tours = [t for t in filtered_tours if match_stars(t.hotel_stars)]

        # 2. Фильтрация по типу питания
        if params.meal_filter and params.meal_filter.upper() != "ALL":
            mf = params.meal_filter.strip().upper()
            allowed_meals = []
            if mf in ["ALL_INCLUSIVE", "ALL-INCLUSIVE", "AI_UAI", "ALL_INC"]:
                allowed_meals = ["AI", "UAI", "ВСЁ ВКЛЮЧЕНО", "ALL INCLUSIVE", "ULTRA", "PREMIUM ALL INCLUSIVE", "HIGH CLASS ALL INCLUSIVE"]
            elif mf == "UAI":
                allowed_meals = ["UAI", "ULTRA", "PREMIUM ALL INCLUSIVE", "HIGH CLASS ALL INCLUSIVE", "DELUXE ALL INCLUSIVE", "AI+"]
            elif mf == "AI":
                allowed_meals = ["AI", "ALL INCLUSIVE", "ВСЁ ВКЛЮЧЕНО"]
            elif mf == "FB":
                allowed_meals = ["FB", "FULL BOARD", "ПОЛНЫЙ ПАНСИОН", "FB+"]
            elif mf == "HB":
                allowed_meals = ["HB", "HALF BOARD", "ПОЛУПАНСИОН", "HB+"]
            elif mf == "BB":
                allowed_meals = ["BB", "BED & BREAKFAST", "ЗАВТРАК", "BB+", "BB+HB"]
            elif mf in ["RO", "ROOM ONLY"]:
                allowed_meals = ["RO", "ROOM ONLY", "БЕЗ ПИТАНИЯ", "SC", "BO", "EP"]
            else:
                allowed_meals = [m.strip() for m in mf.split(",") if m.strip()]

            def match_meal(meal_type: str) -> bool:
                mt = (meal_type or "").upper()
                for target in allowed_meals:
                    if target == mt or target in mt:
                        return True
                return False

            filtered_tours = [t for t in filtered_tours if match_meal(t.meal_type)]

        # Проверка отсечения фильтрами
        filter_warning = None
        raw_hotels_group = []
        if all_tours and not filtered_tours:
            raw_hotels_group = self._group_tours_by_hotel(all_tours, params.sort_order)
            meals_str = ", ".join(available_meals[:5]) if available_meals else "другие варианты"
            if params.meal_filter and params.meal_filter.upper() != "ALL":
                filter_warning = f"Туроператоры нашли {len(all_tours)} предложений на эти даты, но с типом питания '{params.meal_filter}' туров нет. На этом направлении отели предлагают: {meals_str}."
            elif params.stars_filter and params.stars_filter.upper() != "ALL":
                filter_warning = f"Туроператоры нашли {len(all_tours)} предложений, но в категории звёзд '{params.stars_filter}' отелей нет. Доступные категории: {', '.join(available_stars[:5])}."

        # Группировка по отелям
        hotel_groups = self._group_tours_by_hotel(filtered_tours, params.sort_order)

        response = SearchResponse(
            total_tours=len(filtered_tours),
            total_hotels=len(hotel_groups),
            operators_queried=[c.name for c in connectors_to_run],
            operators_successful=successful_ops,
            hotels=hotel_groups,
            raw_tours_count=len(all_tours),
            available_meals_found=available_meals,
            available_stars_found=available_stars,
            filter_warning=filter_warning,
            raw_hotels=raw_hotels_group
        )

        # Сохранение в кэш на 5 минут (300 сек)
        if len(self._search_cache) > 200:
            self._search_cache = {k: v for k, v in self._search_cache.items() if now < v.expires_at}
        self._search_cache[cache_key] = SearchCacheEntry(response, now + 300.0)

        return response

    async def _safe_connector_search(self, connector: BaseTourConnector, params: SearchParams) -> List[TourItem]:
        try:
            return await asyncio.wait_for(connector.search(params), timeout=18.0)
        except asyncio.TimeoutError:
            logger.warning(f"[{connector.name}] Превышен таймаут 18с — пропущен для сохранения скорости")
            return []
        except Exception as e:
            logger.error(f"Ошибка в коннекторе {connector.name}: {e}")
            return []

    def _resolve_hotel_image(self, hotel_name: str, resort: str) -> str:
        h = hotel_name.lower()
        r = resort.lower() if resort else ""
        if "rixos" in h:
            return "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=600&q=80"
        if "atlantis" in h:
            return "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=600&q=80"
        if "hilton" in h:
            return "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
        if "marriott" in h:
            return "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=600&q=80"
        if "albatros" in h:
            return "https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?auto=format&fit=crop&w=600&q=80"
        if "radisson" in h:
            return "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=600&q=80"
        if "sheraton" in h or "le meridien" in h:
            return "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=600&q=80"
        if "дубай" in r or "dubai" in r or "оаэ" in r:
            return "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=600&q=80"
        if "шарм" in r or "хургада" in r or "египет" in r:
            return "https://images.unsplash.com/photo-1539650116574-8efeb43e2750?auto=format&fit=crop&w=600&q=80"
        if "анталья" in r or "бодрум" in r or "турция" in r:
            return "https://images.unsplash.com/photo-1527838832700-5059252407fa?auto=format&fit=crop&w=600&q=80"
        if "мальдивы" in r or "maldives" in r:
            return "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=600&q=80"
        if "пхукет" in r or "паттайя" in r or "таиланд" in r:
            return "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=600&q=80"
        return "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"

    def _group_tours_by_hotel(self, tours: List[TourItem], sort_order: str = "price_asc") -> List[HotelGroup]:
        groups: Dict[str, List[TourItem]] = {}

        for tour in tours:
            name_norm = tour.hotel_name.strip()
            key = name_norm.lower()
            key = key.replace(" hotel", "").replace(" resort", "").replace(" spa", "").strip()

            if key not in groups:
                groups[key] = []
            groups[key].append(tour)

        result_groups: List[HotelGroup] = []
        for _, items in groups.items():
            reverse_sort = (sort_order == "price_desc")
            items_sorted = sorted(items, key=lambda x: x.price, reverse=reverse_sort)
            
            prices = [x.price for x in items_sorted]
            min_p = min(prices)
            max_p = max(prices)

            first = items_sorted[0]
            hotel_img = self._resolve_hotel_image(first.hotel_name, first.resort)
            group = HotelGroup(
                hotel_name=first.hotel_name,
                hotel_stars=first.hotel_stars,
                resort=first.resort,
                min_price=min_p,
                max_price=max_p,
                currency=first.currency,
                variants_count=len(items_sorted),
                image_url=hotel_img,
                tours=items_sorted
            )
            result_groups.append(group)

        if sort_order == "price_desc":
            result_groups.sort(key=lambda x: x.max_price, reverse=True)
        else:
            result_groups.sort(key=lambda x: x.min_price)

        return result_groups
