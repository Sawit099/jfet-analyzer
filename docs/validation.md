# Validation — N-Channel JFET Transfer & Self-Bias Analyzer

บันทึกผลการทดสอบจากโปรแกรมจริง (รันด้วย `python main.py ...` และ `python -m unittest discover -s tests -v`)

- พารามิเตอร์อ้างอิง: `IDSS = 8 mA`, `VP = −4 V`
- หน่วย: กระแส mA, แรงดัน V, ความต้านทาน kΩ (mA × kΩ = V)
- เงื่อนไขที่ใช้ตัดสิน: `ID = IDSS(1 − VGS/VP)²` ใช้ได้เมื่อ `VP ≤ VGS ≤ 0` และ Q-point ต้องผ่าน `VDS ≥ VGS − VP`

## สรุปผล

| Case | สิ่งที่ทดสอบ | ผล |
|---|---|---|
| J1 | VGS = 0 V → ID = IDSS | PASS |
| J2 | VGS = VP → ID = 0 (Cutoff) | PASS |
| J3 | VGS = −2 V → ID = 2 mA | PASS |
| J4 | Q-point ปกติ VDD = 15 V | PASS |
| J5 | VDD = 6 V → SATURATION_FAIL | PASS |
| J6 | อินพุตผิด (VP เป็นบวก, RS = 0, points = 1) | PASS |

## Case J1 — VGS = 0 V ต้องได้ ID = IDSS

**Input:** `IDSS = 8 mA`, `VP = −4 V`, `VGS = 0 V`

**Expected:** `ID = 8.000 mA`

**Observed (จริงจากตารางผลรัน 101 จุด):**

```
VGS (V)    ID (mA)
   0.000      8.000
```

**PASS** — ตรงกับ `ID = 8(1 − 0/(−4))² = 8 mA`

## Case J2 — VGS = VP ต้องเป็น Cutoff

**Input:** `IDSS = 8 mA`, `VP = −4 V`, `VGS = −4 V`

**Expected:** `ID = 0 mA` (ขอบ Cutoff พอดี)

**Observed:**

```
  -4.000      0.000
```

**PASS** — และเมื่อ `VGS` ต่ำกว่า `VP` โปรแกรม clamp เป็น 0 ไม่คืนค่ากระแสติดลบ
(มีเทสต์ `test_below_vp_current_clamps_to_zero` คุมไว้)

## Case J3 — VGS = −2 V ต้องได้ 2 mA (คำนวณมือ)

**Input:** `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V`

**คำนวณมือ:**

```
ID = IDSS (1 − VGS/VP)²
   = 8 (1 − (−2)/(−4))²
   = 8 (1 − 0.5)²
   = 8 × 0.25
   = 2.000 mA
```

**Observed:**

```
  -2.000      2.000
```

**PASS** — ตรงกับมือถึงทศนิยมตำแหน่งที่ 3

## Case J4 — Q-point ปกติ (Self-Bias)

**Input:** `VDD = 15 V`, `RD = 2 kΩ`, `RS = 1 kΩ`, `IDSS = 8 mA`, `VP = −4 V`

**คำนวณมือ:**

จาก `VGS = −ID·RS = −ID` แทนลงสมการ Shockley

```
ID = 8 (1 − VGS/(−4))² = 8 (1 + VGS/4)²
แทน VGS = −ID:   ID = 8 (1 − ID/4)²
คูณกระจาย:        ID = 8 − 4·ID + 0.5·ID²
จัดรูป:            ID² − 10·ID + 16 = 0
แยกตัวประกอบ:      (ID − 8)(ID − 2) = 0
รากที่ได้:          ID = 8 mA หรือ ID = 2 mA
```

**การเลือกราก:** แทนรากกลับไปหา `VGS = −ID·RS`

- ราก `ID = 8 mA` → `VGS = −8 V` ซึ่งต่ำกว่า `VP = −4 V` → อยู่นอกช่วง `VP ≤ VGS ≤ 0` → **ปฏิเสธ**
- ราก `ID = 2 mA` → `VGS = −2 V` อยู่ในช่วง → **รับ**

จากนั้น `VDS = VDD − ID(RD + RS) = 15 − 2(2 + 1) = 9 V`
ตรวจ Saturation: `VDS = 9 V ≥ VGS − VP = −2 − (−4) = 2 V` → ผ่าน

**Expected:** `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 9.000 V`, สถานะ `VALID`

**Observed (ผลรันจริง):**

```
=== Self-Bias Q-Point ===
VDD = 15.000 V
RD = 2.000 kΩ
RS = 1.000 kΩ
IDQ = 2.000 mA
VGSQ = -2.000 V
VDSQ = 9.000 V
สถานะ: VALID — จุดทำงานอยู่ในย่าน Saturation
```

**PASS** — ตรงกับมือทั้งสามค่า และกราฟบันทึกที่ `outputs/transfer_curve.png`
(จุด Q ถูกปักหมุดที่ `VGSQ = −2 V, IDQ = 2 mA`)

## Case J5 — VDD ต่ำเกินไป ต้องได้ Warning ไม่ใช่ผลสำเร็จ

**Input:** เปลี่ยนเฉพาะ `VDD = 6 V` (ค่าอื่นเหมือน J4)

**คำนวณมือ:** รากยังเป็น `IDQ = 2 mA`, `VGSQ = −2 V` เท่าเดิม แต่

```
VDS = 6 − 2(2 + 1) = 0 V
เงื่อนไข Saturation: VDS ≥ VGS − VP → 0 V ≥ 2 V  → ไม่จริง
```

**Expected:** `SATURATION_FAIL` ห้ามรายงาน `VALID`

**Observed:**

```
VDD = 6.000 V
IDQ = 2.000 mA
VGSQ = -2.000 V
VDSQ = 0.000 V
สถานะ: SATURATION_FAIL — VDS ต่ำกว่า VGS - VP แบบจำลอง Shockley ใช้ไม่ได้ในย่านนี้
```

**PASS** — โปรแกรมยังพิมพ์ตัวเลขที่คำนวณได้ แต่ไม่รายงานว่าจุดทำงานใช้ได้
กราฟของเคสนี้บันทึกที่ `outputs/transfer_curve_vdd6.png`

## Case J6 — อินพุตผิดต้องหยุดด้วย INVALID_INPUT

| Input ที่ผิด | Expected | Observed | ผล |
|---|---|---|---|
| `VP = +4 V` | `INVALID_INPUT` | `สถานะ: INVALID_INPUT — VP ต้องติดลบสำหรับ N-channel JFET (ได้รับ 4.0 V)` | PASS |
| `RS = 0 kΩ` | `INVALID_INPUT` | `สถานะ: INVALID_INPUT — RS ต้องมากกว่า 0 kΩ (ได้รับ 0.0)` | PASS |
| `points = 1` | `INVALID_INPUT` | `สถานะ: INVALID_INPUT — points ต้องอยู่ระหว่าง 2 ถึง 1000 (ได้รับ 1)` | PASS |
| `VGS_start = −5 V` (เมื่อ `VP = −4 V`) | `INVALID_INPUT` | `สถานะ: INVALID_INPUT — VGS_start ต้องไม่ต่ำกว่า VP = -4.0 V (ได้รับ -5.0 V)` | PASS |

ทั้งสี่กรณีโปรแกรมจบด้วย exit code 2 ไม่มี traceback หลุดออกหน้าจอ

## สถานะที่ไม่มีในผลรันชุดนี้

- `CUTOFF` และ `NO_PHYSICAL_ROOT` เป็นสถานะป้องกัน (defensive) ของ Self-Bias
  สำหรับ Self-Bias ที่ `RS > 0` จะได้รากที่อยู่ในช่วง `VP ≤ VGS ≤ 0` เสมอในทางคณิตศาสตร์
  จึงไม่เกิดกับพารามิเตอร์ในช่วงของใบงาน แต่ยังมีเทสต์คุมพฤติกรรมไว้ที่
  `tests/test_self_bias.py::CheckRegionTest`

## วิธีรันซ้ำ

```
python -m unittest discover -s tests -v        # 48 tests
python main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
python main.py --idss 8 --vp -4 --vdd 6  --rd 2 --rs 1 --out outputs/transfer_curve_vdd6.png
python main.py --idss 8 --vp 4  --vdd 15 --rd 2 --rs 1 --no-plot
```
