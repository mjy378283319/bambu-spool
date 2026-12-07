"""静态对照表：机型、材料、品牌皮重、颜色、HMS 错误码。

数据来源：greghesp/ha-bambulab 的 const.py（机型枚举、HMS 模块、阶段名）
         + Mars Printer Hub 开放接口文档暴露的型号码映射。
"""
from __future__ import annotations

# ── 机型代码映射 ────────────────────────────────────────────────
MODEL_CODE_TO_NAME = {
    "BL-P001": "X1C",
    "C11": "P1P",
    "C12": "P1S",
    "C13": "X1E",
    "N1": "A1 mini",
    "N2S": "A1",
    "N6-V2": "X2D",
    "N7-V2": "P2S",
    "O1C2-V2": "H2C",
    "O1D": "H2D",
    "O1S": "H2S",
}

# 型号 -> 是否支持腔温 / 摄像头等，用于界面按需展示
MODEL_FEATURES = {
    "X1C": {"chamber_temp": True, "camera": True},
    "X1E": {"chamber_temp": True, "camera": True},
    "P1P": {"chamber_temp": False, "camera": True},
    "P1S": {"chamber_temp": True, "camera": True},
    "A1": {"chamber_temp": False, "camera": True},
    "A1 mini": {"chamber_temp": False, "camera": True},
    "P2S": {"chamber_temp": True, "camera": True},
    "H2D": {"chamber_temp": True, "camera": True},
    "H2S": {"chamber_temp": True, "camera": True},
    "H2C": {"chamber_temp": True, "camera": True},
}

# ── 打印状态 ────────────────────────────────────────────────────
GCODE_STATE_LABELS = {
    "IDLE": "空闲",
    "PREPARE": "准备中",
    "RUNNING": "打印中",
    "PAUSE": "已暂停",
    "FINISH": "已完成",
    "FAILED": "失败",
    "SLICING": "切片中",
    "INIT": "初始化",
    "OFFLINE": "离线",
}

# 运行中的状态集合：任务结束判定要用
ACTIVE_STATES = {"PREPARE", "RUNNING", "PAUSE"}
TERMINAL_STATES = {"FINISH", "FAILED", "IDLE", "OFFLINE"}

# 阶段名，来自 ha-bambulab const.py 的 CURRENT_STAGE_IDS
STAGE_LABELS = {
    -1: "空闲", 0: "打印中", 1: "自动调平", 2: "热床预热", 3: "振动补偿",
    4: "换料中", 5: "暂停等待", 6: "断料暂停", 7: "加热喷嘴", 8: "挤出校准",
    9: "扫描热床", 10: "首层检测", 11: "识别热床板", 12: "激光雷达校准",
    13: "回零", 14: "清洁喷嘴", 15: "检查喷嘴温度", 16: "用户暂停",
    17: "前门异常暂停", 19: "挤出流量校准", 22: "退料中", 23: "丢步暂停",
    24: "进料中", 25: "电机噪声校准", 26: "AMS 掉线暂停", 29: "腔体降温",
    30: "用户 G 代码暂停", 33: "切刀异常暂停", 34: "首层异常暂停",
    35: "喷嘴堵塞暂停", 42: "检查门盖", 49: "腔体加热", 51: "打印校准线",
    52: "检查材料", 58: "热预处理", 63: "等待腔温平衡", 66: "净化腔体空气",
    72: "热端类型检测", 73: "热床板对齐检测", 77: "准备 AMS", 255: "空闲",
}

AMS_MODEL_LABELS = {
    "AMS": "AMS",
    "AMS Lite": "AMS Lite",
    "AMS 2 Pro": "AMS 2 Pro",
    "AMS HT": "AMS HT",
}

# ── HMS 错误码 ─────────────────────────────────────────────────
HMS_SEVERITY = {
    1: "致命",
    2: "严重",
    3: "一般",
    4: "提示",
}

HMS_MODULE_BY_CODE = {
    0x05: "主板",
    0x0C: "视觉模组",
    0x07: "AMS",
    0x08: "工具头",
    0x03: "运动控制",
}


def hms_severity(code: int) -> str:
    return HMS_SEVERITY.get((code >> 16) & 0xFF, "未知")


def hms_module(code: int) -> str:
    return HMS_MODULE_BY_CODE.get((code >> 24) & 0xFF, "未知")


def hms_text(attr: int, code: int) -> str:
    return f"HMS_{attr:08X}_{code:08X}"


# ── 材料与皮重 ─────────────────────────────────────────────────
# 2026-09-19 反馈：原 29 项里 TPU/TPU-AMS、PA/PA6-CF/PAHT-CF、PETG/PETG-HT
# 这类变体挤在下拉里像重复项。收成常用清单；料盘弹窗的材料框已改成可搜索
# 组合框，冷门材料（PLA-AERO、TPU-AMS、PCTG…）直接打字即可，不做限制。
# 旧库里的 PETG-HT 等历史写法照常显示，不受此清单影响。
MATERIALS = [
    "PLA", "PLA+", "PLA-CF", "PETG", "PETG-HF", "PETG-CF", "ABS", "ASA",
    "PC", "PA", "PA-CF", "TPU", "PVA", "BVOH", "HIPS", "PPS", "其他",
]

# ── 外观（表面工艺） ────────────────────────────────────────────
# 「外观」是耗材的表面质感，和材料、颜色各自独立：同样是 PLA 黑色，
# 普通、哑光、丝绸是三种不同的货，价格也不一样。所以要单独存一列。
FINISH_PRESETS = [
    "普通", "亮面", "哑光", "磨砂", "丝绸", "珠光", "金属",
    "半透", "透明", "渐变", "双色", "木纹", "碳纤", "夜光", "其他",
]

# 中英别名 -> 规范名（键按「小写 + 去空格」归一）
FINISH_ALIASES: dict[str, str] = {
    "matte": "哑光",
    "matt": "哑光",
    "silk": "丝绸",
    "silky": "丝绸",
    "glossy": "亮面",
    "gloss": "亮面",
    "basic": "普通",
    "standard": "普通",
    "normal": "普通",
    "frosted": "磨砂",
    "translucent": "半透",
    "transparent": "透明",
    "clear": "透明",
    "metallic": "金属",
    "sparkle": "珠光",
    "glow": "夜光",
    "luminous": "夜光",
    "wood": "木纹",
    "cf": "碳纤",
    "carbon": "碳纤",
    "rainbow": "渐变",
    "gradient": "渐变",
    "dualtone": "双色",
    "twotone": "双色",
    # 中文写法：牌子上印的是「丝滑」「丝光」的比「丝绸」还多
    "丝滑": "丝绸",
    "丝光": "丝绸",
    "丝绸面": "丝绸",
    "磨砂面": "磨砂",
    "半透明": "半透",
}
_FINISH_LOOKUP: dict[str, str] = {f.lower().replace(" ", ""): f for f in FINISH_PRESETS}
_FINISH_LOOKUP.update({k.lower().replace(" ", ""): v for k, v in FINISH_ALIASES.items()})

# 从颜色名里反推外观的关键词，**顺序敏感**：
#   - 丝绸要在哑光前面：「丝绸哑光」该算丝绸（那是丝绸料的表面光泽）；
#   - 半透要在透明前面：「半透明黑」里同时含「半透」和「透明」，
#     透明排在前面的话半透盘会被判成全透明（踩过）。
_FINISH_KEYWORDS = [
    ("丝绸", "丝绸"), ("silk", "丝绸"), ("丝滑", "丝绸"), ("丝光", "丝绸"),
    ("哑光", "哑光"), ("磨砂", "磨砂"), ("matte", "哑光"), ("matt", "哑光"),
    ("珠光", "珠光"), ("金属", "金属"), ("metallic", "金属"),
    ("夜光", "夜光"), ("glow", "夜光"), ("luminous", "夜光"),
    ("半透", "半透"), ("translucent", "半透"),
    ("透明", "透明"), ("clear", "透明"),
    ("渐变", "渐变"), ("rainbow", "渐变"), ("gradient", "渐变"),
    ("双色", "双色"), ("twotone", "双色"),
    ("木纹", "木纹"), ("wood", "木纹"),
    ("碳纤", "碳纤"), ("carbon", "碳纤"),
    ("亮面", "亮面"), ("gloss", "亮面"),
]


def normalize_finish(value: str) -> str:
    """把外观写法归一到预设名（matte → 哑光），未收录的自定义值原样保留。"""
    name = (value or "").strip()
    if not name:
        return ""
    return _FINISH_LOOKUP.get(name.lower().replace(" ", ""), name)


def infer_finish(color_name: str) -> str:
    """从颜色名里猜外观。只用于老数据回填与「按槽位建料盘」的预填。

    历史版本里「外观」是接口层用 `"哑光" in color_name` 现算的假字段，
    回填时沿用同一套规则，升级后界面显示不变。
    """
    text = (color_name or "").lower()
    for keyword, finish in _FINISH_KEYWORDS:
        if keyword in text:
            return finish
    return "普通"


# 品牌 -> 空盘皮重（g）。多数塑料盘在 190~250g，纸质盘更轻。
#
# 数据来源分两类，**列表第一个是首选档**（新建料盘时自动带出来的那个）：
#   · 用户实测称重：大简 254（2026-10-30 重新上秤，原 239 作废）/ Polymaker 150 / 拓竹 239 /
#     魔创 220 / 兰博 160 / Kexcelled 239 / 爱酷乐 239。这些是真实上秤的数字，
#     优先于厂商规格 —— 同品牌不同批次/不同产线会换盘型，称重比标称可信。
#   · 官方规格或估算（未实测的品牌），注释里标明「估算」。
#
# 注意：一个品牌只保留一条规范名（中文名优先），不要同时写「Bambu Lab」和
# 「拓竹」这类中英双份——那会让新建料盘的品牌下拉框出现重复项。
# 历史数据里的英文写法由下面的 BRAND_ALIASES 统一归并。
BRAND_SPOOL_WEIGHTS: dict[str, list[float]] = {
    # 顺序即下拉框顺序：前 10 按用户指定（2026-12-07），其余按拼音/字母序。
    # 「其他」由 BRAND_PRESETS 在末尾补上；自定义品牌由 brand_choices() 追加。
    "Polymaker": [150.0, 220.0],      # 实测 150g（纸盘）；旧塑料盘 220g
    "大简": [254.0, 150.0],            # 实测 254g（2026-10-30 上秤）；纸盘约 150g
    "点维": [172.0],                    # 实测 172g（2026-12-05 用户上秤）
    "Kexcelled": [239.0, 240.0],       # 实测 239g（与 240g 规格同档）
    "魔创": [220.0, 200.0],            # 实测 220g；另一档 200g 估算
    "拓竹": [239.0, 190.0],            # 实测 239g；另一档 190g 可重复使用盘
    "R3D": [200.0],                    # 实测 200g（2026-12-05 用户上秤）
    "彩多屋": [200.0],                 # 官网未公布空盘重量，估算值，建议称重校准
    "兰博": [160.0, 200.0],            # 实测 160g；另一档 200g 估算
    "爱丽兹 Allizz": [200.0],          # 官网未公布空盘重量，估算值，建议称重校准
    # ↓ 其余按拼音/字母序（localeCompare("zh")）：中文按拼音，英文按字母
    "阿米阿米": [200.0],                # 估算值，建议称重校准
    "爱酷乐": [239.0],                 # 实测 239g
    "巴斯夫": [1000.0],                 # 估算值（1kg 标准盘），建议称重校准
    "没毛病": [200.0],                  # 估算值，建议称重校准
    "锐造": [200.0],                   # 官网未公布空盘重量，估算值，建议称重校准
    "三绿 Sunlu": [200.0],             # 估算值，建议称重校准
    "闪铸": [200.0],                   # 估算值，建议称重校准
    "天瑞": [200.0],                   # 官网未公布空盘重量，估算值，建议称重校准
    "易泰龙": [1000.0],                 # 估算值（1kg 标准盘），建议称重校准
    "卓普": [200.0],                    # 估算值，建议称重校准
    "eSUN易生": [200.0],               # 估算值，建议称重校准
    "FULLJOY": [1000.0],                # 估算值（1kg 标准盘），建议称重校准
    "FusRock": [200.0],                # 估算值，建议称重校准
    "GEEK极客": [200.0],                # 估算值，建议称重校准
    "iBOSS": [200.0],                  # 官网未公布空盘重量，估算值，建议称重校准
    "Inslogic": [200.0],               # 估算值，建议称重校准
    "JAYO": [140.0, 200.0],            # 纸盘约 140g / 塑料盘约 200g（估算，建议称重校准）
    "Nature3d": [200.0],               # 估算值，建议称重校准
    "Raise3D": [200.0],                 # 估算值，建议称重校准
}
# 说明：eSUN易生 / 三绿 Sunlu 已于 2026-10 补齐色卡后重新上架（老别名
# esun/易生/三绿/sunlu 等同步指回规范名，见下方 BRAND_ALIASES）。
# 创想三维 Creality / Overture / Prusament 仍在下架名单：
# 曾经在列表里，现已按下架处理（用不到的品牌留在下拉里只会拖长候选）。
# 老库里若有这些品牌的料盘，数据不动，只是不再出现在预设中；
# 用户如果想再要，可以在「设置 → 自定义品牌」里自己加回来。

# 品牌别名 -> 规范名。键统一按「小写 + 去掉空格」归一，值必须是
# BRAND_SPOOL_WEIGHTS 里的规范名（或用户自定义的写法）。
# 常用于：老数据里存的英文名、第三方导入的简写、用户在输入框里手打的变体。
BRAND_ALIASES: dict[str, str] = {
    "rmereme": "阿米阿米",
    "rmer": "阿米阿米",
    "armyarmy": "阿米阿米",
    "阿米": "阿米阿米",
    "geek": "GEEK极客",
    "geek极客": "GEEK极客",
    "极客": "GEEK极客",
    "byehassle": "没毛病",
    "buyhassle": "没毛病",
    "没毛病耗材": "没毛病",
    "bambulab": "拓竹",
    "bambulab拓竹": "拓竹",
    "拓竹科技": "拓竹",
    "bambu": "拓竹",
    "polymaker": "Polymaker",
    "poly maker": "Polymaker",
    "kexcelled": "Kexcelled",
    "kecelled": "Kexcelled",
    "allizz": "爱丽兹 Allizz",
    "爱丽兹": "爱丽兹 Allizz",
    "icool": "爱酷乐",
    "icool3d": "爱酷乐",
    "爱酷": "爱酷乐",
    "爱酷乐3d": "爱酷乐",
    "大简petg": "大简",
    "ruizao": "锐造",
    "锐造新材": "锐造",
    "锐造新材料": "锐造",
    "jayo": "JAYO",
    "jayo3d": "JAYO",
    "tinmorry": "天瑞",
    "tinmore": "天瑞",
    "天瑞科技": "天瑞",
    "iboss": "iBOSS",
    "i boss": "iBOSS",
    "r3d": "R3D",
    "r3d印维": "R3D",
    "印维": "R3D",
    "cailab": "彩多屋",
    "cailab3d": "彩多屋",
    "彩多屋cailab": "彩多屋",
    "彩多屋旗舰店": "彩多屋",
    "sunlu": "三绿 Sunlu",
    "三绿": "三绿 Sunlu",
    "三绿sunlu": "三绿 Sunlu",
    "esun": "eSUN易生",
    "esun易生": "eSUN易生",
    "易生": "eSUN易生",
    "inslogic": "Inslogic",
    "fusrock": "FusRock",
    "flashforge": "闪铸",
    "闪铸科技": "闪铸",
    "闪铸三维": "闪铸",
    "nature3d": "Nature3d",
    "nature3d造物新材料": "Nature3d",
    "造物新材料": "Nature3d",
    "造物新材料工厂店": "Nature3d",
    "zhuopu": "卓普",
    "cc3d": "卓普",
    "卓普cc3d": "卓普",
    "卓普新材料": "卓普",
    "杭州卓普": "卓普",
    "dowell": "点维",
    "dowell3d": "点维",
    "点维dowell": "点维",
    "洛阳点维": "点维",
    # Raise3D（上海复志）：注意 r3d 已被「R3D 印维」占用，这里只用完整写法
    "raise3d": "Raise3D",
    "raise3dtechnologies": "Raise3D",
    "raise3d复志": "Raise3D",
    "复志": "Raise3D",
    "上海复志": "Raise3D",
    # FULLJOY（元嘉生物科技）：淘宝官方旗舰店
    "fulljoy": "FULLJOY",
    "fulljoy旗舰店": "FULLJOY",
    "元嘉": "FULLJOY",
    "元嘉生物": "FULLJOY",
    # 易泰龙（长沙易泰龙高新材料）：淘宝官方店 14年老店易泰龙3D耗材
    "yitailong": "易泰龙",
    "易泰龙": "易泰龙",
    "长沙易泰龙": "易泰龙",
    "易泰龙3d耗材": "易泰龙",
    "14年老店易泰龙3d耗材": "易泰龙",
    # 巴斯夫 BASF / Ultrafuse（Forward AM）：官方 TDS + 授权经销商
    "basf": "巴斯夫",
    "巴斯夫": "巴斯夫",
    "ultrafuse": "巴斯夫",
    "forwardam": "巴斯夫",
    "forward am": "巴斯夫",
    "bedrock3d": "巴斯夫",
    "bedrock 3d": "巴斯夫",
}

# 规范名自己也进查找表，这样 normalize_brand 可以一把梭
_BRAND_LOOKUP: dict[str, str] = {
    name.lower().replace(" ", ""): name for name in BRAND_SPOOL_WEIGHTS
}
_BRAND_LOOKUP.update(
    {alias.lower().replace(" ", ""): target for alias, target in BRAND_ALIASES.items()}
)

# 品牌下拉框的候选：规范名去重后 + 「其他」
BRAND_PRESETS = list(BRAND_SPOOL_WEIGHTS.keys()) + ["其他"]


def normalize_brand(value: str) -> str:
    """把品牌写法归一到规范名（「Bambu Lab」→「拓竹」），未收录的原样返回。

    只做映射不做校验：用户填的自定义品牌依然允许存在，只是不会命中预设皮重。
    """
    name = (value or "").strip()
    if not name:
        return ""
    return _BRAND_LOOKUP.get(name.lower().replace(" ", ""), name)

# 常见颜色预设（名称 -> HEX）。参考 Mars Printer Hub 与主流耗材厂配色。
COLOR_PRESETS: list[dict[str, str]] = [
    {"name": "黑色", "hex": "#1A1A1A"},
    {"name": "白色", "hex": "#FFFFFF"},
    {"name": "灰色", "hex": "#9A9A9A"},
    {"name": "银色", "hex": "#C0C0C0"},
    {"name": "红色", "hex": "#D32F2F"},
    {"name": "橙色", "hex": "#F57C00"},
    {"name": "黄色", "hex": "#FDD835"},
    {"name": "绿色", "hex": "#388E3C"},
    {"name": "青色", "hex": "#00ACC1"},
    {"name": "蓝色", "hex": "#1E88E5"},
    {"name": "深蓝色", "hex": "#1A237E"},
    {"name": "紫色", "hex": "#7B1FA2"},
    {"name": "粉色", "hex": "#EC407A"},
    {"name": "棕色", "hex": "#6D4C41"},
    {"name": "米白", "hex": "#EFE6D8"},
    {"name": "克莱因蓝", "hex": "#0033A0"},
    {"name": "哑光黑", "hex": "#2B2B2B"},
    {"name": "透明", "hex": "#E8F4F8"},
]


def spool_weight_options(brand: str) -> list[float]:
    return BRAND_SPOOL_WEIGHTS.get(brand, [])


# ── 品牌专属配色预设 ────────────────────────────────────────────
# 数据来源：Polymaker 官方站点（us.polymaker.com / eu-wholesale.polymaker.com）
# 商品页的色卡。official=True 表示 HEX 直接取自官方页面；False 表示官方仅公布
# 色名、该 HEX 是按色名推断的近似值（界面会加角标提示）。
# aliases：国内店铺（天猫/淘宝/1688）用的另一个中文色名。官方英文只对应一种
# 颜色，但店铺译名常跟官方直译对不上 —— Polymaker 的 Beige 官方翻「米色」，
# 店里叫「卡其色」（线盘标签印的就是 BEIGE #C2AB72，已实拍核对）。少了这一层，
# 用户按买到的名字搜不到、只能当「没有官方色卡」处理，统计也就白做了。
def _c(name: str, en: str, hex_value: str, official: bool = True,
       aliases: tuple[str, ...] = ()) -> dict:
    item = {"name": name, "en": en, "hex": hex_value, "official": official}
    if aliases:
        item["aliases"] = list(aliases)
    return item


# Panchroma™ Basic PLA（US 商品页 28 色）
POLYMAKER_PANCHROMA_PLA: list[dict] = [
    _c("黑色", "Black", "#080A0D"),
    _c("白色", "White", "#EBF7FF"),
    _c("冷白", "Cold White", "#D9DFE5"),
    _c("红色", "Red", "#E72F1D"),
    _c("橙色", "Orange", "#F67405"),
    _c("品红", "Magenta", "#F24574", aliases=("洋红色",)),
    _c("粉色", "Pink", "#F1A1AF"),
    _c("酒红", "Wine Red", "#D60212"),
    _c("柠檬黄", "Lemon Yellow", "#EED230"),
    _c("黄色", "Yellow", "#FFE800"),
    _c("奶油白", "Cream", "#EED1A8", aliases=("奶油色",)),
    _c("米色", "Beige", "#C2AB72", aliases=("卡其色",)),
    _c("棕褐", "Tan", "#A79E82", aliases=("浅褐色",)),
    _c("棕色", "Brown", "#55331A"),
    _c("绿色", "Green", "#06924D"),
    _c("青柠绿", "Lime Green", "#D5D701", aliases=("柠绿色",)),
    _c("丛林绿", "Jungle Green", "#4E742D"),
    _c("橄榄绿", "Olive Green", "#948902"),
    _c("暗橄榄绿", "Dark Olive Drab", "#575B54", aliases=("深橄榄色",)),
    _c("天蓝", "Azure Blue", "#0066D9", aliases=("天蓝色",)),
    _c("蓝色", "Blue", "#003776"),
    _c("水蓝", "Aqua Blue", "#5EBDDB"),
    _c("石蓝", "Stone Blue", "#487BA2", aliases=("峰蓝色",)),
    _c("品牌青", "Polymaker Teal", "#4CC0C7", aliases=("青色",)),
    _c("钢灰", "Steel Grey", "#616469", aliases=("钢铁灰",)),
    _c("灰色", "Grey", "#8C9099"),
    _c("深灰", "Dark Grey", "#485259"),
    _c("紫色", "Purple", "#6C47B2"),
]

# Panchroma™ Matte PLA（原 PolyTerra™ PLA，US 商品页 52 色）
POLYMAKER_PANCHROMA_MATTE: list[dict] = [
    _c("哑光炭黑", "Matte Charcoal Black", "#2F2E30", aliases=("碳墨黑", "哑光碳墨黑",)),
    _c("哑光棉白", "Matte Cotton White", "#F4EFEB", aliases=("棉花白", "哑光棉花白",)),
    _c("哑光木棕", "Matte Wood Brown", "#AB7449", aliases=("土壤棕", "哑光土壤棕",)),
    _c("哑光日出橙", "Matte Sunrise Orange", "#F88B17", aliases=("日落橙", "哑光日落橙",)),
    _c("哑光森林绿", "Matte Forest Green", "#60AD70", aliases=("森林绿",)),
    _c("哑光极地青", "Matte Arctic Teal", "#61BCC3", aliases=("北极青", "哑光北极青",)),
    _c("哑光化石灰", "Matte Fossil Grey", "#8A8C94", aliases=("灰烬色", "哑光灰烬色",)),
    _c("哑光樱花粉", "Matte Sakura Pink", "#EAADBD", aliases=("樱花粉",)),
    _c("哑光草原黄", "Matte Savannah Yellow", "#F3C432", aliases=("萨凡纳黄", "哑光萨凡纳黄",)),
    _c("哑光宝石蓝", "Matte Sapphire Blue", "#0163A6", aliases=("宝石蓝",)),
    _c("哑光薰衣草紫", "Matte Lavender Purple", "#9572BF", aliases=("薰衣草紫",)),
    _c("哑光大地棕", "Matte Earth Brown", "#7C594A", aliases=("木色", "哑光木色",)),
    _c("哑光熔岩红", "Matte Lava Red", "#ED2F2E", aliases=("熔岩红",)),
    _c("哑光荷花粉", "Matte Lotus Pink", "#DD76C0"),
    _c("哑光青柠绿", "Matte Lime Green", "#D7D602"),
    _c("哑光天空蓝", "Matte Sky Blue", "#1AC5FC", aliases=("天蓝色", "哑光天蓝色",)),
    _c("哑光烟灰", "Matte Ash Grey", "#485155", aliases=("岩石灰", "哑光岩石灰",)),
    _c("哑光电光靛", "Matte Electric Indigo", "#6858A9", aliases=("靛蓝色", "哑光靛蓝色",)),
    _c("哑光阳光黄", "Matte Sunshine Yellow", "#F9DA07", aliases=("阳光黄",)),
    _c("哑光草绿", "Matte Grass Green", "#32BC46", aliases=("草绿色", "哑光草绿色",)),
    _c("哑光电光洋红", "Matte Electric Magenta", "#D33A6D"),
    _c("哑光海沫绿", "Matte Seafoam Green", "#7DD4BE", aliases=("海沫绿",)),
    _c("哑光树莓蓝", "Matte Raspberry Blue", "#5472D0", aliases=("覆盆子蓝", "哑光覆盆子蓝",)),
    _c("哑光酒红", "Matte Wine Burgundy", "#753E4C", aliases=("酒红色", "哑光酒红色",)),
    _c("哑光祖母绿", "Matte Emerald Green", "#22624F", aliases=("祖母绿",)),
    _c("哑光军红", "Matte Army Red", "#BF312E", aliases=("军红色", "哑光军红色",)),
    _c("哑光军浅绿", "Matte Army Light Green", "#AB8C02", aliases=("迷彩浅绿", "哑光迷彩浅绿",)),
    _c("哑光军米色", "Matte Army Beige", "#DBBAA5", aliases=("卡其色", "哑光卡其色",)),
    _c("哑光军紫", "Matte Army Purple", "#36364A"),
    _c("哑光军棕", "Matte Army Brown", "#795A4D", aliases=("迷彩棕", "哑光迷彩棕",)),
    _c("哑光军蓝", "Matte Army Blue", "#2E4462", aliases=("海魂蓝", "哑光海魂蓝",)),
    _c("哑光军深绿", "Matte Army Dark Green", "#5F6244", aliases=("迷彩深绿", "哑光迷彩深绿",)),
    _c("哑光马卡龙花生", "Matte Pastel Peanut", "#BF9573", aliases=("花生褐", "哑光花生褐",)),
    _c("哑光马卡龙蜜桃", "Matte Pastel Peach", "#F6BF8B", aliases=("蜜桃橙", "哑光蜜桃橙",)),
    _c("哑光马卡龙香蕉", "Matte Pastel Banana", "#F7D475", aliases=("香蕉黄", "哑光香蕉黄",)),
    _c("哑光马卡龙薄荷", "Matte Pastel Mint", "#D2DEBB", aliases=("薄荷绿", "哑光薄荷绿",)),
    _c("哑光马卡龙糖果", "Matte Pastel Candy", "#F0D6D9", aliases=("糖果粉", "哑光糖果粉",)),
    _c("哑光马卡龙冰蓝", "Matte Pastel Ice", "#A4D0DF", aliases=("冰蓝色", "哑光冰蓝色",)),
    _c("哑光马卡龙西瓜", "Matte Pastel Watermelon", "#EE474B", aliases=("西瓜红", "哑光西瓜红",)),
    _c("哑光马卡龙长春花", "Matte Pastel Periwinkle", "#ADB4E6", aliases=("长春花蓝", "哑光长春花蓝",)),
    _c("哑光马卡龙珊瑚", "Matte Pastel Coral", "#F09A7E", aliases=("珊瑚色", "哑光珊瑚色",)),
    _c("哑光马卡龙米色", "Matte Pastel Beige", "#E4D0B0", aliases=("米色", "哑光米色",)),
    _c("哑光莫兰迪红", "Matte Muted Red", "#D84B2E", aliases=("莫兰迪系列—红", "莫兰迪红",)),
    _c("哑光莫兰迪蓝", "Matte Muted Blue", "#5F778E", aliases=("莫兰迪系列—蓝", "莫兰迪蓝",)),
    _c("哑光莫兰迪紫", "Matte Muted Purple", "#7C5C78", aliases=("莫兰迪系列—紫", "莫兰迪紫",)),
    _c("哑光莫兰迪绿", "Matte Muted Green", "#777E71", aliases=("莫兰迪系列—绿", "莫兰迪绿",)),
    _c("哑光莫兰迪白", "Matte Muted White", "#BBADA4", aliases=("莫兰迪系列—白", "莫兰迪白",)),
    _c("哑光莫兰迪苔绿", "Matte Muted Moss", "#92864F", aliases=("莫兰迪系列—苔藓绿", "莫兰迪苔藓绿",)),
    _c("哑光莫兰迪青", "Matte Muted Teal", "#5D989E", aliases=("莫兰迪系列—青色", "莫兰迪青色",)),
    _c("哑光莫兰迪藕紫", "Matte Muted Mauve", "#A36D82", aliases=("莫兰迪系列—灰紫色", "莫兰迪灰紫色",)),
    _c("哑光莫兰迪赤陶", "Matte Muted Terracotta", "#C06443", aliases=("莫兰迪系列—陶土色", "莫兰迪陶土色",)),
    _c("哑光玫瑰", "Matte Rose", "#CF6076"),
]

# Polymaker™ PETG（原 PolyLite™ PETG，官方 24 色；部分色号官方未公布 HEX，为近似值）
POLYMAKER_PETG: list[dict] = [
    _c("黑色", "Black", "#070908"),
    _c("白色", "White", "#F2F1ED", official=False),
    _c("灰色", "Grey", "#8C9099", official=False),
    _c("深灰", "Dark Grey", "#4A5054", official=False),
    _c("银灰", "Silver Grey", "#B7BBBF", official=False),
    _c("粉色", "Pink", "#B288AB"),
    _c("品红", "Magenta", "#E3127E", official=False),
    _c("红色", "Red", "#DD1116"),
    _c("橙色", "Orange", "#F07B22", official=False),
    _c("绿色", "Green", "#1E9E4A", official=False),
    _c("黄色", "Yellow", "#F5D400", official=False),
    _c("青柠绿", "Lime", "#C4D600", official=False),
    _c("深绿", "Dark Green", "#121B13"),
    _c("青色", "Teal", "#17A2A2", official=False),
    _c("电光蓝", "Electric Blue", "#003E70"),
    _c("蓝色", "Blue", "#1B4F9C", official=False),
    _c("深蓝", "Dark Blue", "#030E1A"),
    _c("紫色", "Purple", "#6C47B2", official=False),
    _c("深紫", "Dark Purple", "#2E1A47"),
    _c("军棕", "Army Brown", "#795A4D", official=False),
    _c("星空黑", "Galaxy Black", "#212721"),
    _c("星空深灰", "Galaxy Dark Grey", "#474648"),
    _c("星空蓝", "Galaxy Blue", "#012C61"),
    _c("星空红", "Galaxy Red", "#BF1A11"),
]

# ── Polymaker 全材料品类补全（2026-09-26 新增）─────────────────────
# 官方站点商品页色卡；未公布 HEX 的按色名取近似（official=False）。

# Panchroma™ Silk PLA（shop.polymaker.com，25 色）
POLYMAKER_PANCHROMA_SILK: list[dict] = [
    _c("丝绸黑", "Silk Black", "#363538"),
    _c("丝绸紫", "Silk Purple", "#786BB0"),
    _c("丝绸品红", "Silk Magenta", "#AA538E"),
    _c("丝绸玫瑰", "Silk Rose", "#CF6076"),
    _c("丝绸红", "Silk Red", "#C1443F"),
    _c("丝绸玫瑰金", "Silk Rose Gold", "#CBB0B1"),
    _c("丝绸石英粉", "Silk Quartz Pink", "#DBBBBB"),
    _c("丝绸古铜", "Silk Bronze", "#AF6B4C"),
    _c("丝绸橙", "Silk Orange", "#EB6232"),
    _c("丝绸白", "Silk White", "#DFE4E4"),
    _c("丝绸金", "Silk Gold", "#C49449"),
    _c("丝绸黄", "Silk Yellow", "#EEC810"),
    _c("丝绸青柠", "Silk Lime", "#C4CF4C"),
    _c("丝绸绿", "Silk Green", "#55B687"),
    _c("丝绸蓝绿", "Silk Teal", "#66C2B6"),
    _c("丝绸浅蓝", "Silk Light Blue", "#4CC1CB"),
    _c("丝绸蓝", "Silk Blue", "#4999C9"),
    _c("丝绸铬", "Silk Chrome", "#85898B"),
    _c("丝绸银", "Silk Silver", "#BCC2C8"),
    _c("丝绸黄铜", "Silk Brass", "#968162"),
    _c("丝绸橄榄绿", "Silk Peridot Green", "#7F865B"),
    _c("丝绸长春花", "Silk Periwinkle", "#768EC7"),
    _c("丝绸深蓝", "Silk Dark Blue", "#23599A"),
    _c("丝绸枪灰", "Silk Gunmetal Grey", "#676B6A"),
    _c("丝绸粉", "Silk Pink", "#FFA7C4"),
]

# Panchroma™ Galaxy PLA（6 色）
POLYMAKER_PANCHROMA_GALAXY: list[dict] = [
    _c("星空黑", "Galaxy Black", "#161617"),
    _c("星空深蓝", "Galaxy Dark Blue", "#18192D"),
    _c("星空深红", "Galaxy Dark Red", "#451E14"),
    _c("星空深绿", "Galaxy Dark Green", "#13484D"),
    _c("星空深灰", "Galaxy Dark Grey", "#4E5658"),
    _c("星空红（Hedgehog）", "Hedgehog Makes Galaxy Red", "#760007"),
]

# Panchroma™ Marble PLA（5 色）
POLYMAKER_PANCHROMA_MARBLE: list[dict] = [
    _c("大理石白", "Marble White", "#D7D4DA"),
    _c("大理石石灰蓝", "Marble Slate Grey", "#94B9C2"),
    _c("大理石砖红", "Marble Brick", "#CD7456"),
    _c("大理石石灰岩", "Marble Limestone", "#BCBEBE"),
    _c("大理石砂岩", "Marble Sandstone", "#C1BE97"),
]

# PolyWood™（PLA 基木纹发泡，1 色）
POLYMAKER_POLYWOOD: list[dict] = [
    _c("木色", "Wood", "#D2A273"),
]

# PolyMax™ PETG（2 色）
POLYMAKER_POLYMAX_PETG: list[dict] = [
    _c("黑色", "Black", "#181718"),
    _c("白色", "White", "#EFECEB"),
]

# PolyLite™ ABS（1 色，官方页面仅显 Black）
POLYMAKER_POLYLITE_ABS: list[dict] = [
    _c("黑色", "Black", "#16161A"),
]

# Polymaker™ ASA（原 PolyLite™ ASA，1 色）
POLYMAKER_ASA: list[dict] = [
    _c("黑色", "Black", "#17161A"),
]

# PolyLite™ PC（1 色，透明）
POLYMAKER_POLYLITE_PC: list[dict] = [
    _c("透明", "Transparent", "#DAD5D4"),
]

# PolyMide™ CoPA（共聚酰胺，2 色）
POLYMAKER_POLYMIDE_COPA: list[dict] = [
    _c("黑色", "Black", "#161618"),
    _c("本白", "Natural", "#E8D795"),
]

# PolyMide™ PA6-GF（玻纤尼龙，1 色）
POLYMAKER_POLYMIDE_PA6_GF: list[dict] = [
    _c("灰色", "Grey", "#615D5C"),
]

# PolyMide™ PA6-CF（碳纤尼龙，1 色）
POLYMAKER_POLYMIDE_PA6_CF: list[dict] = [
    _c("黑色", "Black", "#312F2F"),
]

# PolyMide™ PA12-CF（碳纤尼龙，1 色）
POLYMAKER_POLYMIDE_PA12_CF: list[dict] = [
    _c("黑色", "Black", "#161618"),
]

# PolyFlex™ TPU95（邵氏 95A，6 色；非黑为近似）
POLYMAKER_POLYFLEX_TPU95: list[dict] = [
    _c("黑色", "Black", "#16161A"),
    _c("白色", "White", "#F2F2F2", official=False),
    _c("蓝色", "Blue", "#1B4F9C", official=False),
    _c("红色", "Red", "#DD1116", official=False),
    _c("黄色", "Yellow", "#F5D400", official=False),
    _c("橙色", "Orange", "#F07B22", official=False),
]

# PolyFlex™ TPU90（邵氏 90A，5 色；Clear 为近似）
POLYMAKER_POLYFLEX_TPU90: list[dict] = [
    _c("黑色", "Black", "#101820"),
    _c("白色", "White", "#FFFFFF"),
    _c("灰色", "Grey", "#453536"),
    _c("品牌青", "Polymaker Teal", "#2DCCD3"),
    _c("透明", "Clear", "#D6E4E4", official=False),
]

# PolySmooth™（PVB 基，易抛光，12 色；HEX 均为近似）
POLYMAKER_POLYSMOOTH: list[dict] = [
    _c("雪白", "Snow White", "#F2EFE9", official=False),
    _c("透明", "Transparent", "#D8E4E4", official=False),
    _c("砂岩米", "Sandstone Beige", "#D8C9A8", official=False),
    _c("芥末黄", "Mustard Yellow", "#E3B23C", official=False),
    _c("粉色", "Pink", "#E3A6B8", official=False),
    _c("橙色", "Orange", "#F0882E", official=False),
    _c("珊瑚红", "Coral Red", "#E5564E", official=False),
    _c("电光蓝", "Electric Blue", "#1B6FC4", official=False),
    _c("品牌青", "Polymaker Teal", "#2DCCD3", official=False),
    _c("三叶草绿", "Shamrock Green", "#2E9E5B", official=False),
    _c("石板灰", "Slate Grey", "#5B6166", official=False),
    _c("亮黑", "Jet Black", "#16161A", official=False),
]

# PolyCast™（PVB 基可浇铸，1 色）
POLYMAKER_POLYCAST: list[dict] = [
    _c("本白", "Natural", "#E9DFD3"),
]

# PolyDissolve™ S1（PVA 支撑，1 色；近似）
POLYMAKER_POLYDISSOLVE_S1: list[dict] = [
    _c("本白", "Natural", "#EAE3D2", official=False),
]

# 品牌 -> 系列 -> 色卡
BRAND_COLOR_SERIES: dict[str, dict[str, list[dict]]] = {
    "Polymaker": {
        "Panchroma PLA": POLYMAKER_PANCHROMA_PLA,
        "Panchroma 哑光 PLA": POLYMAKER_PANCHROMA_MATTE,
        "PETG": POLYMAKER_PETG,
        "Panchroma Silk PLA": POLYMAKER_PANCHROMA_SILK,
        "Panchroma Galaxy PLA": POLYMAKER_PANCHROMA_GALAXY,
        "Panchroma Marble PLA": POLYMAKER_PANCHROMA_MARBLE,
        "PolyWood": POLYMAKER_POLYWOOD,
        "PolyMax PETG": POLYMAKER_POLYMAX_PETG,
        "PolyLite ABS": POLYMAKER_POLYLITE_ABS,
        "Polymaker ASA": POLYMAKER_ASA,
        "PolyLite PC": POLYMAKER_POLYLITE_PC,
        "PolyMide CoPA": POLYMAKER_POLYMIDE_COPA,
        "PolyMide PA6-GF": POLYMAKER_POLYMIDE_PA6_GF,
        "PolyMide PA6-CF": POLYMAKER_POLYMIDE_PA6_CF,
        "PolyMide PA12-CF": POLYMAKER_POLYMIDE_PA12_CF,
        "PolyFlex TPU95": POLYMAKER_POLYFLEX_TPU95,
        "PolyFlex TPU90": POLYMAKER_POLYFLEX_TPU90,
        "PolySmooth": POLYMAKER_POLYSMOOTH,
        "PolyCast": POLYMAKER_POLYCAST,
        "PolyDissolve S1": POLYMAKER_POLYDISSOLVE_S1,
    },
}

# 材料 -> 该品牌下适用的系列
MATERIAL_COLOR_SERIES: dict[str, list[str]] = {
    "PLA": ["Panchroma PLA", "Panchroma 哑光 PLA", "Panchroma Silk PLA",
            "Panchroma Galaxy PLA", "Panchroma Marble PLA", "PolyWood"],
    "PETG": ["PETG", "PolyMax PETG"],
    "ABS": ["PolyLite ABS"],
    "ASA": ["Polymaker ASA"],
    "PC": ["PolyLite PC"],
    "PA": ["PolyMide CoPA", "PolyMide PA6-GF"],
    "PA-CF": ["PolyMide PA6-CF", "PolyMide PA12-CF"],
    "TPU": ["PolyFlex TPU95", "PolyFlex TPU90"],
    "其他": ["PolySmooth", "PolyCast"],
    "PVA": ["PolyDissolve S1"],
}

# Kexcelled / 兰博 / 魔创 / 大简 的配色数据在 brand_colors.py（自动生成），在此合并
from .brand_colors import (  # noqa: E402
    BRAND_COLOR_SERIES_EXTRA,
    MATERIAL_COLOR_SERIES_EXTRA,
)
# 彩多屋（CAILAB）单独一份，来源是官网 Shopify 结构化数据，生成脚本与上面那个不同
from .brand_colors_cailab import (  # noqa: E402
    BRAND_COLOR_SERIES_EXTRA as _CAILAB_SERIES,
    MATERIAL_COLOR_SERIES_EXTRA as _CAILAB_MATERIALS,
)

BRAND_COLOR_SERIES.update(BRAND_COLOR_SERIES_EXTRA)
BRAND_COLOR_SERIES.update(_CAILAB_SERIES)
# ⚠️ 材料映射必须**三份拼接**、不能拿字典覆盖：2026-09-18 发现
# `{**EXTRA, **CAILAB}` 的写法让 CAILAB 的两行 PLA/PETG 把 brand_colors.py 里
# 整份映射顶掉了 —— 拓竹（PLA Basic）、Kexcelled（K5 PLA）、魔创 PLA 的色卡
# 从那以后一齐消失，界面上的症状是「这些品牌怎么都没有色卡」。
for _src in (MATERIAL_COLOR_SERIES_EXTRA, _CAILAB_MATERIALS):
    for _mat, _series in _src.items():
        _existing = MATERIAL_COLOR_SERIES.setdefault(_mat, [])
        MATERIAL_COLOR_SERIES[_mat] = _existing + [s for s in _series if s not in _existing]

# 拓竹全系官方色卡（2026-09-19 扩充）：brand_colors_bambu.py 从官方 Hex Code
# Table PDF 离线构建；个别无 PDF 的系列用商品页色片取色兜底（official=False）。
# 按系列整体覆盖 brand_colors.py 里的旧拓竹四系列，以官方最新数据为准。
from .brand_colors_bambu import (  # noqa: E402
    BAMBU_SERIES,
    BAMBU_MATERIAL_SERIES,
)
_BAMBU = BRAND_COLOR_SERIES.setdefault("拓竹", {})
for _name, _colors in BAMBU_SERIES.items():
    _BAMBU[_name] = _colors
for _mat, _names in BAMBU_MATERIAL_SERIES.items():
    _existing = MATERIAL_COLOR_SERIES.setdefault(_mat, [])
    MATERIAL_COLOR_SERIES[_mat] = _existing + [s for s in _names if s not in _existing]


def color_series_for(brand: str, material: str) -> list[dict]:
    """返回该品牌+材料组合下可用的官方色卡分组（无预设时返回空列表）。

    命中规则有两层，前端 `presetGroupsFor` 保持同一口径：
    1. 显式映射：材料 -> 系列名清单（MATERIAL_COLOR_SERIES）；
    2. 前缀兜底：系列名（去空格）以材料名开头也算 —— 兰博官网的系列名是
       「PLA耗材」「PLA哑光」「PETG玻纤」这类写法，不在显式映射里，
       没有这层的话兰博的色卡一条都出不来。
    """
    series = BRAND_COLOR_SERIES.get(brand)
    if not series:
        return []
    mat = (material or "").upper()
    groups: list[dict] = []
    matched: set[str] = set()
    for mat_key, names in MATERIAL_COLOR_SERIES.items():
        if not mat.startswith(mat_key):
            continue
        for name in names:
            colors = series.get(name)
            # 同一系列名可能同时登记在多个材料键下（例："PAHT-CF" 既在 PA 也在
            # PA-CF —— 前缀兜底对 PAHT-CF 命中不了 PA-CF，只能显式登记）。
            # 而 mat="PA-CF" 时 "PA".startswith 的键也会被遍历到，不去重就会
            # 把同一组色卡推两次，界面上出现两份一模一样的分组。
            if colors and name not in matched:
                matched.add(name)
                groups.append({"series": name, "colors": colors})
    mat_norm = mat.replace(" ", "")
    for name, colors in series.items():
        if name in matched or not colors:
            continue
        if name.replace(" ", "").upper().startswith(mat_norm):
            groups.append({"series": name, "colors": colors})
    return groups


def brand_lookup_map() -> dict[str, str]:
    """别名/规范名（小写、去空格）-> 规范名，给前端色卡查找做归一。

    老库虽然启动时会归一品牌写法（db._migrate_data），但用户手输的「kexcelled」、
    扫码带进来的「Bambu Lab」仍可能存在；色卡按规范名做键，查之前先归一一次。
    """
    return dict(_BRAND_LOOKUP)


def normalize_color(value: str) -> str:
    """把拓竹的 RRGGBBAA / #RRGGBB / #RRGGBBAA 统一成 #RRGGBB。"""
    if not value:
        return "#000000"
    v = value.strip().lstrip("#").upper()
    if len(v) >= 6:
        return "#" + v[:6]
    if len(v) == 3:
        return "#" + "".join(c * 2 for c in v)
    return "#000000"


def model_display_name(model_code: str) -> str:
    if not model_code:
        return ""
    return MODEL_CODE_TO_NAME.get(model_code.upper(), model_code)


def build_spool_name(brand: str, material: str, color_name: str, finish: str = "") -> str:
    """默认名：品牌 + 材料 + [外观] + 颜色。

    外观是「普通」或空的时候不写进去，免得每盘料名里都拖一个没信息量的词；
    丝绸、哑光这类则一定要写 —— 同材料同颜色的两盘货只能靠它区分。
    """
    texture = finish if finish and finish != "普通" else ""
    parts = [p for p in (brand, material, texture, color_name) if p]
    return " ".join(parts)
