## Question
![](/assets/q_data_format.png)
## Response Section

### ภาพรวม

- **JSON**: text format อ่านได้ด้วยตา ไม่ต้องมี schema ทุกภาษาและทุก browser อ่านได้ทันที
- **Protocol Buffers (Protobuf)**: binary format ของ Google ต้องประกาศ schema ในไฟล์ `.proto` ก่อน แล้วใช้ `protoc` generate code ออกมาให้แต่ละภาษา ใช้คู่กับ gRPC บ่อยที่สุด

### ตัวอย่างข้อมูลเดียวกัน

schema (`user.proto`):

```proto
syntax = "proto3";

message User {
  int32 id = 1;
  string name = 2;
  bool active = 3;
}
```

| | ข้อมูลที่ส่งจริง | ขนาด |
|---|---|---|
| JSON | `{"id":150,"name":"Somchai","active":true}` | 41 bytes |
| Protobuf | `08 96 01 12 07 53 6f 6d 63 68 61 69 18 01` | 14 bytes |

Protobuf เล็กกว่าเพราะไม่ส่งชื่อ field เลย ส่งแค่ **field number** (`1`, `2`, `3` จาก schema) รวมกับ type ใน byte เดียว (`08` = field 1 เป็น varint) และเก็บตัวเลขแบบ varint (`150` ใช้ 2 bytes คือ `96 01` แทนที่จะเป็นตัวอักษร `"150"`) ฝั่งรับต้องมี schema เดียวกันถึงจะรู้ว่า field 1 คือ `id`

### เปรียบเทียบทีละด้าน

| ด้าน | JSON | Protobuf |
|---|---|---|
| Format | text (UTF-8) | binary |
| Schema | ไม่บังคับ (มี JSON Schema / OpenAPI ได้ แต่เป็นทางเลือก) | บังคับ ต้องมีไฟล์ `.proto` |
| Type | มีแค่ string, number, boolean, null, object, array ไม่แยก int กับ float | type ชัด เช่น `int32`, `int64`, `double`, `bool`, `bytes`, `enum` |
| ขนาด | ใหญ่กว่า เพราะส่งชื่อ field และ `{}` `""` ทุก record | เล็กกว่า มักเล็กกว่าหลายเท่า (ตัวอย่างบน 41 กับ 14 bytes) |
| ความเร็ว parse | ช้ากว่า ต้อง parse text ทีละตัวอักษร | เร็วกว่า อ่าน binary ตามตำแหน่งที่รู้ type อยู่แล้ว |
| อ่านด้วยตา | อ่านได้เลย debug ง่าย ดูใน browser DevTools หรือ `curl` ได้ | อ่านไม่ได้ ต้องมี `.proto` และเครื่องมือ decode (เช่น `protoc --decode`, `grpcurl`) |
| Tooling | ไม่ต้องติดตั้งอะไร ทุกภาษามี built-in (`json` ใน Python, `JSON.parse` ใน JS) | ต้องติดตั้ง `protoc` + plugin ของแต่ละภาษา และ generate code ใหม่ทุกครั้งที่แก้ schema |
| Versioning | ไม่มีกฎ เพิ่ม field ได้ แต่ถ้า rename หรือลบ field client เก่าพังได้โดยไม่มีอะไรเตือน | มีกฎชัด เพิ่ม field ใหม่ด้วย number ใหม่ได้ (client เก่า ignore field ที่ไม่รู้จัก) ห้ามเปลี่ยน number หรือ type ของ field เดิม field ที่เลิกใช้ให้ `reserved` ไว้ ทำให้ backward และ forward compatible |
| Browser | รองรับ native | ไม่มี native support ถ้าใช้ gRPC จาก browser ต้องผ่าน **gRPC-Web** และ proxy (เช่น Envoy) |

### ข้อดี ข้อเสีย

**JSON**

- ข้อดี
  - อ่านและเขียนด้วยมือได้ debug ง่าย
  - ไม่ต้องตกลง schema ล่วงหน้า เริ่มงานได้เร็ว
  - ใช้ได้ทุกที่ browser, mobile, ทุกภาษา, ทุก REST tool (Postman, `curl`)
  - เป็นมาตรฐานของ public API แทบทุกตัว
- ข้อเสีย
  - payload ใหญ่ เปลือง bandwidth
  - parse ช้ากว่า กิน CPU มากกว่าเมื่อข้อมูลเยอะ
  - type หลวม เช่น ตัวเลขใหญ่เกิน 2^53 อาจเพี้ยนใน JavaScript และไม่มี type วันที่
  - ไม่มี schema บังคับ ข้อมูลผิดรูปแบบจะรู้ตอน runtime

**Protobuf**

- ข้อดี
  - payload เล็ก parse เร็ว
  - schema บังคับ และ generate code ที่มี type ให้ ผิด type รู้ตั้งแต่ตอน compile
  - `.proto` เป็นเอกสาร contract ระหว่าง service ในตัว
  - กฎ field number ทำให้ evolve schema ได้โดย client เก่าไม่พัง
- ข้อเสีย
  - อ่านด้วยตาไม่ได้ debug ยากกว่า
  - ต้องมี build step (`protoc`) และต้องแชร์ `.proto` ให้ทุกฝั่งใช้ตัวเดียวกัน
  - browser ไม่รองรับตรงๆ ต้องใช้ gRPC-Web
  - ไม่เหมาะกับข้อมูลที่ไม่มีโครงสร้างตายตัว

### เลือกใช้เมื่อไหร่

**เลือก JSON เมื่อ**

- เป็น public API หรือ API ที่ frontend (browser) เรียกตรง เช่น REST API ของ exam ข้อ 4 (`/api/v1/schools/`) ที่ frontend และ Postman ต้องอ่านได้
- ทีมเล็ก ต้องการ iterate เร็ว และ traffic ไม่ได้สูงจน bandwidth เป็นปัญหา
- ข้อมูลไม่มีโครงสร้างตายตัว เช่น config หรือ log

**เลือก Protobuf เมื่อ**

- เป็นการคุยกันระหว่าง microservice ภายใน (service-to-service ผ่าน gRPC) ที่ traffic สูงและ latency สำคัญ เช่น order service เรียก inventory service หลายพันครั้งต่อวินาที
- mobile app ที่ต้องประหยัด data และ battery
- หลายทีมหลายภาษาใช้ contract เดียวกัน และต้องการให้ compiler จับ type ผิดให้

ระบบจริงหลายแห่งใช้ทั้งคู่ คือ JSON ที่ขอบระบบ (public/browser) และ Protobuf ภายใน
