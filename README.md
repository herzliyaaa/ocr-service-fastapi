# OCR Service Backend

FastAPI backend for OCR scanning and MongoDB-backed management of transactions, payees, assignments, scans, and password utilities.

## Quick Start

### 1. Create and activate the virtual environment

If the `.venv` folder already exists, just activate it. On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Git Bash or WSL:

```bash
source .venv/bin/activate
```

If you need to create it first:

```bash
python -m venv .venv
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure `.env`

Make sure your `.env` has the MongoDB connection values the app reads:

```env
MONGO_URI=mongodb://test:test123@localhost:27017/testdb?authSource=test
DATABASE=ocr_service
MASTER_PASSWORD=test123
```

If you use a different MongoDB host, update `MONGO_URI` accordingly.

### 4. Start the API in reload mode

```bash
uvicorn app.main:app --reload
```

If you want more verbose logs while debugging, use:

```bash
uvicorn app.main:app --reload --log-level debug
```

Open Swagger here:

```text
http://127.0.0.1:8000/docs
```

## Production Deployment With Docker

This repo includes a production-oriented Docker setup with:

- `Dockerfile` for the FastAPI app image
- `docker-compose.prod.yml` for API + MongoDB orchestration
- `.env.prod.example` as the production environment template
- `.dockerignore` for smaller and safer image builds

### 1. Create production env file

Copy the example and edit secrets:

```bash
cp .env.prod.example .env.prod
```

Set strong values for:

- `MONGO_INITDB_ROOT_PASSWORD`
- `SECRET_KEY`
- `MASTER_PASSWORD`

If this server is mainly for viewing and transaction management, keep OCR disabled:

- `OCR_ENABLED=false`

That skips registering the OCR endpoint at startup, which avoids loading the PaddleOCR stack on a small 1 GB RAM server.

### 2. Build and run in detached mode

```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
```

### 3. Check status and logs

```bash
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs -f api
```

### 4. Access API

- API root: `http://<server-ip>:8000`
- Swagger: `http://<server-ip>:8000/docs`
- Health: `http://<server-ip>:8000/health`

### 5. Stop services

```bash
docker compose -f docker-compose.prod.yml down
```

To stop and remove volumes too (deletes Mongo data):

```bash
docker compose -f docker-compose.prod.yml down -v
```

## Structure

- `app/main.py` - FastAPI app factory and router registration
- `app/core/` - configuration, database connection, and security helpers
- `app/routers/` - API endpoints
- `app/services/` - business logic and MongoDB-backed data access
- `app/models/` - data models
- `app/schemas/` - Pydantic request and response schemas
- `app/utils/` - OCR parsing helpers
- `uploads/` - upload target directory for incoming files

## Endpoints

### OCR

- `POST /ocr` - upload an image and return parsed OCR output

### Scans

- `GET /scans` - list saved scans
- `GET /scans/{scan_id}` - fetch one saved scan
- `GET /scans/{scan_id}/summary` - see bill total, transaction total, remaining balance, and totals by assignee
- `POST /scans/save` - save the OCR response and create transactions from it

### Guests

- Legacy only: `GET /guests/{guest_name}/summary` - older guest-summary route; prefer `/transactions/summary`

### Transactions

- `GET /transactions` - list transactions, filterable by `assignee` and `billName`
- `GET /transactions/summary` - get totals and assigned transactions for one assignee and bill name
- `POST /transactions` - create a transaction with optional `assignee`, `payeeId`, `payeeName`, `category`, and bill metadata
- `assignee` is optional on transactions and can be used to group totals by guest or person
- `payeeId` is the payee record to link, and `payeeName` is a convenience label for display
- `GET /transactions/{transaction_id}` - fetch one transaction by MongoDB ObjectId string
- `PUT /transactions/{transaction_id}` - update a transaction by MongoDB ObjectId string
- `DELETE /transactions/{transaction_id}` - delete a transaction by MongoDB ObjectId string

### Payees

- `GET /payees` - list payees
- `GET /payees/options` - list payees in dropdown form with `label`, `value`, and `color`
- `POST /payees` - create a payee with an optional hex color like `#FFAA00`
- `GET /payees/{payee_id}` - fetch one payee by MongoDB ObjectId string
- `PUT /payees/{payee_id}` - update a payee by MongoDB ObjectId string
- `DELETE /payees/{payee_id}` - delete a payee by MongoDB ObjectId string

Suggested colors for quick visual grouping: `#4E79A7`, `#F28E2B`, `#E15759`, `#76B7B2`, `#59A14F`, `#EDC948`, `#B07AA1`, `#FF9DA7`, `#9C755F`, `#BAB0AC`.

### Assignments

- `GET /assignments` - list assignments
- `POST /assignments` - create an assignment
- `GET /assignments/{assignment_id}` - fetch one assignment by MongoDB ObjectId string
- `PUT /assignments/{assignment_id}` - update an assignment by MongoDB ObjectId string
- `DELETE /assignments/{assignment_id}` - delete an assignment by MongoDB ObjectId string
- `POST /assignments/transactions` - assign one payee to multiple selected transactions at once
- request body: `{ "payeeId": "...", "transactionIds": ["...", "..."], "payeeName": "..." }`

### Bills

- `GET /bills` - list bills generated from scans or created manually
- `POST /bills` - create or upsert a bill manually
- `GET /bills/{bill_id}` - fetch one bill
- `POST /bills/{bill_id}/transactions` - attach one or more existing transactions to a bill manually
- request body: `{ "transactionIds": ["...", "..."] }`

### Password

- `POST /password/hash` - hash a password
- `POST /password/verify` - verify a plain password against a hash
- `POST /password/token` - generate a simple access token

## Pages To Build

### 1. OCR Upload And Review Page

Use this page when you want to upload a bill image and inspect the OCR result before saving anything.

Use these endpoints:

- `POST /ocr` - extract the raw and parsed OCR result
- `POST /scans/save` - save the OCR result and create transactions from the parsed items
- `GET /scans/{scan_id}/summary` - confirm totals after saving

What this page should show:

- bill name
- bill amount
- due date
- transaction range
- BNPL items
- installment items
- preview of totals before saving

### 2. Guest Bill Dashboard Page

This is the page you described for the guest. It should show all items assigned to that guest for a specific bill, plus how much the guest needs to pay.

Use this endpoint first:

- `GET /scans/{scan_id}/summary` - returns the bill total, transaction total, remaining balance, all transactions from that scan, and totals by assignee

What this page should show:

- bill title
- bill amount
- total assigned to the guest
- remaining balance
- assigned transactions only
- assignee totals if there are multiple guests

Recommended page behavior:

- get the summary for one scan
- filter `transactions` on the frontend by the selected guest name in `assignee`
- filter by `billName` too so the page only shows one bill/month
- display only that guest's items in the bill view
- show the guest's total from the summary endpoint response
- use `GET /transactions?assignee=Guest Name&billName=Jun 2026 Bill Details` for the filtered list
- use `GET /transactions/summary?assignee=Guest Name&billName=Jun 2026 Bill Details` for the bill totals view

### 3. Guest History Page

Use this page if you want the guest to see all bills they were assigned to over time.

Current endpoints you can use:

- `GET /scans` - list saved scans
- `GET /scans/{scan_id}/summary` - load each bill summary
- `GET /transactions?assignee=Guest Name&billName=Jun 2026 Bill Details` - filter all transactions for one assignee and one bill
- `GET /transactions/summary?assignee=Guest Name&billName=Jun 2026 Bill Details` - load totals and the transaction list in one call

### 4. Transaction Detail Page

Use this page for showing one item in more detail.

Use these endpoints:

- `GET /transactions/{transaction_id}` - load one transaction
- `PUT /transactions/{transaction_id}` - update the transaction
- `DELETE /transactions/{transaction_id}` - remove the transaction

### 5. Payee Management Page

Use this page if you want to manage payee labels and colors.

Use these endpoints:

- `GET /payees` - list payees
- `GET /payees/options` - populate the dropdown in the transaction form
- `POST /payees` - create a payee with an optional color
- `PUT /payees/{payee_id}` - update a payee
- `DELETE /payees/{payee_id}` - delete a payee

Sample dropdown response:

```json
[
	{
		"label": "Shopee",
		"value": "66a1f0f0f0f0f0f0f0f0f0f1",
		"color": "#FF9DA7"
	},
	{
		"label": "Lazada",
		"value": "66a1f0f0f0f0f0f0f0f0f0f2",
		"color": "#4E79A7"
	}
]
```

### 6. Assignment Setup Page

Use this page if you want to assign different guests to different items.

Use these endpoints:

- `GET /assignments` - list assignments
- `POST /assignments` - create an assignment
- `PUT /assignments/{assignment_id}` - update an assignment
- `DELETE /assignments/{assignment_id}` - delete an assignment


## Notes

- The transaction, payee, and assignment endpoints persist to MongoDB.
- The OCR save flow stores the full OCR payload in `scans` and creates one transaction per BNPL or Installment item.
- Transactions can store optional bill metadata like `billName`, `billAmount`, `dueDate`, and `transactionRange`.
- Transactions can also store `payeeId` and `payeeName` to link each item to a payee record.
- Payees automatically get a stable fallback color if you do not provide one.
- Scans can now show a summary total per assignee, plus overall bill total and remaining balance.
- The best endpoint for the guest bill page is `GET /scans/{scan_id}/summary`.
- Transactions can now be filtered server-side by assignee and bill name with `GET /transactions?assignee=...&billName=...`.
- The best endpoint for the bill dashboard is `GET /transactions/summary?assignee=...&billName=...`.
- If MongoDB is not running, the app will fail on startup when it tries to initialize the database connection.