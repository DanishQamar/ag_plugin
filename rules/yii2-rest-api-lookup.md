---
trigger: model_decision
description: "Enforces using Yii2 REST view endpoints (v1/<resource>/<id>) for single-record lookups and filter[id]=<id> instead of direct ?id=<id> on /list endpoints."
---

# Rule: yii2-rest-api-lookup
Author: Danish Qamar <danqam@gmail.com>

## Description
Standardizes how frontend controllers and API clients query Yii2 REST resources by ID: use the REST View API for single-record fetches, and use `filter[id]=<id>` (not direct `?id=<id>`) when filtering `/list` endpoints by ID.

## Context
- **Scope:** Workspace (`/home/danish/repos/api/.agents/rules/yii2-rest-api-lookup.md`) and Global (`~/.gemini/config/rules/yii2-rest-api-lookup.md`, covering `api` and `frontend`)
- **Created via skill:** `create-rule`

## Guidelines & Constraints

### 1. Single-Record Lookups → Always Use REST View API (`GET /v1/<resource>/<id>`)
- When fetching a single known record by primary key (e.g., loading an assigned operator, scheme, or account on a View/Edit form), call the REST View endpoint directly instead of `/list`:
  - **Correct:**
    `GET /v1/operator/2225?fields=id,name,code&expand=branch_lbl,distributor_lbl&filter[type]=3`
  - **Avoid:**
    `GET /v1/operator/list?id=2225&fields=id,name,code&expand=branch_lbl,distributor_lbl&filter[type]=3&per-page=10`
- When pre-populating a `ui-select` / dropdown option array from the View API response, wrap the returned object as `[opData]` and assign the model directly to `opData` (checking `opData && opData.id`).

### 2. Filtered List Lookups by ID → Always Use `filter[id]=<id>`, Never Direct `?id=<id>`
- When an array/list response filtered to specific ID(s) is required from a `/list` endpoint, pass `filter[id]=<id>` rather than direct `?id=<id>`:
  - **Correct:**
    `GET /api/index.php/v1/operator/list?filter[id]=2225&fields=id,name,code&expand=branch_lbl,distributor_lbl&filter[type]=3&per-page=10&vr=web1.0`
  - **Forbidden:**
    `GET /api/index.php/v1/operator/list?id=2225&...`
- **Why:** `BaseController::actionList()` translates direct `?id=<id>` into `WHERE (... OR id=<id>) ORDER BY CASE WHEN id=<id> THEN 0 ELSE 1 END ASC, id DESC`, which returns unrelated active rows and forces a full-table MySQL `filesort` that overflows `sort_buffer_size` (`SQLSTATE[HY001] 1038 Out of sort memory`) on wide tables with `JSON`/`TEXT` columns (such as `operator`).

### 3. Minimal Field Projection
- Always pass explicit `fields=...` and only the required `expand=...` relations on both View and `/list` requests to avoid unnecessary payload bloat and eager-load queries.
