import math
from typing import Tuple


# 时辰对应表（北京时间）
SHICHEN_MAP = [
    (23, 1, "子"),   # 子时 23:00-01:00
    (1, 3, "丑"),    # 丑时 01:00-03:00
    (3, 5, "寅"),    # 寅时 03:00-05:00
    (5, 7, "卯"),    # 卯时 05:00-07:00
    (7, 9, "辰"),    # 辰时 07:00-09:00
    (9, 11, "巳"),   # 巳时 09:00-11:00
    (11, 13, "午"),  # 午时 11:00-13:00
    (13, 15, "未"),  # 未时 13:00-15:00
    (15, 17, "申"),  # 申时 15:00-17:00
    (17, 19, "酉"),  # 酉时 17:00-19:00
    (19, 21, "戌"),  # 戌时 19:00-21:00
    (21, 23, "亥"),  # 亥时 21:00-23:00
]


class SolarTimeService:
    """真太阳时校正服务"""

    def correct(self, longitude: float, local_hour: int, local_minute: int,
                local_second: int = 0, date_offset_days: int = 0) -> dict:
        """
        根据经纬度校正为真太阳时

        Args:
            longitude: 经度（东经为正）
            local_hour: 当地时钟小时（北京时间）
            local_minute: 分钟
            local_second: 秒
            date_offset_days: 日期偏移（用于均时差计算，按年积日近似）

        Returns:
            真太阳时结果
        """
        # 1. 经度校正：北京标准时间基于东经120度
        lng_diff = longitude - 120.0
        # 每度4分钟
        lng_correction_min = lng_diff * 4.0

        # 2. 均时差校正（Equation of Time，简化公式）
        eot_min = self._equation_of_time(date_offset_days)

        # 3. 计算真太阳时
        total_minutes = local_hour * 60 + local_minute + local_second / 60.0
        true_solar_min = total_minutes + lng_correction_min + eot_min

        # 处理跨天
        day_offset = 0
        if true_solar_min < 0:
            true_solar_min += 1440
            day_offset = -1
        elif true_solar_min >= 1440:
            true_solar_min -= 1440
            day_offset = 1

        true_hour = int(true_solar_min // 60)
        true_minute = int(true_solar_min % 60)

        # 判断时辰
        shichen_name, shichen_index = self._get_shichen(true_hour, true_minute)

        # 区分早子时和晚子时
        is_early_zi = False
        is_late_zi = False
        if shichen_name == "子":
            if true_hour == 0:
                is_early_zi = True
            elif true_hour == 23:
                is_late_zi = True

        return {
            "input_time": f"{local_hour:02d}:{local_minute:02d}",
            "true_solar_time": f"{true_hour:02d}:{true_minute:02d}",
            "lng_correction_min": round(lng_correction_min, 2),
            "eot_correction_min": round(eot_min, 2),
            "shichen": shichen_name,
            "shichen_index": shichen_index,
            "shichen_range": self._shichen_range(shichen_name),
            "is_early_zi": is_early_zi,
            "is_late_zi": is_late_zi,
            "day_offset": day_offset
        }

    def _equation_of_time(self, day_of_year: int) -> float:
        """均时差（简化公式），单位：分钟"""
        if day_of_year <= 0:
            day_of_year = 172  # 默认用年中值
        B = math.radians((360 / 365) * (day_of_year - 81))
        eot = 9.87 * math.sin(2 * B) - 7.53 * math.cos(B) - 1.5 * math.sin(B)
        return eot

    def _get_shichen(self, hour: int, minute: int) -> Tuple[str, int]:
        """根据时间确定时辰"""
        total_min = hour * 60 + minute

        for i, (start, end, name) in enumerate(SHICHEN_MAP):
            start_min = start * 60
            end_min = end * 60

            if start > end:  # 子时跨天 23-01
                if total_min >= start_min or total_min < end_min:
                    return name, i
            else:
                if start_min <= total_min < end_min:
                    return name, i

        return "子", 0

    def _shichen_range(self, name: str) -> str:
        for start, end, n in SHICHEN_MAP:
            if n == name:
                return f"{start:02d}:00-{end:02d}:00"
        return ""


solar_time_service = SolarTimeService()
