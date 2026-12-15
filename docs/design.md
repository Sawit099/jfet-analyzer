# Design — N-Channel JFET Transfer & Self-Bias Analyzer

## 1. Problem Statement

นักศึกษาวิศวกรรมไฟฟ้าปี 2 ที่เรียนวิชา Engineering Electronics ต้องคำนวณจุดทำงาน (Q-point) ของวงจร N-channel JFET Self-Bias ด้วยมือ ซึ่งมักเกิดความผิดพลาดจากการแปลงหน่วย mA/kΩ การเลือกรากสมการกำลังสองผิดตัว และการใช้สมการ Shockley ทั้งที่ค่า VDS ต่ำจนหลุดจากย่าน Saturation ไปแล้ว โปรแกรมนี้จึงสร้างขึ้นเพื่อวาดกราฟ ID–VGS และคำนวณค่า IDQ, VGSQ, VDSQ พร้อมระบบคัดกรองเฉพาะคำตอบที่ผ่านเงื่อนไขทางฟิสิกส์และแจ้ง Warning เมื่อโมเดลใช้งานไม่ได้ เพื่อให้ตรวจคำตอบได้รวดเร็วและมั่นใจ

## 2. Functional Requirements (อย่างน้อย 3 ข้อ)

| ID | Requirement | Input | Output |
|---|---|---|---|
| FR-01 | สร้าง Transfer Curve ตามสมการ Shockley และบันทึกกราฟ | IDSS (mA), VP (V), VGS_start (V), VGS_stop (V), points | ชุดข้อมูล (VGS, ID), กราฟ ID–VGS หน่วย mA/V, ไฟล์ `outputs/transfer_curve.png` |
| FR-02 | หา Q-point ของวงจร Self-Bias | VDD (V), RD (kΩ), RS (kΩ), IDSS (mA), VP (V) | IDQ (mA), VGSQ (V), VDSQ (V), สถานะการทำงาน |
| FR-03 | ตรวจสอบความถูกต้องของอินพุตก่อนคำนวณ (ช่วงค่า, หน่วย, เงื่อนไขของแบบจำลอง) | ค่าอินพุตทั้งหมด | สถานะ `INVALID_INPUT` พร้อมข้อความบอกสาเหตุเป็นภาษาไทย แล้วหยุดโดยไม่คำนวณ |
| FR-04 | จัดประเภทผลลัพธ์ตามย่านการทำงานของ JFET | IDQ, VGSQ, VDSQ, VP | สถานะ `VALID`, `CUTOFF`, `SATURATION_FAIL`, `NO_PHYSICAL_ROOT` พร้อมข้อความภาษาไทย |

## 3. Non-functional Requirements (อย่างน้อย 2 ข้อ)

- NFR-01: หน่วยสอดคล้องทั้งระบบ (mA, kΩ, V) และแสดงหน่วยกำกับทุกค่าที่พิมพ์ออกมาและบนแกนกราฟ
- NFR-02: อินพุตผิดหรืออยู่นอกช่วงต้องหยุดด้วย `INVALID_INPUT` พร้อมข้อความบอกสาเหตุ ไม่ crash และไม่แสดง traceback
- NFR-03: ผลลัพธ์ต้องรันซ้ำได้ด้วยคำสั่งเดียว และให้ผลเหมือนเดิมเมื่ออินพุตเดิม

## 4. Acceptance Criteria (อย่างน้อย 4 กรณี)

| ID | Input | Expected Behavior |
|---|---|---|
| AC-01 | IDSS = 8 mA, VP = −4 V, VGS = 0 V | ID = 8.000 mA (เท่ากับ IDSS) |
| AC-02 | IDSS = 8 mA, VP = −4 V, VGS = VP = −4 V | ID ≈ 0 mA และสถานะ `CUTOFF` |
| AC-03 | IDSS = 8 mA, VP = −4 V, VGS = −2 V | ID = 2.000 mA ตรงกับ Shockley ที่คำนวณมือ |
| AC-04 | VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V, สถานะ `VALID` |
| AC-05 | เปลี่ยนเฉพาะ VDD = 6 V จาก AC-04 | VDSQ = 0 V < VGSQ − VP = 2 V → สถานะ `SATURATION_FAIL` (ไม่ใช่ผลสำเร็จ) |
| AC-06 | VP = +4 V หรือ RS = 0 kΩ | หยุดด้วย `INVALID_INPUT` พร้อมข้อความบอกสาเหตุ |
| AC-07 | VGS_start = −5 V เมื่อ VP = −4 V หรือ points = 1 | หยุดด้วย `INVALID_INPUT` |

## 5. Out-of-Scope

- ไม่รองรับ P-channel JFET, MOSFET หรือ BJT
- ไม่ทำ AC small-signal analysis
- ไม่ทำ Web UI / Flask และไม่เชื่อมต่อ SPICE
- ไม่รองรับการเลือกจุดทำงานหลายวงจรพร้อมกัน

## 6. Input / Output Contract

| Field | Unit | Rule / Range | ใช้กับ |
|---|---|---|---|
| IDSS | mA | > 0 | Transfer + Self-Bias |
| VP | V | < 0 | Transfer + Self-Bias |
| VGS_start | V | VP ≤ start < stop ≤ 0 | Transfer |
| VGS_stop | V | VP ≤ start < stop ≤ 0 | Transfer |
| points | จำนวนจุด | จำนวนเต็ม 2–1000 | Transfer |
| VDD | V | > 0 | Self-Bias |
| RD | kΩ | > 0 | Self-Bias |
| RS | kΩ | > 0 | Self-Bias |

**Output ที่ต้องมี**
- ตาราง/ข้อความ: `IDQ` (mA), `VGSQ` (V), `VDSQ` (V), `ID` ที่ VGS ที่เลือก (ถ้ามี)
- กราฟ: แกน X = VGS (V), แกน Y = ID (mA), มีชื่อเรื่องและหน่วย
- สถานะ: `VALID`, `CUTOFF`, `SATURATION_FAIL`, `NO_PHYSICAL_ROOT`, `INVALID_INPUT`
- ไฟล์กราฟ: `outputs/transfer_curve.png`

## 7. Architecture / Data Flow

```mermaid
flowchart TB
    subgraph IN["Input (CLI)"]
        I1["IDSS (mA), VP (V)<br/>VGS_start, VGS_stop, points"]
        I2["VDD (V), RD (kΩ), RS (kΩ)"]
    end

    V["Validate<br/>หน่วย / ช่วงค่า / VP &lt; 0 / points"]
    T["Transfer Model<br/>transfer_current()<br/>transfer_curve()"]
    S["Self-Bias Solver<br/>solve_q_point()"]
    R["Region Check<br/>VALID / CUTOFF / SATURATION_FAIL / NO_PHYSICAL_ROOT"]
    E["INVALID_INPUT<br/>หยุดและแจ้งสาเหตุ"]
    P["กราฟ ID–VGS<br/>outputs/transfer_curve.png"]
    O["Output<br/>IDQ (mA), VGSQ (V), VDSQ (V)<br/>+ สถานะ"]

    IN --> V
    V -- "ผ่าน" --> T
    V -- "ผ่าน" --> S
    V -- "ไม่ผ่าน" --> E
    T --> P
    S --> R
    R --> O
```

| Module | Function | Input | Output |
|---|---|---|---|
| `src/validation.py` | `validate_transfer_params()` / `validate_self_bias_params()` | อินพุตทั้งหมด | ผ่าน หรือ `ValidationError` (→ `INVALID_INPUT`) |
| `src/jfet_model.py` | `transfer_current()` | IDSS, VP, VGS | ID (mA) |
| `src/jfet_model.py` | `transfer_curve()` | IDSS, VP, VGS_start, VGS_stop, points | ชุดข้อมูล (VGS, ID) |
| `src/self_bias.py` | `solve_q_point()` | VDD, RD, RS, IDSS, VP | IDQ, VGSQ, VDSQ |
| `src/self_bias.py` | `check_region()` | IDQ, VGSQ, VDSQ, VP | สถานะ + ข้อความ |
| `src/plotting.py` | `plot_transfer_curve()` | ชุดข้อมูล (VGS, ID), Q-point, path | ไฟล์ PNG |
| `main.py` | `main()` | อาร์กิวเมนต์ CLI | validate, เรียกโมดูล, แสดงผล |

Transfer Model กับ Self-Bias Solver รับอินพุตที่ผ่าน validation แล้วแยกกันทำงาน:
Transfer สร้างกราฟ ส่วน Self-Bias หา Q-point แล้วส่งเข้า Region Check ก่อนพิมพ์ผล

## 8. Design Decision

แยก Transfer Model กับ Self-Bias Solver เป็นคนละโมดูล เพราะทั้งสองใช้พารามิเตอร์ชุดเดียวกัน (IDSS, VP) แต่ทำงานคนละทาง: Transfer สร้างกราฟ ID–VGS ตาม Shockley ส่วน Self-Bias แก้สมการ `VGS = −ID·RS` ร่วมกับ Shockley แล้วตรวจ Region แยก ทำให้ทดสอบ Transfer เดี่ยว ๆ ด้วยเคส J1–J3 ได้ และ debug ได้ทีละส่วนโดยไม่ต้องพึ่งผลของอีกโมดูล

การแก้สมการ Self-Bias ใช้สมการกำลังสองแบบ closed-form ซึ่งให้คำตอบ 2 ค่า แล้วกรองเอาเฉพาะรากที่ทำให้ `VP ≤ VGS ≤ 0` (หรือ `ID ≤ IDSS`) เพราะอีกรากอยู่เลยจุด Cutoff ไปแล้วและใช้งานจริงไม่ได้ วิธีนี้ตรวจสอบกับเครื่องคิดเลขได้ตรงไปตรงมาและเห็นชัดว่าทำไมรากอีกตัวถูกปฏิเสธ จากนั้นตรวจเงื่อนไข `VDS ≥ VGS − VP` ต่อว่ายังอยู่ในย่าน Saturation หรือไม่

Design reviewed and approved by me — 15 Dec 2026
