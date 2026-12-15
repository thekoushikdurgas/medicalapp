# Notifications and Event Delivery

## Notification categories

- Account verification and access changes.
- Order received, confirmed, packed, dispatched and delivered.
- Delivery assignment and failed delivery.
- Invoice, credit note, payment receipt and outstanding reminder.
- Supplier purchase order and goods-receipt updates.
- Expiry, recall, low-stock and operational alerts.

## Delivery channels

Start with in-app notifications and email/SMS where configured. WhatsApp Business integration is a future capability and must follow provider terms and consent requirements.

## Reliability

- Write domain events to a transactional outbox with the business transaction.
- Dispatch asynchronously with retry and backoff.
- Use idempotency keys to prevent duplicate messages.
- Track queued, sent, delivered, failed and suppressed states where supported.
- Do not expose private customer data in notification previews or logs.
- Notifications must not be the source of truth for order/payment state.

## User preferences

Store channel preferences and consent where required. Critical operational/security notices may follow separate policy. Provide language preference for English/Bengali when localization is enabled.
