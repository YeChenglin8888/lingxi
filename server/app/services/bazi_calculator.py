# 八字排盘核心算法
# 使用 lunar_python 库计算四柱八字

import logging
from datetime import date, datetime
from typing import Optional, List
from app.services.solar_time import solar_time_service
from app.services.calendar_converter import calendar_converter

logger = logging.getLogger(__name__)


class BaziCalculator:
    """八字排盘计算器"""

    # 天干
    TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]

    # 地支
    DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

    # 五行
    WU_XING = {
        "甲": "木", "乙": "木",
        "丙": "火", "丁": "火",
        "戊": "土", "己": "土",
        "庚": "金", "辛": "金",
        "壬": "水", "癸": "水",
        "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土",
        "巳": "火", "午": "火", "未": "土", "申": "金", "酉": "金",
        "戌": "土", "亥": "水"
    }

    # 地支藏干
    CANG_GAN = {
        "子": ["癸"],
        "丑": ["己", "癸", "辛"],
        "寅": ["甲", "丙", "戊"],
        "卯": ["乙"],
        "辰": ["戊", "乙", "癸"],
        "巳": ["丙", "戊", "庚"],
        "午": ["丁", "己"],
        "未": ["己", "丁", "乙"],
        "申": ["庚", "壬", "戊"],
        "酉": ["辛"],
        "戌": ["戊", "辛", "丁"],
        "亥": ["壬", "甲"]
    }

    # 十神关系（以日主为中心）
    def _get_shi_shen(self, day_gan: str, target_gan: str) -> str:
        """计算十神关系"""
        if target_gan not in self.TIAN_GAN:
            return ""

        day_idx = self.TIAN_GAN.index(day_gan)
        target_idx = self.TIAN_GAN.index(target_gan)

        # 同五行
        same_element = (day_idx % 2) == (target_idx % 2)

        # 计算五行关系
        day_wuxing = self.WU_XING[day_gan]
        target_wuxing = self.WU_XING[target_gan]

        wuxing_order = ["木", "火", "土", "金", "水"]
        day_wx_idx = wuxing_order.index(day_wuxing)
        target_wx_idx = wuxing_order.index(target_wuxing)

        diff = (target_wx_idx - day_wx_idx) % 5

        # 十神映射
        shishen_map = {
            0: ("比肩", "劫财"),  # 同我
            1: ("食神", "伤官"),  # 我生
            2: ("偏财", "正财"),  # 我克
            3: ("七杀", "正官"),  # 克我
            4: ("偏印", "正印"),  # 生我
        }

        if diff in shishen_map:
            return shishen_map[diff][0 if same_element else 1]
        return ""

    def calculate(self, year: int, month: int, day: int, hour: int, minute: int,
                  longitude: float = 120.0, latitude: float = 30.0,
                  gender: str = "男", is_lunar: bool = False,
                  is_leap_month: bool = False) -> dict:
        """
        计算八字四柱

        Args:
            year: 年
            month: 月
            day: 日
            hour: 时（北京时间）
            minute: 分
            longitude: 经度（用于真太阳时校正）
            latitude: 纬度
            gender: 性别
            is_lunar: 是否农历
            is_leap_month: 是否闰月

        Returns:
            八字排盘结果
        """
        # 1. 农历转公历
        if is_lunar:
            solar_date = calendar_converter.lunar_to_solar(year, month, day, is_leap_month)
            year, month, day = solar_date["year"], solar_date["month"], solar_date["day"]

        # 2. 真太阳时校正
        solar_result = solar_time_service.correct(longitude, hour, minute)

        true_hour = int(solar_result["true_solar_time"].split(":")[0])
        shichen = solar_result["shichen"]
        day_offset = solar_result["day_offset"]

        # 如果跨天，调整日期
        if day_offset != 0:
            from datetime import timedelta
            adjusted_date = date(year, month, day) + timedelta(days=day_offset)
            year, month, day = adjusted_date.year, adjusted_date.month, adjusted_date.day

        # 3. 使用 lunar_python 计算四柱
        from lunar_python import Solar
        solar = Solar.fromDate(datetime(year, month, day, true_hour, minute))
        lunar = solar.getLunar()
        bazi = lunar.getEightChar()

        # 4. 获取四柱（lunar_python API 返回字符串）
        year_gan = bazi.getYearGan()
        year_zhi = bazi.getYearZhi()
        year_gan_zhi = bazi.getYear()

        month_gan = bazi.getMonthGan()
        month_zhi = bazi.getMonthZhi()
        month_gan_zhi = bazi.getMonth()

        day_gan = bazi.getDayGan()
        day_zhi = bazi.getDayZhi()
        day_gan_zhi = bazi.getDay()

        hour_gan = bazi.getTimeGan()
        hour_zhi = bazi.getTimeZhi()
        hour_gan_zhi = bazi.getTime()

        # 5. 组装结果
        result = {
            "input": {
                "year": year,
                "month": month,
                "day": day,
                "hour": hour,
                "minute": minute,
                "longitude": longitude,
                "latitude": latitude,
                "gender": gender,
                "is_lunar": is_lunar
            },
            "solar_time": solar_result,
            "four_pillars": {
                "year": {
                    "gan": year_gan,
                    "zhi": year_zhi,
                    "gan_zhi": year_gan_zhi,
                    "wuxing": {
                        "gan": self.WU_XING.get(year_gan, ""),
                        "zhi": self.WU_XING.get(year_zhi, "")
                    },
                    "canggan": self.CANG_GAN.get(year_zhi, [])
                },
                "month": {
                    "gan": month_gan,
                    "zhi": month_zhi,
                    "gan_zhi": month_gan_zhi,
                    "wuxing": {
                        "gan": self.WU_XING.get(month_gan, ""),
                        "zhi": self.WU_XING.get(month_zhi, "")
                    },
                    "canggan": self.CANG_GAN.get(month_zhi, [])
                },
                "day": {
                    "gan": day_gan,
                    "zhi": day_zhi,
                    "gan_zhi": day_gan_zhi,
                    "wuxing": {
                        "gan": self.WU_XING.get(day_gan, ""),
                        "zhi": self.WU_XING.get(day_zhi, "")
                    },
                    "canggan": self.CANG_GAN.get(day_zhi, [])
                },
                "hour": {
                    "gan": hour_gan,
                    "zhi": hour_zhi,
                    "gan_zhi": hour_gan_zhi,
                    "wuxing": {
                        "gan": self.WU_XING.get(hour_gan, ""),
                        "zhi": self.WU_XING.get(hour_zhi, "")
                    },
                    "canggan": self.CANG_GAN.get(hour_zhi, [])
                }
            },
            "day_master": {
                "gan": day_gan,
                "zhi": day_zhi,
                "wuxing": self.WU_XING.get(day_gan, ""),
                "shishen": "日主"
            },
            "shishen": self._calculate_shishen(day_gan, [year_gan, month_gan, day_gan, hour_gan], [year_zhi, month_zhi, day_zhi, hour_zhi]),
            "wuxing_count": self._count_wuxing([year_gan, year_zhi, month_gan, month_zhi, day_gan, day_zhi, hour_gan, hour_zhi]),
            "dayun": self._calculate_dayun(bazi, gender),
            "liunian": self._calculate_liunian(bazi)
        }

        return result

    def _calculate_shishen(self, day_gan: str, gan_list: list, zhi_list: list) -> dict:
        """计算十神配置"""
        result = {}
        pillar_names = ["year", "month", "day", "hour"]

        for i, pillar_name in enumerate(pillar_names):
            gan = gan_list[i]
            zhi = zhi_list[i]

            # 日主本身
            if pillar_name == "day":
                result[pillar_name] = {
                    "gan_shishen": "日主",
                    "zhi_shishen": "",
                    "canggan_shishen": []
                }
            else:
                # 天干十神
                gan_shishen = self._get_shi_shen(day_gan, gan)

                # 地支藏干十神
                canggan = self.CANG_GAN.get(zhi, [])
                canggan_shishen = [self._get_shi_shen(day_gan, cg) for cg in canggan]

                result[pillar_name] = {
                    "gan_shishen": gan_shishen,
                    "zhi_shishen": "",
                    "canggan_shishen": canggan_shishen
                }

        return result

    def _count_wuxing(self, elements: list) -> dict:
        """统计五行数量"""
        count = {"金": 0, "木": 0, "水": 0, "火": 0, "土": 0}
        for e in elements:
            wx = self.WU_XING.get(e)
            if wx:
                count[wx] += 1
        return count

    def _calculate_dayun(self, bazi, gender: str) -> list:
        """计算大运"""
        try:
            dayun = bazi.getYun(gender == "男")
            result = []
            for dy in dayun:
                result.append({
                    "start_age": dy.getStartAge(),
                    "end_age": dy.getEndAge(),
                    "gan_zhi": dy.getGanZhi(),
                    "gan": dy.getGan(),
                    "zhi": dy.getZhi()
                })
            return result
        except Exception as e:
            logger.warning(f"计算大运失败: {e}")
            return []

    def _calculate_liunian(self, bazi) -> list:
        """计算流年"""
        try:
            # 获取当前年份的流年信息
            from datetime import datetime
            now = datetime.now()
            current_year = now.year

            result = []
            for i in range(10):
                year = current_year + i
                from lunar_python import Solar
                solar = Solar.fromDate(datetime(year, 1, 1))
                lunar = solar.getLunar()
                result.append({
                    "year": year,
                    "gan_zhi": lunar.getYearInGanZhi(),
                    "gan": lunar.getYearGan(),
                    "zhi": lunar.getYearZhi()
                })
            return result
        except Exception as e:
            logger.warning(f"计算流年失败: {e}")
            return []


bazi_calculator = BaziCalculator()
