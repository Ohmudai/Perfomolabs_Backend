# TODO - Tenant scoping (tenant_id) across APIs

## Step 1
- Inspect `apps/client_user/api/fabric/cutting.py` for all DB usage and identify missing `tenant_id` filters in ORM and raw SQL.

## Step 2
- Update `apps/client_user/api/fabric/cutting.py`:
  - Add `tenant_id, error = self.get_user_tenat_id(request)` at start of every API method that uses DB.
  - Add `tenant_id` filters to ORM queries.
  - Add `tenant_id` conditions to raw SQL / RawQueryService calls.

## Step 3
- Run search across `apps/client_user/api` for patterns of DB calls without `tenant_id` (e.g., cursor.execute without tenant_id, RawQueryService.fetch_all without passing tenant_id, ORM .objects.* without tenant_id).

## Step 4
- Apply fixes file-by-file for any remaining APIs that violate tenant scoping.

## Step 5
- Run a quick sanity check:
  - execute any unit tests if present
  - or start server / run minimal checks.

