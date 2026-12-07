"""料盘管理与品牌归一自测。

覆盖：
  - normalize_brand：英文别名 / 大小写 / 多余空格都归到规范名，自定义品牌原样保留
  - BRAND_PRESETS 无重复项（同一品牌不再出现「Bambu Lab」+「拓竹」两份）
  - _migrate_data：老库里的历史品牌写法启动时自动收口，且幂等、不误伤自定义品牌
  - HTTP 建单 / 改单时品牌被归一
  - DELETE /api/spools/{id}：无流水直接删；有流水默认 409 保护；
    force=true 连带清理使用流水、槽位绑定，并把打印任务明细里的引用置空

运行： python tests/test_admin.py
"""
from __future__ import annotations

import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

os.environ["BAMBU_MOCK"] = "1"
os.environ["DATA_DIR"] = os.path.join(ROOT, "data", "testadmin")
# 让测试客户端（非内网来源）也能完成首次初始化
os.environ["ALLOW_PUBLIC_SETUP"] = "1"

from sqlmodel import select  # noqa: E402

from app.catalog import (  # noqa: E402
    BRAND_COLOR_SERIES,
    BRAND_PRESETS,
    normalize_brand,
    spool_weight_options,
)
from app.db import _migrate_data, init_db, session_scope  # noqa: E402
from app.main import app  # noqa: E402
from app.models import PrintJob, SlotBinding, Spool, UsageRecord  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402

PASSED: list[str] = []
FAILED: list[str] = []


def check(label: str, condition: bool, detail: str = "") -> None:
    if condition:
        PASSED.append(label)
        print(f"  [通过] {label}")
    else:
        FAILED.append(label)
        print(f"  [失败] {label} {detail}")


def reset() -> None:
    from app.db import engine
    try:
        engine.dispose()  # 关闭连接池，Windows 上才能删掉 db 文件
    except Exception:
        pass
    data_dir = os.environ["DATA_DIR"]
    if os.path.exists(data_dir):
        shutil.rmtree(data_dir, ignore_errors=True)
    os.makedirs(data_dir, exist_ok=True)
    init_db()


# ── 1. 品牌归一（纯函数） ─────────────────────────────────────────
def test_normalize() -> None:
    print("== 品牌归一 ==")
    cases = [
        ("Bambu Lab", "拓竹"),
        ("bambulab", "拓竹"),
        ("BAMBU LAB", "拓竹"),
        ("  拓竹  ", "拓竹"),
        ("拓竹", "拓竹"),
        ("拓竹科技", "拓竹"),
        ("bambu", "拓竹"),
        ("polymaker", "Polymaker"),
        ("POLYMAKER", "Polymaker"),
        ("PolyMaker", "Polymaker"),
        ("kecelled", "Kexcelled"),          # 常见拼写变体
        ("KEXCELLED", "Kexcelled"),
        ("", ""),
    ]
    for raw, want in cases:
        got = normalize_brand(raw)
        check(f"normalize({raw!r}) -> {want}", got == want, f"实际 {got!r}")

    # 自定义品牌不应被改写
    for raw in ("自家作坊", "MyBrand PLA", "某宝白牌"):
        check(f"自定义品牌保留：{raw}", normalize_brand(raw) == raw, normalize_brand(raw))

    # 用户点名删掉的品牌：不再出现在预设里，也不再被归一成别人的名字。
    # 这一条是防回归的 —— 品牌表在 catalog.py 里，删掉之后如果别名表没跟着删，
    # 老写法还会被「复活」成已删除的品牌名，界面上就又冒出来了。
    # ⚠️ JAYO 已回归（2026-09：补齐官方 225 色色卡后重新上架），不再列在这里。
    # ⚠️ eSUN易生 / 三绿 Sunlu 已回归（2026-10：补齐色卡后重新上架），不再列在这里。
    removed = ["创想三维 Creality", "Overture", "Prusament"]
    for name in removed:
        check(f"已删除品牌不在预设里：{name}", name not in BRAND_PRESETS, str(BRAND_PRESETS))
    for raw in ("creality", "创想三维", "overture", "prusament"):
        got = normalize_brand(raw)
        check(f"已删除品牌的写法原样保留：{raw}", got == raw, f"实际 {got!r}")

    # 回归品牌：老写法要能归一到新规范名，且在预设里、有皮重
    returned = [
        ("esun", "eSUN易生"), ("易生", "eSUN易生"), ("esun易生", "eSUN易生"),
        ("sunlu", "三绿 Sunlu"), ("三绿", "三绿 Sunlu"), ("三绿sunlu", "三绿 Sunlu"),
    ]
    for raw, want in returned:
        got = normalize_brand(raw)
        check(f"回归品牌归一 {raw!r} -> {want}", got == want, f"实际 {got!r}")
        check(f"回归品牌在预设里：{want}", want in BRAND_PRESETS, str(BRAND_PRESETS))
        check(f"回归品牌有皮重：{want}", spool_weight_options(want) != [], "空列表")

    # 保留的品牌照旧
    for name in ("拓竹", "Polymaker", "大简", "爱丽兹 Allizz", "Kexcelled", "兰博", "魔创",
                 "锐造", "JAYO", "天瑞", "iBOSS", "R3D", "爱酷乐"):
        check(f"品牌预设里有：{name}", name in BRAND_PRESETS, str(BRAND_PRESETS))
    check("「其他」排在候选末尾", BRAND_PRESETS[-1] == "其他", str(BRAND_PRESETS))

    # 下拉顺序（2026-12-07 用户指定）：前 10 固定，其余按拼音/字母序。
    # 这顺序是用户手上高频品牌的快捷入口，被打乱就得每次滚到下面找。
    front = ["Polymaker", "大简", "点维", "Kexcelled", "魔创",
             "拓竹", "R3D", "彩多屋", "兰博", "爱丽兹 Allizz"]
    check("前 10 品牌按用户指定顺序", BRAND_PRESETS[:10] == front,
          f"实际 {BRAND_PRESETS[:10]}")
    rest_expected = [
        "阿米阿米", "爱酷乐", "巴斯夫", "没毛病", "锐造", "三绿 Sunlu", "闪铸",
        "天瑞", "易泰龙", "卓普", "eSUN易生", "FULLJOY", "FusRock", "GEEK极客",
        "iBOSS", "Inslogic", "JAYO", "Nature3d", "Raise3D",
    ]
    check("其余品牌按拼音/字母序", BRAND_PRESETS[10:-1] == rest_expected,
          f"实际 {BRAND_PRESETS[10:-1]}")

    # 老库里误登记进 custom 的预设名不得把品牌挤到列表末尾（截图里 Polymaker 就是这样）
    # CI 的 fresh 库此时还没跑过 reset()/init_db()，这里先确保表存在（幂等）。
    from app.brands import brand_choices
    from app.models import Setting
    init_db()
    with session_scope() as session:
        old = session.get(Setting, "custom_brands")
        existed = old is not None
        backup = old.value if old else "[]"
    try:
        with session_scope() as session:
            row = session.get(Setting, "custom_brands")
            if row is None:
                row = Setting(key="custom_brands", value="")
                session.add(row)
            row.value = json.dumps(["Polymaker", "自家作坊"], ensure_ascii=False)
        with session_scope() as session:
            choices = brand_choices(session)
        check("混入自定义清单的预设品牌仍在原位",
              choices[:10] == front, f"实际 {choices[:10]}")
        check("真正的自定义品牌仍排在预设之后、其他之前",
              choices[-2:] == ["自家作坊", "其他"], f"实际 {choices[-2:]}")
    finally:
        with session_scope() as session:
            row = session.get(Setting, "custom_brands")
            if row and existed:
                row.value = backup
                session.add(row)
            elif row:
                session.delete(row)

    # 2026-09 补齐的五个品牌：各种写法都要能归一，且有皮重预设
    new_brands = [
        ("ruizao", "锐造"), ("锐造新材", "锐造"), ("锐造新材料", "锐造"),
        ("jayo", "JAYO"), ("jayo3d", "JAYO"),
        ("tinmorry", "天瑞"), ("tinmore", "天瑞"), ("天瑞科技", "天瑞"),
        ("iboss", "iBOSS"), ("i boss", "iBOSS"),
        ("r3d", "R3D"), ("r3d印维", "R3D"), ("印维", "R3D"),
        # 2026-09-18 用户报皮重时带出来的新品牌
        ("icool", "爱酷乐"), ("icool3d", "爱酷乐"), ("爱酷", "爱酷乐"), ("爱酷乐3d", "爱酷乐"),
    ]
    for raw, want in new_brands:
        got = normalize_brand(raw)
        check(f"新品牌归一 {raw!r} -> {want}", got == want, f"实际 {got!r}")
        check(f"新品牌有皮重：{want}", spool_weight_options(want) != [], "空列表")
        check(f"新品牌在预设里：{want}", want in BRAND_PRESETS, str(BRAND_PRESETS))

    # 每个预设品牌都应挂上色卡系列（否则下拉选了品牌没色可选）
    #
    # 例外白名单：品牌已经「能用」（有规范名 + 皮重 + 在预设里），但**官方色卡还没收**。
    # 用户是按「我手上有这盘料」来的（报皮重时顺带把品牌带出来），色卡得等他给官方链接。
    # 放进白名单而不是放宽整条断言 —— 松开「品牌必须有色卡」就再也没人挡得住
    # 「随手加个品牌名但没数据」这种半成品进预设了。
    no_series_yet = {"爱酷乐"}
    for name in BRAND_PRESETS:
        if name == "其他" or name in no_series_yet:
            continue
        check(f"品牌有色卡系列：{name}",
              name in BRAND_COLOR_SERIES and len(BRAND_COLOR_SERIES[name]) > 0,
              "0 个系列")
    # 白名单本身要能被清掉：一旦补了色卡就该从名单里划掉，留在里面会掩盖回归
    for name in no_series_yet:
        check(f"白名单里的品牌还没补色卡：{name}",
              name not in BRAND_COLOR_SERIES or not BRAND_COLOR_SERIES[name],
              "已有色卡，请从 no_series_yet 里删掉")


# ── 2. 品牌下拉框无重复 ───────────────────────────────────────────
def test_no_duplicate_brands() -> None:
    print("== 品牌预设去重 ==")
    check("BRAND_PRESETS 无重复项", len(BRAND_PRESETS) == len(set(BRAND_PRESETS)),
          str([b for b in BRAND_PRESETS if BRAND_PRESETS.count(b) > 1]))
    check("不含英文旧写法 Bambu Lab", "Bambu Lab" not in BRAND_PRESETS, str(BRAND_PRESETS))
    check("含规范名 拓竹", "拓竹" in BRAND_PRESETS)
    check("含「其他」兜底项", "其他" in BRAND_PRESETS)
    # 每个预设项自身都应是规范写法（再归一不变）
    unstable = [b for b in BRAND_PRESETS if normalize_brand(b) != b]
    check("所有预设项都已是规范名", not unstable, str(unstable))


# ── 3. 历史数据迁移 ───────────────────────────────────────────────
def test_brand_migration() -> None:
    print("== 历史品牌写法迁移 ==")
    reset()
    # 直接落库，绕过接口层的归一（模拟老库里的脏数据）
    with session_scope() as session:
        session.add(Spool(name="旧1", brand="Bambu Lab", material="PLA", color_name="黑",
                          color_hex="#1A1A1A", initial_weight=1000.0, remaining_weight=1000.0))
        session.add(Spool(name="旧2", brand="bambulab", material="PETG", color_name="蓝",
                          color_hex="#1E88E5", initial_weight=1000.0, remaining_weight=1000.0))
        session.add(Spool(name="自定义", brand="自家作坊", material="PLA", color_name="红",
                          color_hex="#D32F2F", initial_weight=1000.0, remaining_weight=1000.0))

    _migrate_data()

    with session_scope() as session:
        by_name = {s.name: s.brand for s in session.exec(select(Spool)).all()}
    check("Bambu Lab -> 拓竹", by_name.get("旧1") == "拓竹", str(by_name))
    check("bambulab -> 拓竹", by_name.get("旧2") == "拓竹", str(by_name))
    check("自定义品牌未被误改", by_name.get("自定义") == "自家作坊", str(by_name))

    # 幂等：再跑一次不应有任何变化
    _migrate_data()
    with session_scope() as session:
        again = {s.name: s.brand for s in session.exec(select(Spool)).all()}
    check("迁移幂等", again == by_name, f"{again} != {by_name}")


# ── 4. HTTP：建单 / 改单归一 ──────────────────────────────────────
def test_http_brand() -> None:
    print("== HTTP：品牌归一 ==")
    reset()
    client = TestClient(app)
    r = client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    check("setup 成功", r.status_code == 200, str(r.status_code))

    r = client.post("/api/spools", json={
        "brand": "Bambu Lab", "material": "PLA", "color_name": "黑",
        "color_hex": "#1A1A1A", "initial_weight": 1000, "price": 88.0,
    })
    check("建单成功", r.status_code == 200, r.text)
    body = r.json()
    check("建单时品牌已归一", body.get("brand") == "拓竹", str(body.get("brand")))
    check("默认名随归一后的品牌生成", body.get("name", "").startswith("拓竹"), str(body.get("name")))
    sid = body["id"]

    r = client.patch(f"/api/spools/{sid}", json={"brand": "polymaker"})
    check("改单时品牌已归一",
          r.status_code == 200 and r.json().get("brand") == "Polymaker", r.text)

    # 品牌下拉框接口也不应有重复
    r = client.get("/api/catalog")
    if r.status_code == 200:
        brands = r.json().get("brands", [])
        check("catalog.brands 无重复", len(brands) == len(set(brands)), str(brands))
        check("catalog.brands 无 Bambu Lab", "Bambu Lab" not in brands, str(brands))


# ── 5. HTTP：删除料盘 ─────────────────────────────────────────────
def _seed_spool_with_history() -> tuple[int, int]:
    """造一盘有 2 条流水 + 1 条槽位绑定 + 1 个打印任务引用它的料盘。"""
    with session_scope() as session:
        spool = Spool(name="待删料盘", brand="拓竹", material="PLA", color_name="深绿",
                      color_hex="#1F5B3A", spool_weight=250.0, initial_weight=1000.0,
                      remaining_weight=780.0, used_weight=220.0, price=100.0)
        session.add(spool)
        session.commit()
        sid = spool.id

        job = PrintJob(
            printer_id=1, title="测试任务", status="finished", source="cloud_task",
            total_weight_g=220.0, deduction_applied=True,
            filaments_json=json.dumps([
                {"index": 0, "filament_id": "GFA00", "material": "PLA", "color": "#1F5B3A",
                 "weight_g": 220.0, "ams_id": 0, "tray_id": 0, "slot_label": "AMS 1 · 槽位 1",
                 "spool_id": sid, "spool_name": "待删料盘", "match_strategy": "按槽位绑定",
                 "deducted_g": 220.0, "deducted": True, "cost": 22.0},
            ], ensure_ascii=False),
        )
        session.add(job)
        session.add(SlotBinding(printer_id=1, ams_id=0, tray_id=0, spool_id=sid))
        session.add(UsageRecord(spool_id=sid, job_id=None, weight_g=200.0, source="auto",
                                note="打印任务"))
        session.add(UsageRecord(spool_id=sid, weight_g=20.0, source="manual", note="手动补录"))
        session.commit()
        return sid, job.id


def test_http_delete() -> None:
    print("== HTTP：删除料盘 ==")
    reset()
    client = TestClient(app)
    client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})

    # 5.1 无流水的料盘：一次删掉，不该被拦
    r = client.post("/api/spools", json={
        "brand": "Polymaker", "material": "PLA", "color_name": "白",
        "color_hex": "#FFFFFF", "initial_weight": 1000,
    })
    clean_id = r.json()["id"]
    r = client.delete(f"/api/spools/{clean_id}")
    check("无流水料盘直接删除 200", r.status_code == 200, r.text)
    check("删除后 detail 计数为 0",
          r.status_code == 200 and r.json().get("deleted_usages") == 0, r.text)

    # 5.2 有流水的料盘：默认 409 保护
    sid, job_id = _seed_spool_with_history()
    r = client.delete(f"/api/spools/{sid}")
    check("有流水时默认 409", r.status_code == 409, str(r.status_code))
    detail = ""
    try:
        detail = r.json().get("detail", "")
    except Exception:
        detail = r.text
    check("409 提示里带了流水条数", "2 条" in detail, detail)
    check("409 后料盘仍然存在", client.get(f"/api/spools/{sid}").status_code == 200)

    # 5.3 force 删除：连带清理
    r = client.delete(f"/api/spools/{sid}?force=true")
    check("force 删除 200", r.status_code == 200, r.text)
    payload = r.json() if r.status_code == 200 else {}
    check("汇报删除流水 2 条", payload.get("deleted_usages") == 2, str(payload))
    check("汇报删除绑定 1 条", payload.get("deleted_bindings") == 1, str(payload))
    check("汇报更新任务 1 个", payload.get("jobs_updated") == 1, str(payload))

    check("料盘已不存在", client.get(f"/api/spools/{sid}").status_code == 404)

    with session_scope() as session:
        left = session.exec(select(UsageRecord).where(UsageRecord.spool_id == sid)).all()
        bind = session.exec(select(SlotBinding).where(SlotBinding.spool_id == sid)).all()
        check("使用流水已清空", not left, str(len(left)))
        check("槽位绑定已清空", not bind, str(len(bind)))

        job = session.get(PrintJob, job_id)
        entries = json.loads(job.filaments_json) if job else []
        check("打印任务本身保留", job is not None)
        check("任务明细里的料盘引用已置空",
              entries and entries[0].get("spool_id") is None, str(entries[:1]))
        check("任务明细保留克重",
              entries and abs(entries[0].get("weight_g", 0) - 220.0) < 1e-9, str(entries[:1]))
        check("明细标注了料盘已删除",
              entries and "料盘已删除" in entries[0].get("match_strategy", ""), str(entries[:1]))
        check("任务总克重未被改动", job and abs(job.total_weight_g - 220.0) < 1e-9,
              str(job.total_weight_g if job else None))

    # 5.4 再删一次 → 404
    r = client.delete(f"/api/spools/{sid}?force=true")
    check("重复删除返回 404", r.status_code == 404, str(r.status_code))

    # 5.5 删除后统计不再包含这盘料的价格
    r = client.get("/api/stats")
    check("统计接口 200", r.status_code == 200, str(r.status_code))
    if r.status_code == 200:
        check("已删料盘的价格不再计入",
              abs(r.json().get("price_total", -1) - 0.0) < 1e-9, str(r.json().get("price_total")))


# ── 6. 空盘皮重：用户实测值必须排在第一位 ─────────────────────────
def test_measured_spool_weights() -> None:
    """用户 2026-09-18 报的实测皮重。

    为什么必须钉死在测试里：皮重是「称重校准」的换算基数 —— 写错了不会报错，
    只会让「余量」悄悄偏掉几十克。而且这些数**是上秤量出来的，不是厂商标称**，
    以后谁要是「顺手按官网规格对齐一下」就会把它改回去。

    口径：`spool_weight_options(brand)` 的**第一个**是首选档，新建料盘时
    自动带出来。所以「用户实测的那个数」必须排第一，不能排在第二位。
    """
    measured = {
        "大简": 254.0,
        "Polymaker": 150.0,
        "拓竹": 239.0,
        "魔创": 220.0,
        "兰博": 160.0,
        "Kexcelled": 239.0,
        "爱酷乐": 239.0,
        "R3D": 200.0,
        "点维": 172.0,
    }
    for brand, grams in measured.items():
        opts = spool_weight_options(brand)
        check(f"{brand} 有皮重选项", bool(opts), str(opts))
        if not opts:
            continue
        check(f"{brand} 首选皮重 = 实测 {grams:g} g", float(opts[0]) == grams,
              f"实际首选 {opts[0] if opts else None} / 全部 {opts}")
        check(f"{brand} 实测值在候选里", any(float(o) == grams for o in opts), str(opts))

    # 别名写法也要落到同一份皮重上（否则用户打「icool」拿不到 239）
    for raw, brand, grams in (("icool", "爱酷乐", 239.0), ("爱酷", "爱酷乐", 239.0),
                              ("bambu", "拓竹", 239.0), ("polymaker", "Polymaker", 150.0)):
        opts = spool_weight_options(normalize_brand(raw))
        check(f"别名 {raw!r} 拿到 {brand} 的皮重", bool(opts) and float(opts[0]) == grams,
              f"实际 {opts}")

    # 没有实测数据的品牌也不能是空列表 —— 界面上会变成「皮重：无选项」，
    # 而新建料盘时拿不到默认值。（它们走的是「估算」档，注释里已标明。）
    for brand in BRAND_PRESETS:
        if brand == "其他":
            continue
        check(f"{brand} 皮重非空", spool_weight_options(brand) != [], "空列表")


if __name__ == "__main__":
    print("== 品牌归一 ==")
    test_normalize()
    test_no_duplicate_brands()
    test_brand_migration()
    test_http_brand()
    test_http_delete()
    print("\n== 空盘皮重（用户实测） ==")
    test_measured_spool_weights()
    print(f"\n通过 {len(PASSED)} 项，失败 {len(FAILED)} 项")
    if FAILED:
        print("失败项：", FAILED)
        sys.exit(1)
    print("全部通过")
