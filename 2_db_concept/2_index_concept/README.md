## Question
![](/assets/q_indexing.png)
## Response Section

Index คือโครงสร้างข้อมูลแยกจากตาราง ที่เก็บค่าของคอลัมน์ที่เลือกไว้แบบเรียงลำดับ พร้อมตำแหน่งของแถวจริง ใน PostgreSQL ค่า default คือ B-tree ทำให้หาค่าได้ในเวลาประมาณ O(log n) แทนการอ่านทุกแถว (Seq Scan)

ตารางที่ใช้เป็นตัวอย่าง:

```sql
CREATE TABLE users (
    id    bigserial PRIMARY KEY,
    email text NOT NULL
);

CREATE TABLE orders (
    id          bigserial PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES users (id),
    status      text NOT NULL,          -- 'pending', 'paid', 'cancelled'
    created_at  timestamptz NOT NULL DEFAULT now()
);
```

### ข้อดี

#### 1. ค้นหาแถวได้เร็วขึ้นมาก

- ไม่มี index: `WHERE customer_id = 42` ต้องอ่านทุกแถว ถ้ามี 10 ล้านแถวก็อ่าน 10 ล้านแถว
- มี index: B-tree เดินลงไปไม่กี่ระดับแล้วเจอแถวที่ต้องการเลย ใช้ได้ทั้ง `=`, `<`, `>`, `BETWEEN`

```sql
CREATE INDEX idx_orders_customer ON orders (customer_id);
SELECT * FROM orders WHERE customer_id = 42;   -- Index Scan แทน Seq Scan
```

#### 2. ORDER BY และ LIMIT ไม่ต้อง sort ใหม่

- index เก็บค่าเรียงไว้แล้ว ฐานข้อมูลอ่านตามลำดับใน index แล้วหยุดเมื่อครบ 20 แถว ไม่ต้องดึงออเดอร์ทั้งหมดมา sort
- ตัวอย่าง: หน้า "ออเดอร์ล่าสุดของฉัน"

```sql
CREATE INDEX idx_orders_customer_created ON orders (customer_id, created_at);
SELECT * FROM orders WHERE customer_id = 42 ORDER BY created_at DESC LIMIT 20;
```

#### 3. JOIN เร็วขึ้น

- การ join `users` กับ `orders` ต้องหาออเดอร์ของแต่ละ user ถ้า `orders.customer_id` มี index ก็หาได้ทันทีแทนการ scan ทั้งตาราง
- PostgreSQL ไม่สร้าง index ให้คอลัมน์ foreign key อัตโนมัติ ต้องสร้างเอง (Django สร้างให้ `ForeignKey` โดย default)

#### 4. บังคับค่าไม่ซ้ำ (uniqueness)

- `UNIQUE` index ทำให้ฐานข้อมูลปฏิเสธค่าซ้ำ แม้มี 2 request สมัครด้วยอีเมลเดียวกันพร้อมกัน ซึ่งการเช็คในโค้ดแอปกันไม่ได้
- index ตัวเดียวกันนี้ยังทำให้ login ด้วยอีเมลค้นได้เร็วด้วย

```sql
CREATE UNIQUE INDEX uq_users_email ON users (email);
```

### ข้อจำกัด

#### 1. เขียนข้อมูลช้าลง (write cost)

- ทุก INSERT ต้องเพิ่มข้อมูลลงทุก index และ UPDATE ที่แก้คอลัมน์ใน index ก็ต้องแก้ index ด้วย ตารางที่มี 6 index การ INSERT หนึ่งแถวคือเขียน 7 ที่ (ตาราง 1 + index 6)
- ตัวอย่าง: ตาราง log หรือ event ที่ INSERT หลายพันแถวต่อวินาทีแต่แทบไม่มีใคร query ถ้าใส่ index เยอะ throughput ของการเขียนจะตก
- ทางแก้: ลบ index ที่ไม่มี query ใช้ ดูได้จาก `idx_scan = 0`

```sql
SELECT indexrelname, idx_scan FROM pg_stat_user_indexes WHERE relname = 'orders';
```

#### 2. ใช้พื้นที่ดิสก์และหน่วยความจำ (storage)

- index เป็นสำเนาของคอลัมน์ที่เลือก บางครั้งขนาดใกล้เคียงหรือใหญ่กว่าตารางเอง
- index ต้องถูกโหลดเข้า RAM (shared_buffers) ถึงจะเร็ว index เยอะเกินจะแย่งพื้นที่ cache กับข้อมูลจริง

```sql
SELECT pg_size_pretty(pg_relation_size('orders')) AS table_size,
       pg_size_pretty(pg_indexes_size('orders'))  AS all_indexes_size;
```

#### 3. คอลัมน์ที่ค่าซ้ำกันเยอะ (low selectivity, low cardinality)

- selectivity คือสัดส่วนแถวที่ query ดึงกลับมา ถ้า query ดึงแถวส่วนใหญ่ของตาราง การอ่านผ่าน index (กระโดดไปมาทีละแถว) ช้ากว่าอ่านทั้งตารางตามลำดับ
- ตัวอย่าง: `status` มีแค่ 3 ค่า และ 90% ของแถวเป็น `'paid'` query `WHERE status = 'paid'` จะได้ Seq Scan แม้มี index ก็ตาม index นี้จึงมีแต่ต้นทุนการเขียน
- ทางแก้: ถ้า query ค่าที่หายากบ่อย เช่น `'pending'` ใช้ partial index ที่เก็บเฉพาะแถวนั้น ขนาดเล็กกว่ามาก

```sql
CREATE INDEX idx_orders_pending ON orders (created_at) WHERE status = 'pending';
```

#### 4. ลำดับคอลัมน์ใน composite index สำคัญ (leftmost prefix)

- index `(customer_id, created_at)` เรียงตาม `customer_id` ก่อน แล้วค่อยเรียง `created_at` ภายในลูกค้าคนเดียวกัน เหมือนสมุดโทรศัพท์ที่เรียงนามสกุลก่อนชื่อ
- ใช้ได้ดี: `WHERE customer_id = 42` และ `WHERE customer_id = 42 AND created_at >= '2024-01-01'`
- ใช้ไม่ได้ดี: `WHERE created_at >= '2024-01-01'` อย่างเดียว เพราะวันที่กระจายอยู่ทุกกลุ่มลูกค้า ต้อง scan ทั้ง index หรือทั้งตาราง
- หลักการ: คอลัมน์ที่เทียบด้วย `=` ไว้ซ้าย คอลัมน์ที่เป็นช่วง (range) หรือใช้ sort ไว้ขวา ถ้ามี query ที่กรองแค่ `created_at` บ่อย ต้องมี index แยกให้มัน
- ผลพลอยได้: เมื่อมี `(customer_id, created_at)` แล้ว index `(customer_id)` ตัวเดี่ยวซ้ำซ้อน ลบทิ้งได้ เพราะ query ที่กรอง `customer_id` อย่างเดียวใช้ส่วนซ้ายของ composite index ได้อยู่แล้ว

#### 5. Query บางแบบทำให้ใช้ index ไม่ได้

ฐานข้อมูลใช้ index ได้เมื่อเงื่อนไขเทียบกับค่าในคอลัมน์ตรง ๆ แบบเดียวกับที่ index เก็บไว้ ถ้าค่าที่เทียบถูกแปลงก่อน index จะช่วยไม่ได้

| Query ที่ใช้ index ไม่ได้ | เหตุผล | ทางแก้ |
|---|---|---|
| `WHERE lower(email) = 'a@x.com'` | index เก็บค่า `email` ไม่ใช่ `lower(email)` ฐานข้อมูลต้องคำนวณทุกแถว | expression index: `CREATE INDEX ON users (lower(email));` |
| `WHERE email LIKE '%@gmail.com'` | B-tree เรียงจากตัวอักษรตัวแรก ถ้าขึ้นต้นด้วย `%` ไม่รู้จะเริ่มค้นตรงไหน (ส่วน `LIKE 'som%'` ใช้ B-tree ได้ ถ้าเป็น collation `C` หรือสร้างด้วย `text_pattern_ops`) | ใช้ GIN index กับ `pg_trgm` หรือเก็บ domain แยกเป็นคอลัมน์ของตัวเอง |
| `WHERE customer_id = 42.0` | `42.0` เป็น `numeric` PostgreSQL จึงแปลง `customer_id` ทุกแถวเป็น `numeric` ก่อนเทียบ (implicit type cast) ไม่ตรงกับ index ที่เป็น `bigint` | ส่งค่าให้ชนิดตรงกับคอลัมน์ เช่น `42` (ใน MySQL ปัญหาเดียวกันเกิดเมื่อเทียบคอลัมน์ `varchar` กับตัวเลข) |
| `WHERE customer_id = 42 OR status = 'pending'` | index `(customer_id)` ช่วยได้แค่ครึ่งเดียว แถวที่ตรงเงื่อนไขขวาอาจอยู่ที่ไหนก็ได้ จึงต้อง scan ทั้งตาราง | มี index ของแต่ละคอลัมน์ให้ PostgreSQL รวมผลด้วย BitmapOr หรือแยกเป็น 2 query แล้ว `UNION` |

#### 6. ต้องดูแลต่อเนื่อง (maintenance)

- `CREATE INDEX` ปกติจะ lock ไม่ให้เขียนตารางจนสร้างเสร็จ บนตารางใหญ่ใน production ต้องใช้ `CREATE INDEX CONCURRENTLY`
- เมื่อ UPDATE และ DELETE เยอะ index จะบวม (bloat) อาจต้อง `REINDEX CONCURRENTLY`
- planner เลือกใช้ index จากสถิติ ถ้าสถิติเก่า (ยังไม่ได้ `ANALYZE`) อาจเลือกแผนผิด

### หลักการเลือกทำ index

- ทำ index ตาม query จริงที่ระบบใช้ (WHERE, JOIN, ORDER BY) ไม่ใช่ใส่ทุกคอลัมน์เผื่อไว้
- ตรวจด้วย `EXPLAIN ANALYZE` ว่า query ใช้ index จริงและเร็วขึ้นจริง

```sql
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 42;
```
