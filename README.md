# jfet-analyzer

Lab 05 — Individual JFET Project · ENG29 2121 Computer Programming for Electrical Engineers

N-channel JFET (DC only): วาด Transfer Characteristic ตามสมการ Shockley และหา
Q-point ของวงจร Self-Bias พร้อมตรวจย่านการทำงาน

## ทำอะไรได้

- พลอต `ID` (mA) เทียบกับ `VGS` (V) ตาม `ID = IDSS(1 − VGS/VP)²` และบันทึกเป็น PNG
- หา `IDQ`, `VGSQ`, `VDSQ` ของวงจร Self-Bias (`VGS = −ID·RS`) พร้อมเลือกรากที่อยู่ในช่วงฟิสิกส์
- รายงานสถานะ 5 แบบ: `VALID`, `CUTOFF`, `SATURATION_FAIL`, `NO_PHYSICAL_ROOT`, `INVALID_INPUT`
- ตรวจค่าอินพุตก่อนคำนวณ (หน่วย mA / kΩ / V ไม่ผสมกันทั้งระบบ)

## ความต้องการของระบบ

- Python 3.10 ขึ้นไป (ทดสอบบน 3.15.2)
- matplotlib (ติดตั้งผ่าน `requirements.txt`)

## ติดตั้ง

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## รัน

ค่าเริ่มต้นของ Transfer Curve คือ `VP..0` จำนวน 101 จุด และ Self-Bias ไม่รับ `VGS`
(คำนวณจาก `VGS = −ID·RS` เอง)

```powershell
python main.py --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1
```

ตัวอย่างผลลัพธ์จริง (ย่อตาราง):

```
=== Transfer Characteristic (Shockley) ===
IDSS = 8.000 mA
VP = -4.000 V
VGS (V)    ID (mA)
--------   --------
  -4.000      0.000
  -2.000      2.000
   0.000      8.000
...

=== Self-Bias Q-Point ===
VDD = 15.000 V
RD = 2.000 kΩ
RS = 1.000 kΩ
IDQ = 2.000 mA
VGSQ = -2.000 V
VDSQ = 9.000 V
สถานะ: VALID — จุดทำงานอยู่ในย่าน Saturation
บันทึกกราฟ: outputs\transfer_curve.png
```

### ตัวเลือกทั้งหมด

| Option | หน่วย | ค่าเริ่มต้น | ความหมาย |
|---|---|---|---|
| `--idss` | mA | (ต้องระบุ) | กระแสอิ่มตัวที่ `VGS = 0` ต้อง > 0 |
| `--vp` | V | (ต้องระบุ) | Pinch-off voltage ต้อง < 0 |
| `--vdd` | V | (ต้องระบุ) | แหล่งจ่าย ต้อง > 0 |
| `--rd` | kΩ | (ต้องระบุ) | RD ต้อง > 0 |
| `--rs` | kΩ | (ต้องระบุ) | RS ต้อง > 0 |
| `--vgs-start` | V | `VP` | จุดเริ่มของกราฟ ต้อง ≥ `VP` |
| `--vgs-stop` | V | `0` | จุดสิ้นสุดของกราฟ ต้อง ≤ 0 |
| `--points` | จำนวน | `101` | จำนวนจุด (2–1000) |
| `--out` | path | `outputs/transfer_curve.png` | ไฟล์กราฟ |
| `--no-plot` | — | ปิด | ไม่บันทึกกราฟ |

### ตัวอย่างเคส Warning (VDD ต่ำเกินไป)

```powershell
python main.py --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1 --out outputs/transfer_curve_vdd6.png
```

```
VDSQ = 0.000 V
สถานะ: SATURATION_FAIL — VDS ต่ำกว่า VGS - VP แบบจำลอง Shockley ใช้ไม่ได้ในย่านนี้
```

### ตัวอย่างเคสอินพุตผิด

```powershell
python main.py --idss 8 --vp 4 --vdd 15 --rd 2 --rs 1 --no-plot
```

```
สถานะ: INVALID_INPUT — VP ต้องติดลบสำหรับ N-channel JFET (ได้รับ 4.0 V)
```

exit code = 2 และไม่มี traceback

## สถานะที่โปรแกรมรายงาน

| Status | ความหมาย |
|---|---|
| `VALID` | Q-point อยู่ในย่าน Saturation (`VDS ≥ VGS − VP`) |
| `CUTOFF` | `ID ≈ 0` JFET อยู่ใน Cutoff |
| `SATURATION_FAIL` | คำนวณได้แต่ `VDS` ต่ำกว่า `VGS − VP` แบบจำลองใช้ไม่ได้ |
| `NO_PHYSICAL_ROOT` | ไม่มีรากที่อยู่ในช่วง `VP ≤ VGS ≤ 0` (สถานะป้องกัน) |
| `INVALID_INPUT` | ค่าอินพุตผิดสัญญา หยุดก่อนคำนวณ |

## ทดสอบ

```powershell
python -m unittest discover -s tests -v
```

48 เทสต์ ครอบคลุม Transfer Model, Self-Bias Solver, Region Check, Validation, CLI และการบันทึกกราฟ

## เอกสาร

- `docs/ideas.md` — แนวคิดก่อนใช้ AI + AI Review
- `docs/design.md` — Requirements, Acceptance Criteria, I/O Contract, Data Flow Diagram
- `docs/validation.md` — ผลทดสอบ J1–J6 พร้อมการคำนวณมือ

## โครงสร้าง

```
main.py              CLI (validate → คำนวณ → พิมพ์ผล → บันทึกกราฟ)
src/jfet_model.py    Shockley transfer model
src/self_bias.py     Q-point solver + region check
src/validation.py    กติกาการตรวจอินพุตทั้งหมด
src/plotting.py      เรนเดอร์กราฟ ID–VGS
tests/               unittest
outputs/             กราฟที่รันจริง
```

## Out of Scope

ไม่รองรับ P-channel JFET, MOSFET, BJT, AC small-signal analysis, Web UI และ SPICE
