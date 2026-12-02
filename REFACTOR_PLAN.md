# Monolith to Three-Service Refactor Plan (`recipe-box-api`)

## 1. Domain & Data Decomposition
- **`users_service` (`:5001`)**: Owns `users.db` (`users` table), password hashing (`werkzeug.security`), rate-limited `/register` and `/login`, JWT issuance (`HS256`), `/me`, and `/slow` latency test route.
- **`recipes_service` (`:5002`)**: Owns `recipes.db` (`recipes` table) and `SimpleCache`. Stores `owner_id` as an unjoined integer scalar—zero foreign keys or ORM joins to `users`. Enforces dual authentication (`X-Internal-Service-Token` + user JWT), `is_public` visibility, owner/admin authorization on `PUT`/`DELETE`, and write-through cache invalidation.
- **`gateway` (`:5000`)**: Stateless public ingress. Proxies auth and CRUD routes, fans out `/me` concurrently to `users_service` (200ms budget) and `recipes_service` (400ms budget) via `asyncio.gather` + `asyncio.wait_for`, and degrades gracefully (`full` -> `partial` -> `none`).

## 2. Security Hardening (BE104 + BE105)
- Passwords hashed with salted PBKDF2/scrypt via `generate_password_hash`; hashes never returned in JSON.
- Internal service-to-service trust verified with constant-time `hmac.compare_digest` on `X-Internal-Service-Token`.
- Explicit HTTP status semantics: `400` validation, `401` missing/invalid credentials or token, `403` wrong internal token or non-owner/non-admin mutation, `404` missing resource, `409` duplicate email, `503` downstream failure.
