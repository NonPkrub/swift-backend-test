"""Idempotency-Key example for POST /payments, standard library only.

The client sends a unique Idempotency-Key with each new payment.
If the network drops and the client retries with the same key,
the server returns the saved response and does not charge twice.
"""

import itertools

# In-memory dict for the demo; production keeps this in a DB/Redis with a unique key and a TTL
saved_requests = {}  # idempotency_key -> (request_body, (status, response_body))
payments = []  # the side effect: every payment actually created
next_payment_id = itertools.count(1)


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


if __name__ == "__main__":
    body = {"amount": 500}

    first = create_payment("key-abc", body)
    print("first request     :", first)

    # The client never saw the first response (timeout), so it retries with the same key.
    retry = create_payment("key-abc", body)
    print("retry, same key   :", retry)
    assert retry == first
    assert len(payments) == 1, "the payment must be created exactly once"

    # A new key is a new payment.
    other = create_payment("key-xyz", body)
    print("new key           :", other)
    assert other == (201, {"id": 2, "amount": 500})
    assert len(payments) == 2

    # The same key with a different body is a client bug, so reject it.
    conflict = create_payment("key-abc", {"amount": 999})
    print("same key, new body:", conflict)
    assert conflict[0] == 409
    assert len(payments) == 2

    print("all tests passed")
