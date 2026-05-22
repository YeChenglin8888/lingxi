# 公历农历转换服务
# 使用 lunar_python 库实现双向转换

from datetime import date
from typing import Optional


def _get_lunar():
    from lunar_python import Lunar, Solar
    return Lunar, Solar


class CalendarConverter:
    """公历农历双向转换"""

    def solar_to_lunar(self, year: int, month: int, day: int) -> dict:
        """公历转农历"""
        Lunar, Solar = _get_lunar()
        solar = Solar.fromDate(date(year, month, day))
        lunar = solar.getLunar()

        return {
            "year": lunar.getYear(),
            "month": lunar.getMonth(),
            "day": lunar.getDay(),
            "month_cn": lunar.getMonthInChinese(),
            "day_cn": lunar.getDayInChinese(),
            "year_gan_zhi": lunar.getYearInGanZhi(),
            "is_leap": lunar.getMonth() < 0,
            "solar_date": f"{year}-{month:02d}-{day:02d}",
            "lunar_date": f"农历{lunar.getMonthInChinese()}月{lunar.getDayInChinese()}"
        }

    def lunar_to_solar(self, year: int, month: int, day: int, is_leap: bool = False) -> dict:
        """农历转公历"""
        Lunar, Solar = _get_lunar()
        from lunar_python import Lunar
        lunar = Lunar.fromDate(date(year, month, day))
        lunar_year = year
        lunar_month = -month if is_leap else month
        lunar = Lunar.fromYmd(lunar_year, lunar_month, day)
        solar = lunar.getSolar()

        return {
            "year": solar.getYear(),
            "month": solar.getMonth(),
            "day": solar.getDay(),
            "solar_date": f"{solar.getYear()}-{solar.getMonth():02d}-{solar.getDay():02d}",
            "week": solar.getWeek()
        }

    def get_jie_qi(self, year: int, month: int, day: int) -> Optional[str]:
        """获取节气信息"""
        Lunar, Solar = _get_lunar()
        solar = Solar.fromDate(date(year, month, day))
        lunar = solar.getLunar()
        jq = lunar.getJieQi()
        return jq if jq else None


calendar_converter = CalendarConverter()
