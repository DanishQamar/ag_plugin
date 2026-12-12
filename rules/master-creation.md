---
trigger: model_decision
description: "Enforces standard backend Search API (searchSetting + notfilter) and frontend ui-grid + sms-advance-search conventions whenever creating or updating a Master CRUD/list module in Yii2 API and AngularJS frontend."
---
# Rule: master-creation
Author: Danish Qamar <danqam@gmail.com>

## Description
Enforces the standard Bouquet-style backend Search API and frontend `ui-grid` + `<sms-advance-search>` pattern for every new or refactored Master CRUD/list module across `/home/danish/repos/api` and `/home/danish/repos/frontend`.

## Context
- **Scope:** Workspace (`/home/danish/repos/api/.agents/rules/master-creation.md`) and Global (`~/.gemini/config/rules/master-creation.md`)
- **Created via skill:** `create-rule`

---

## Guidelines & Constraints

### 1. Backend Search Model (`<Model>Search.php`)
- Every Master REST resource must have `<Model>Search extends <Model>` using `\traits\SearchTrait`.
- Declare `FRM_` and `TO_` range attributes for `id`, `status`, `created_at`, `updated_at`, and any numeric/date filter columns.
- Implement `search($params, $notparams = null, $extra = [])`:
  - Save `$default = $this->attributes;` before loading `$params`.
  - Use `$query->andArrayLike([...])` for string attributes so both wildcard (`%`), exact (`=`), and comma-separated values work without array-to-string errors.
  - Handle `$notparams` (`notfilter[...]`) completely using `andArrayLike([...], true)`, `not in`, and `not between`.
- Implement `public function searchSetting($token = null)` returning field metadata (`data`, `type` in `string` | `integer` | `enum` | `lookup` | `date_range` | `file_string` | `file_lookup`, `label`, `not`, `multi`) so `GET /v1/<resource>/search` powers `<sms-advance-search>`.

### 2. Backend Controller, Routes & Permissions
- Extend `components\controllers\BaseController`, register `v1/<resource>` in `/api/config/urlmanager.php` with `'pluralize' => false`, `GET list`, `GET search`, and `GET {id}/audit`, and add a matching RBAC permission migration per `yii2-permission-migrations.md`.

### 3. Frontend Master List View (`index.html`)
- Never build plain ad-hoc HTML `<table>` grids or custom standalone filter forms for Master list screens.
- Render `<sms-advance-search search-model="<resource>"></sms-advance-search>` inside `<div ng-if="searchDirective.show">` above `<div id="grid1" class="grid" ui-grid="gridOptions" ui-grid-pagination ui-grid-selection ui-grid-auto-Resize ui-grid-resize-columns ui-grid-exporter style="width: 100%; min-height: 500px;"></div>`.

### 4. Frontend List Controller (`*ListController.js`) & Routes (`routes.js`)
- Expand Advanced Search by default:
  `$scope.searchDirective = { show: true, advanceS_URL: "", cancelNotClose: true };`
- Fetch data via `singleservice.getTableDetails($scope, $scope.mainURL + (url || '') + "&page=" + newPage + "&per-page=" + pageSize, "GET", 0, newPage, pageSize)`.
- Configure `gridOptions` with `useExternalPagination: true`, `useExternalFiltering: true`, `enableFiltering: true`, `enableGridMenu: true`, `showGridFooter: true`, and `statusLocalTemplate.html` / `statusFilter.html`.
- In `gridOptions.onRegisterApi`: map every `enableFiltering: true` column 1-to-1 in order to `urlCond` (`singleservice.getBasicSearchArr` + `singleservice.getBasicSearchUrl`) with 750ms `$timeout` debounce, and paginate via `singleservice.getServerSideFilterURL($scope)`.
- Include row-hover action buttons (View, Edit, Delete if applicable, `<view-audit-trail>`) and `gridMenuCustomItems` (`Advanced Search`, `Reload`, `Export VISIBLE DATA as CSV`, `Export ALL DATA as CSV`).
- Add `params: { report_show: true, report_show_all: true, report_download: true, report_name: '<Title>', advance_search_show: true }` on the list state in `app/js/routes.js`.
