# Notes - System Design Part 1 - Polling, WebSockets, Pub/Sub, Webhooks, SQL vs NoSQL

By Aventure Cloud

- Polling is simple but stale between polls and wastes requests.
- Push delivers seat changes immediately; with many servers a shared pub/sub broker fans events across them.
- Webhooks are server-to-server callbacks; sign them and retry with a cap.
- SQL fits orders/seats/payments that must agree; NoSQL fits flexible key-value data at volume.
