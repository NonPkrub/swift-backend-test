# Backend notes

Decisions a reviewer should know. Each one says what was chosen and why.

## Part 1: logic tests

### Thai number reading: when 1 is read เอ็ด
- เอ็ด is used only when a higher digit sits in the **same group below ล้าน**: 11 สิบเอ็ด, 101 หนึ่งร้อยเอ็ด, 1,000,101 หนึ่งล้านหนึ่งร้อยเอ็ด.
- When nothing sits before the 1 in its group, it stays หนึ่ง: **1,000,001 = หนึ่งล้านหนึ่ง**.
- Why: the code reads the millions and the rest as two separate groups with the same function, so each group follows the same rule. The common rule ("any units 1 above 10 is เอ็ด") would give หนึ่งล้านเอ็ด instead. Both forms are in everyday use, and I found no Royal Institute ruling that settles it. Switching would change one condition.
