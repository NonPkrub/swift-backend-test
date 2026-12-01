## Question
![](/assets/q_acid.png)
## Response Section

ACID คือคุณสมบัติ 4 ข้อของ transaction ในฐานข้อมูล ทำให้งานหลายคำสั่งที่ต้องสำเร็จไปด้วยกันไม่ทิ้งข้อมูลไว้ในสภาพครึ่ง ๆ กลาง ๆ

### ตัวอย่างที่ใช้ตลอดคำตอบ: โอนเงิน

โอน 500 บาทจากบัญชี A (ยอด 1,000) ไปบัญชี B

```sql
CREATE TABLE accounts (
    id      text PRIMARY KEY,
    balance numeric NOT NULL CHECK (balance >= 0)
);

BEGIN;
UPDATE accounts SET balance = balance - 500 WHERE id = 'A';
UPDATE accounts SET balance = balance + 500 WHERE id = 'B';
INSERT INTO transfers (from_id, to_id, amount) VALUES ('A', 'B', 500);
COMMIT;
```

### 1. ความหมายของ A, C, I, D

#### A: Atomicity (ทำครบทั้งหมด หรือไม่ทำเลย)

- ทุกคำสั่งใน transaction ต้องสำเร็จทั้งชุด ถ้าคำสั่งไหนล้ม ฐานข้อมูลจะ rollback ทุกคำสั่งที่ทำไปแล้ว
- ตัวอย่าง: หัก A ไปแล้ว 500 แต่ UPDATE ของ B ล้ม หรือ server ดับก่อน COMMIT ฐานข้อมูลจะคืนยอด A กลับเป็น 1,000 เงินจึงไม่หายไประหว่างทาง
- ถ้าไม่มี transaction แต่ละ UPDATE จะ commit ทันที เงินของ A ถูกหักแล้ว แต่ B ไม่ได้รับ

#### C: Consistency (ข้อมูลถูกต้องตามกฎทั้งก่อนและหลัง transaction)

- transaction พาข้อมูลจากสถานะที่ถูกต้องไปสู่สถานะที่ถูกต้องอีกสถานะหนึ่ง ถ้าผิดกฎข้อใดจะถูกยกเลิกทั้งชุด
- ตัวอย่าง: ถ้า A มีแค่ 300 คำสั่งหัก 500 จะทำให้ balance ติดลบ ผิด `CHECK (balance >= 0)` ฐานข้อมูลจึงคืน error และ rollback ทั้ง transaction
- ข้อควรรู้: ฐานข้อมูลตรวจได้เฉพาะกฎที่ประกาศไว้ใน schema (NOT NULL, UNIQUE, FOREIGN KEY, CHECK) ส่วนกฎอย่าง "ยอดเงินรวมของระบบต้องเท่าเดิม" ฐานข้อมูลไม่รู้ แอปต้องเขียน transaction ให้หักและเพิ่มเงินเท่ากันเอง

#### I: Isolation (transaction ที่ทำพร้อมกันไม่รบกวนกัน)

- transaction ที่ยังไม่ commit จะไม่ให้คนอื่นเห็นข้อมูลระหว่างทาง และผลลัพธ์ควรเหมือนรันทีละ transaction ตามระดับ isolation level ที่เลือก
- ตัวอย่าง 1: ระหว่างที่หัก A แล้วแต่ยังไม่ COMMIT รายงานยอดเงินที่ query พร้อมกันจะยังเห็น A = 1,000 ไม่เห็นยอดครึ่งทาง (ไม่มี dirty read)
- ตัวอย่าง 2: มีคำขอโอนจาก A สองคำขอพร้อมกัน คำขอละ 800 ถ้าแอปอ่านยอดมาเช็คใน Python แล้วค่อยเขียนยอดใหม่กลับไป ทั้งสองคำขอจะอ่านได้ 1,000 ผ่านการเช็คทั้งคู่ แล้วเขียนทับกัน (lost update) ทางแก้คือ lock แถวด้วย `SELECT ... FOR UPDATE` หรือใช้ isolation level `SERIALIZABLE`
- isolation level ใน PostgreSQL มี `READ COMMITTED` (ค่า default), `REPEATABLE READ`, `SERIALIZABLE` ยิ่งสูงยิ่งปลอดภัย แต่โอกาสต้องรอ lock หรือถูก abort ก็สูงขึ้น
- PostgreSQL ทำ isolation ด้วย MVCC (เก็บหลาย version ของแถว ให้แต่ละ transaction เห็น snapshot ของตัวเอง) ร่วมกับ row lock

#### D: Durability (commit แล้วต้องไม่หาย)

- เมื่อ COMMIT ตอบกลับว่าสำเร็จ ข้อมูลนั้นต้องอยู่รอดแม้ server ดับหรือ crash ทันทีหลังจากนั้น
- ตัวอย่าง: API ตอบลูกค้าว่า "โอนสำเร็จ" หลัง COMMIT แล้วไฟดับในวินาทีต่อมา เมื่อเปิดเครื่องใหม่ รายการโอนนี้ยังอยู่ครบ
- PostgreSQL ทำได้เพราะเขียนการเปลี่ยนแปลงลง write-ahead log (WAL) และ fsync ลงดิสก์ก่อนตอบว่า commit สำเร็จ ตอนเปิดใหม่จะ replay WAL เพื่อกู้ข้อมูล
- Durability ครอบคลุมเครื่องเดียว ถ้าดิสก์พังทั้งลูก ต้องพึ่ง replication และ backup ซึ่งเป็นงานฝั่ง operation

### 2. ฐานข้อมูลรับผิดชอบอะไร และแอปพลิเคชันต้องรับผิดชอบอะไร

| เรื่อง | ฐานข้อมูลรับประกัน | แอปพลิเคชันต้องทำเอง |
|---|---|---|
| Atomicity | rollback ทุกคำสั่งใน transaction ที่ล้มหรือยังไม่ commit | กำหนดขอบเขต transaction เองว่าคำสั่งไหนต้องอยู่ใน BEGIN...COMMIT เดียวกัน (หัก A, เพิ่ม B, บันทึก transfers) |
| Consistency | บังคับ constraint ที่ประกาศไว้ (NOT NULL, UNIQUE, FK, CHECK) | ประกาศ constraint ให้ครบตั้งแต่ออกแบบ schema และบังคับกฎธุรกิจที่เขียนเป็น constraint ไม่ได้ |
| Isolation | lock และ MVCC ตาม isolation level, ตรวจจับ deadlock และ serialization conflict แล้ว abort transaction | เลือก isolation level ให้เหมาะกับงาน, lock แถวที่จะแก้ด้วย `SELECT ... FOR UPDATE`, retry เมื่อถูก abort |
| Durability | เขียน WAL และ fsync ก่อนตอบ COMMIT, กู้ข้อมูลหลัง crash | ตอบ client ว่าสำเร็จหลัง COMMIT เท่านั้น, ตั้ง replication และ backup |

รายละเอียดฝั่งแอปพลิเคชัน พร้อมตัวอย่างจากการโอนเงิน:

- **กำหนดขอบเขต transaction.** ฐานข้อมูลไม่รู้ว่า 3 คำสั่งนี้เป็นงานเดียวกัน แอปต้องห่อเอง ใน Django ค่า default คือ autocommit (แต่ละ query commit ทันที) จึงต้องใช้ `transaction.atomic()`
- **เลือก isolation level และ lock ให้ถูก.** ถ้าแอปอ่านยอดมาเช็คก่อนเขียน ต้อง lock แถวไว้ก่อน ไม่อย่างนั้นเกิด lost update ตามตัวอย่างข้อ I
- **Retry เมื่อเจอ serialization failure หรือ deadlock.** ที่ระดับ `SERIALIZABLE` หรือเมื่อเกิด deadlock PostgreSQL จะ abort transaction หนึ่งด้วย error `40001` หรือ `40P01` แอปต้องรันทั้ง transaction ใหม่ตั้งแต่ BEGIN โดยจำกัดจำนวนครั้ง และ lock บัญชีตามลำดับ id เสมอเพื่อลดโอกาส deadlock
- **บังคับกฎธุรกิจที่ constraint เขียนไม่ได้.** เช่น โอนได้ไม่เกิน 50,000 บาทต่อวัน หรือห้ามโอนเข้าบัญชีที่ถูกระงับ แอปต้องเช็คภายใน transaction เดียวกันหลัง lock แถวแล้ว
- **กันการทำซ้ำ (idempotency).** client timeout แล้วส่งคำขอเดิมซ้ำ ฐานข้อมูลจะมองเป็น transaction ใหม่และโอนเงินสองรอบ แอปต้องส่ง idempotency key มากับคำขอ และเก็บไว้ในคอลัมน์ที่มี UNIQUE constraint
- **งานนอกฐานข้อมูลไม่ถูก rollback.** การส่งอีเมลหรือเรียก payment gateway จะไม่ถูกยกเลิกตอน rollback แอปต้องทำหลัง commit สำเร็จแล้ว เช่น `transaction.on_commit()` ใน Django

ตัวอย่างฝั่งแอปใน Django ที่รวมขอบเขต transaction, lock, และกฎธุรกิจ:

```python
from django.db import transaction
from django.db.models import F


def transfer(from_id, to_id, amount):
    # ขอบเขต transaction: ทั้งก้อนสำเร็จหรือ rollback ทั้งก้อน
    with transaction.atomic():
        # lock ทั้งสองบัญชีตามลำดับ id เพื่อลดโอกาส deadlock
        locked = Account.objects.select_for_update().filter(id__in=[from_id, to_id])
        accounts = {a.id: a for a in locked.order_by("id")}
        # กฎธุรกิจที่แอปเช็คเอง (CHECK ใน DB เป็นด่านสุดท้าย)
        if accounts[from_id].balance < amount:
            raise ValueError("insufficient balance")
        Account.objects.filter(id=from_id).update(balance=F("balance") - amount)
        Account.objects.filter(id=to_id).update(balance=F("balance") + amount)
        Transfer.objects.create(from_id=from_id, to_id=to_id, amount=amount)
```

สรุปสั้น ๆ: ฐานข้อมูลให้เครื่องมือ (transaction, constraint, lock/MVCC, WAL) แอปพลิเคชันต้องเป็นคนบอกว่างานไหนคือหนึ่ง transaction กฎธุรกิจคืออะไร และต้องทำอย่างไรเมื่อ transaction ถูก abort หรือถูกส่งซ้ำ
