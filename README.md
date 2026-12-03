# Backend Developer Examination

ยินดีต้อนรับสู่แบบทดสอบสำหรับตำแหน่ง Backend Developer แบบทดสอบนี้ออกแบบมาเพื่อประเมินทักษะและความรู้ในการพัฒนา Backend โดยครอบคลุมตั้งแต่การเขียนโปรแกรมเชิงตรรกะ, ความเข้าใจใน Database และ API, ไปจนถึงการพัฒนา RESTful API ด้วย Framework จริง

## รายละเอียดแบบทดสอบ

แบบทดสอบถูกแบ่งออกเป็น 4 ส่วนหลัก ผู้สมัครสามารถเข้าไปดูรายละเอียดและทำแบบทดสอบในแต่ละโฟลเดอร์ได้เลย

### ส่วนที่ 1: Logic Test
การทดสอบทักษะการแก้ปัญหาและการเขียนโปรแกรมเชิงตรรกะ (Python) ประกอบด้วย 4 ข้อย่อย:
- `1_find_tailing_zero`: หาจำนวนเลข 0 ท้ายสุดของค่า factorial
- `2_index_of_max`: หา index ของค่าที่มากที่สุดใน array
- `3_number_to_thai`: แปลงตัวเลขเป็นข้อความภาษาไทย
- `4_number_to_roman`: แปลงตัวเลขเป็นเลขโรมัน

### ส่วนที่ 2: Database Concept
การทดสอบความเข้าใจหลักการทำงานของฐานข้อมูล ประกอบด้วย 2 ข้อ (ตอบคำถามลงในไฟล์ `README.md` ของแต่ละข้อย่อย):
- `1_acid_concept`: อธิบายหลักการ ACID
- `2_index_concept`: อธิบายเกี่ยวกับการทำ Index

### ส่วนที่ 3: API Concept
การทดสอบความเข้าใจในการออกแบบและทำงานของ API ประกอบด้วย 2 ข้อ (ตอบคำถามลงในไฟล์ `README.md` ของแต่ละข้อย่อย):
- `1_idempotency`: ความเข้าใจเรื่อง Idempotency
- `2_data_format`: ความเข้าใจเรื่อง Data format ของ API

### ส่วนที่ 4: REST API Development (Django)
บททดสอบการปฏิบัติงานจริง โดยใช้ Django REST Framework ในการพัฒนา API สำหรับระบบจัดการข้อมูลโรงเรียนและบุคลากร สามารถดูรายละเอียด Requirement ทั้งหมดได้ที่ `4_rest_api/api_exam.md`

---

## เกณฑ์การให้คะแนน (คะแนนเต็ม 20 คะแนน)

เพื่อให้ผู้สมัครเห็นภาพรวมของน้ำหนักคะแนนในแต่ละส่วน เราได้แบ่งคะแนนและกำหนดสัดส่วนดังนี้:

| ส่วนที่ | หัวข้อ | คะแนน | รายละเอียด |
| :--- | :--- | :---: | :--- |
| **1** | **Logic Test** | **2** | ข้อละ 0.5 คะแนน: ประเมินจากความถูกต้องของผลลัพธ์, โค้ดที่อ่านง่าย, และประสิทธิภาพ |
| **2** | **DB Concept** | **5** | ข้อละ 2.5 คะแนน: ประเมินจากความถูกต้อง, ครบถ้วน, และความเข้าใจในเหตุผลที่อธิบาย |
| **3** | **API Concept** | **5** | ข้อละ 2.5 คะแนน: ประเมินจากความถูกต้อง, ครบถ้วน, และความเข้าใจในเหตุผลที่อธิบาย |
| **4** | **REST API (Django)** | **8** | ประเมินจากความครบถ้วนของ Requirement, โครงสร้างโค้ด, การใช้งาน Serializer/Filter, และ Best Practices |
| | **รวมทั้งหมด** | **20** | |

---

## How to run (candidate)

Every command runs from this `backend/` folder. Decisions and trade-offs are in [`NOTES.md`](NOTES.md).

### 1. Install (Python 3.10)

Django 5.0.4 needs Python 3.10 (pinned in `.python-version`). [uv](https://docs.astral.sh/uv/) downloads it if you don't have it.

```bash
uv venv --python 3.10
uv pip install -r 4_rest_api/requirements.txt ruff
source .venv/bin/activate        # Windows (Git Bash): source .venv/Scripts/activate
                                 # Windows (PowerShell): .venv\Scripts\activate
```

No uv? Make the venv with Python 3.10 itself (`py -3.10 -m venv .venv` on Windows, `python3.10 -m venv .venv` elsewhere), activate it as above, then `pip install -r 4_rest_api/requirements.txt ruff`.

### 2. Database and a user

```bash
cd 4_rest_api
python manage.py migrate
python manage.py createsuperuser   # asks for a username and password
```

In Git Bash, `createsuperuser` may print `Superuser creation skipped due to not running in a TTY`. Run it as `winpty python manage.py createsuperuser`, or from PowerShell.

### 3. Run the server and log in

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/api/v1/. Every endpoint needs a logged-in user, so the browser first asks for a username and password (HTTP Basic). Type the superuser's, or press Cancel and use the **Log in** link at the top right. The browsable API then lists the four resources: `schools`, `classrooms`, `teachers` and `students`. From Postman or curl, keep the trailing slash (`/api/v1/schools/`): a POST to `/api/v1/schools` without it gets Django's debug error page.

- The API reads JSON only (the starter's parser setting). In the browsable API, the form at the bottom of each page is a JSON text box, pre-filled with the fields. Edit it and press POST, PUT or PATCH.
- Git Bash's `curl` mangles Thai text typed on the command line, and the API answers `400 JSON parse error`. Put the body in a UTF-8 file and send it with `--data-binary @body.json`. PowerShell's `curl.exe` and Postman send Thai as is.
- Stop the server with Ctrl+C before step 4, or run step 4 in a second terminal with the venv activated.

### 4. Run the API tests

```bash
python manage.py test apis
python manage.py check
```

### 5. Run the Part 1 exercises and the Part 3 demo

Their unit tests run in one command, with a line per test:

```bash
cd ..   # back to backend/
python -m unittest discover -s tests -v
```

Each file also checks itself with `assert`s and prints `all tests passed` when run on its own:

```bash
python 1_logic_test/1_find_tailing_zero/main.py
python 1_logic_test/2_index_of_max/main.py
python 1_logic_test/3_number_to_thai/main.py
python 1_logic_test/4_number_to_roman/main.py
python 3_api_concept/1_idempotency/main.py   # Part 3: idempotency key demo
```

### 6. Lint and format

```bash
ruff check . && ruff format --check .
```
