## Question
![](/assets/q_idempotency.png)
## Response Section

### Idempotency คืออะไร

operation ที่เป็น **idempotent** คือ operation ที่เรียกซ้ำกี่ครั้งก็ได้ แล้ว **state บน server หลังเรียก N ครั้ง เท่ากับหลังเรียก 1 ครั้ง**

ใน RESTful API หมายความว่า client ส่ง request เดิมซ้ำได้โดยไม่เกิดผลข้างเคียง (side effect) เพิ่ม เช่น ไม่สร้าง record ซ้ำ และไม่ตัดเงินซ้ำ

ข้อสังเกต: idempotency ดูที่ **state** ไม่ได้ดูที่ response ทุกตัว เช่น `DELETE /users/5` ครั้งแรกได้ `204` ครั้งที่สองอาจได้ `404` แต่ state เหมือนกัน คือ user 5 ไม่มีอยู่แล้ว จึงยังนับว่า idempotent

### HTTP methods ไหน idempotent

| Method | Idempotent | เหตุผล |
|---|---|---|
| `GET` | ใช่ | อ่านอย่างเดียว ไม่เปลี่ยน state (เป็น safe method ด้วย) |
| `HEAD` | ใช่ | เหมือน `GET` แต่ไม่มี body |
| `OPTIONS` | ใช่ | ถามว่า resource รองรับอะไร ไม่เปลี่ยน state |
| `PUT` | ใช่ | **แทนที่** resource ทั้งก้อนด้วยค่าที่ส่งไป ส่งซ้ำก็ได้ค่าเดิม |
| `DELETE` | ใช่ | ลบแล้วก็คือไม่มี ลบซ้ำ state ก็ยังเป็น "ไม่มี" |
| `POST` | ไม่ | ทุกครั้งที่เรียกมักสร้าง resource ใหม่ เช่น `POST /payments` สองครั้ง = จ่ายสองครั้ง |
| `PATCH` | ไม่ (โดย default) | แก้บางส่วน ขึ้นกับว่าแก้แบบไหน `{"name": "A"}` ส่งซ้ำได้ผลเดิม แต่ `{"balance": "+100"}` ส่งซ้ำแล้วยอดเพิ่มทุกครั้ง |

ข้อนี้เป็น **ข้อตกลงตาม spec (RFC 9110)** server ต้อง implement ให้ตรงเอง เช่น ถ้าเขียน `PUT` ให้บวกยอดเงิน มันก็ไม่ idempotent แล้ว

### ทำไมสำคัญ: retry

network ไม่น่าเชื่อถือ client ส่ง request ไปแล้วเจอ **timeout** หรือ connection หลุด จะไม่รู้ว่า server

1. ไม่ได้รับ request เลย หรือ
2. ทำงานเสร็จแล้ว แต่ response หายระหว่างทาง

ทางเดียวที่ปลอดภัยคือ retry และ retry ปลอดภัยก็ต่อเมื่อ operation เป็น idempotent

- `GET`, `PUT`, `DELETE`: retry ได้เลย ผลไม่เปลี่ยน (HTTP client, proxy, load balancer หลายตัวจึง retry ให้อัตโนมัติ)
- `POST`: retry แบบตรงๆ อาจเกิด **double charge** หรือ order ซ้ำ ต้องทำให้มัน idempotent เอง ด้วย **Idempotency-Key**

### Idempotency-Key ทำงานอย่างไร

1. client สร้าง key ที่ไม่ซ้ำ (เช่น UUID) ต่อ **หนึ่งการกระทำ** แล้วส่งใน header `Idempotency-Key`
2. ถ้า retry การกระทำเดิม ให้ใช้ key เดิม
3. server เจอ key ครั้งแรก: ทำงานจริง แล้ว **เก็บ response ไว้คู่กับ key**
4. server เจอ key ที่เคยเห็น: **คืน response ที่เก็บไว้** ไม่ทำ side effect ซ้ำ
5. key เดิมแต่ body ต่างจากเดิม: เป็น bug ฝั่ง client ตอบ `409 Conflict` (บางระบบใช้ `422`)

Stripe และ payment API หลายเจ้าใช้แบบนี้

### ตัวอย่าง code (Python, stdlib อย่างเดียว)

ไฟล์เต็ม: [main.py](./main.py)

```python
saved_requests = {}  # idempotency_key -> (request_body, (status, response_body))
payments = []  # the side effect: every payment actually created
next_payment_id = itertools.count(1)  # 1, 2, 3, ...  (import itertools)


def create_payment(idempotency_key, body):
    """Handle POST /payments. Returns (status_code, response_body)."""
    if idempotency_key in saved_requests:
        saved_body, saved_response = saved_requests[idempotency_key]
        if saved_body != body:
            return 409, {"error": "key reused with a different body"}
        return saved_response

    payment = {"id": next(next_payment_id), "amount": body["amount"]}
    payments.append(payment)
    response = (201, payment)
    saved_requests[idempotency_key] = (body, response)
    return response
```

อธิบายทีละส่วน

- `saved_requests` คือ store ของ key ที่เคยเห็น เก็บทั้ง body เดิม (ไว้เช็ก 409) และ response เดิม (ไว้คืนซ้ำ)
- `if idempotency_key in saved_requests` เคยเห็น key นี้แล้ว จึงไม่สร้าง payment ใหม่
- `if saved_body != body` key เดิมแต่ข้อมูลไม่ตรง ตอบ `409`
- `return saved_response` retry ได้ response เดิมเป๊ะ รวม `id` เดิม client จึงไม่รู้ด้วยซ้ำว่าเป็นครั้งที่สอง
- ส่วนล่างคือครั้งแรกที่เห็น key ทำ side effect จริง (`payments.append`) แล้วบันทึก response ก่อนคืน

`__main__` block จำลอง retry หลัง timeout แล้ว `assert` ว่า payment ถูกสร้าง **ครั้งเดียว**

ผลการรัน (จากโฟลเดอร์ `backend/` เมื่อ activate venv แล้ว: `python 3_api_concept/1_idempotency/main.py`)

```text
first request     : (201, {'id': 1, 'amount': 500})
retry, same key   : (201, {'id': 1, 'amount': 500})
new key           : (201, {'id': 2, 'amount': 500})
same key, new body: (409, {'error': 'key reused with a different body'})
all tests passed
```

### ใน production ต้องเพิ่มอะไร

ตัวอย่างนี้ใช้ `dict` ในหน่วยความจำเพื่อให้อ่านง่าย ของจริงต้อง

- เก็บ key ใน DB หรือ Redis ที่ทุก server instance เห็นร่วมกัน และตั้ง TTL (เช่น 24 ชั่วโมง)
- กัน request ซ้ำที่มา **พร้อมกัน** ด้วย unique constraint บน key หรือ lock ตัวที่สองที่มาระหว่างตัวแรกยังทำงานอยู่ ตอบ `409` ให้ client รอแล้วลองใหม่
- บันทึก side effect กับ key ใน **transaction เดียวกัน** ถ้าไม่ทำ server อาจ crash หลังตัดเงินแต่ก่อนบันทึก key แล้ว retry ก็จะตัดเงินซ้ำ
- ผูก key กับ user ด้วย กัน user คนหนึ่งเอา key ของอีกคนมาใช้
