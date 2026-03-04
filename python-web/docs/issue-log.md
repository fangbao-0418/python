# Issue Log

## 1. RabbitMQ Connection Refused
- Symptom: `aiormq.exceptions.AMQPConnectionError: [Errno 61] Connection refused`
- Root cause: RabbitMQ was not listening on the configured AMQP port (35673).
- Fix:
  - Start RabbitMQ and ensure port mapping is correct.
  - Docker option:
    ```bash
    docker compose up -d
    ```
  - Verify `.env` has `RABBITMQ_PORT=35673`.

## 2. /export/status ResponseValidationError
- Symptom: `fastapi.exceptions.ResponseValidationError` on `message` field.
- Root cause: Return type annotation was too narrow; `message` can be `None`.
- Fix: Loosen return type to `dict` or allow `None` in the schema.

## 3. CORS Errors in Browser
- Symptom: `Ensure CORS response header values are valid`.
- Root cause:
  - `allow_origins=["*"]` used with `allow_credentials=True`, which is invalid.
  - Response wrapper recreated JSON responses and dropped CORS headers.
- Fix:
  - Set `allow_credentials=False` when using `*`.
  - Preserve original response headers when wrapping responses.

## 4. Response Content Longer Than Content-Length
- Symptom: `RuntimeError: Response content longer than Content-Length`.
- Root cause: Response wrapper reused the old `content-length` header after wrapping.
- Fix: Remove `content-length` from headers when returning the wrapped response so the framework recalculates it.

## 5. Export File Never Available
- Symptom: `/export/status` returns `ready=false`, no `xlsx` file on disk.
- Root cause: Export worker not running or RabbitMQ messages not consumed.
- Fix:
  - Start worker:
    ```bash
    python -m app.worker.export_worker
    ```
  - Confirm RabbitMQ is running and the queue receives messages.

## 6. ResponseValidationError Due to NULL Fields
- Symptom: Response validation fails because DB fields are NULL (e.g., `birthday_time`, `interest`).
- Root cause: Pydantic schema required non-null values, but DB had NULLs.
- Fix: Make schema fields optional or clean data and enforce NOT NULL at DB level.

## Common Checks

- CORS preflight check:
  ```bash
  curl -i -X OPTIONS http://localhost:8000/export/base_info \
    -H "Origin: http://localhost:3000" \
    -H "Access-Control-Request-Method: POST"
  ```

- Service startup:
  ```bash
  uvicorn main:app --reload
  python -m app.worker.export_worker
  ```
