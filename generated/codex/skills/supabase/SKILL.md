---
name: "supabase"
description: "Supabase migration safety, local testing workflow, grant requirements, fallback observability, and health endpoint patterns."
---

# Supabase

## Before starting or resetting

Read `.rpi/rules/resource-lifecycle.md` and the project's resource contract. Use its documented one-shot command when available. Before allocation record the local Docker daemon, effective `project_id`, workdir, task owner, disposable scope and authorized finish command. Keep the receipt outside the cleanup path. A worktree can inherit the primary project's ID. If ownership, isolation or disposal authority is uncertain, preserve the stack and obtain a distinct, verified task identity.

Capture exact resource identities at startup. Before destructive steps recheck the daemon, workdir, project ID, mounts, consumers and recovery holds. Never reset shared or protected data. Run the authorized teardown on success, error or interruption and verify disposal. Stopping services alone can leave volumes. Record test and cleanup outcomes separately. Retain the receipt and required workdir with owner and next action until disposal or a verified handoff.

Only on that disposable local stack, follow the project procedure. Check each result before continuing. A reset destroys the local data.

1. Run `supabase start` if required and verify the actual resources and ownership again.
2. Run `supabase db reset --local` to replay migrations. Verify the local endpoint with `supabase status` without logging credentials.
3. Run the project's access tests against the verified endpoint, for example `psql "$LOCAL_DB_URL" -v ON_ERROR_STOP=1 -f tests/access.sql`. Exercise the same cases through the application's real caller with distinct test identities.

Local success leaves remote roles, schema, extensions and data unverified. Keep `supabase db push` out of the local test procedure. Inspect the target first and require separate authorization, including production approval where applicable.

## Distinguish privileges from row policies

For a failed read, check the caller's effective schema and table grants first. If SELECT succeeds but returns no rows, compare the authenticated identity and policy with a known matching row. A connection check or a privileged `postgres` query cannot establish client access.

This private table allows authenticated users to read their own notes. For the complete example, apply the default revocations below **before** creating the table.

```sql
CREATE TABLE public.notes (id uuid PRIMARY KEY, owner_id uuid NOT NULL, body text);
ALTER TABLE public.notes ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.notes FROM anon, authenticated;
GRANT SELECT ON public.notes TO authenticated;
CREATE POLICY notes_read_own ON public.notes FOR SELECT TO authenticated
  USING ((SELECT auth.uid()) = owner_id);
```

Seed notes for two owners. Assert each result independently, including which rows crossed the application boundary.

- Anonymous SELECT fails for lack of privilege. An empty successful response would miss that defect.
- The authenticated owner sees only their own row. Another authenticated user with no notes has the same SELECT grant and sees none. The owner cannot update a note.
- A service role with an explicit SELECT grant and RLS bypass sees both rows. Keep this credential server-side.

Preserve deliberate public-read grants and policies without broadening private access. When writes are required, test grants and row policies separately, including `WITH CHECK` for inserts and updates. See [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security).

## Default privileges

Inspect inherited and existing grants plus global and per-schema defaults for the actual migration owner. A schema revoke cannot undo a global grant. For this fixture the creating role is `postgres`.

```sql
ALTER DEFAULT PRIVILEGES FOR ROLE postgres
  REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  REVOKE ALL ON TABLES FROM anon, authenticated;
```

These changes affect only future objects created by that role. Create a second private table without explicit grants. Verify both `anon` and `authenticated` lack SELECT. Reserve public defaults for deliberately public objects in a dedicated scope. See [PostgreSQL default privileges](https://www.postgresql.org/docs/current/sql-alterdefaultprivileges.html).

## Fallback and health

If a query fails, use a default only where safe. Log `[TABLE_FALLBACK]` at ERROR without credentials or row data. Mark health `degraded` and alert. Probe the actual primary table with the application's role, for example `await supabase.from('posts').select('id').limit(1)`. Check thrown failures and returned `error`. If the caller must see a known row, verify it. Prove the fallback activates on denial and clears after access returns. Keep sensitive details out of health responses.
