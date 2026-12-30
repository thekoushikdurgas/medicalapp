# Delivery and Proof of Delivery

## Assignment

Only authorized operations staff may assign delivery work. A delivery record must reference the order, destination, assigned courier and planned run/sequence.

## Courier access

Delivery users can read only their own assignments and the minimum customer/order information required to complete delivery. Hide customer financial history, internal purchase costs and unrelated orders.

## Status lifecycle

`ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED`

Alternative: `FAILED`, with mandatory failure reason and disposition. All transitions are server validated and audited.

## Proof of delivery

Supported evidence should be explicitly configured. The project baseline includes recipient digital signature and/or counter-stamp photo. Consider recipient name, timestamp and optional OTP as additional policy choices.

POD requirements:
- upload to private object storage,
- validate MIME type, size and file content,
- malware scan where available,
- store metadata and a protected object key,
- authorize access to the specific order/delivery,
- preserve audit and retention controls.

Do not store publicly accessible POD URLs or trust a client-side `DELIVERED` status flag.

## Failed delivery

Record reason (closed shop, refused, address issue, damaged package or other controlled reason), attempt time and next action. Returned goods must be reconciled against the dispatch and batch records before becoming available again.
