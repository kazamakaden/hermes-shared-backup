---
name: sql-databases
description: "Query, model, and migrate SQL databases safely."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [sql, sqlite, postgres, mysql, schema, migrations, indexes, query-tuning]
---

# SQL Databases

Inspect before writing, write before running, and run read-only until you have
proven the query is what you meant. This skill covers SQLite, PostgreSQL, and
MySQL/MariaDB.

## When to Use

- Explore an unfamiliar database or answer a question from its tables.
- Design a schema, add an index, or write a migration.
- A query is slow, returns wrong rows, or locks a table.

## 0. Safety rules (non-negotiable)

1. Start with `SELECT` only. No `UPDATE`/`DELETE`/`DDL` without the user seeing
   the exact statement and the row count it will touch.
2. Always `LIMIT` exploratory queries (50 rows is plenty).
3. Wrap multi-statement writes in a transaction and check the row count before
   `COMMIT`.
4. Run `EXPLAIN` (Postgres: `EXPLAIN ANALYZE`) on anything touching > ~10k rows.
5. Never run migrations against production without a backup or a dry run.
6. Credentials come from env vars; never paste them into a query or a report.

## 1. Connect and inspect

```bash
sqlite3 app.db ".tables"                      # SQLite
sqlite3 app.db ".schema users"
psql "$DATABASE_URL" -c '\dt'                 # Postgres
psql "$DATABASE_URL" -c '\d+ orders'
mysql -u "$USER" -p "$DB" -e 'SHOW TABLES'    # MySQL
```

Portable column census (Postgres):

```sql
SELECT table_name, column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public' ORDER BY table_name, ordinal_position;
```

Also check: primary keys, foreign keys, existing indexes, and row estimates.
An empty table and a missing table look identical to a broken query.

## 2. Write queries in layers

Build up in a scratch file, one layer at a time, checking counts as you go:

```sql
SELECT COUNT(*) FROM orders WHERE created_at >= '2026-01-01';   -- 12,431

SELECT status, COUNT(*) FROM orders
WHERE created_at >= '2026-01-01' GROUP BY status ORDER BY 2 DESC;
```

Only then add joins and aggregates. Each step must reconcile with the previous
count, or you have a fan-out join.

## 3. Joins that don't duplicate rows

- Many-to-one is safe; one-to-many multiplies the left side.
- Before aggregating after a join, check `COUNT(*)` vs `COUNT(DISTINCT id)`.
- Use `LEFT JOIN ... WHERE right.id IS NULL` for anti-joins ("customers with no
  orders"), not `NOT IN` with nullable columns.
- `NOT IN (subquery)` returns nothing when the subquery yields a NULL. Prefer
  `NOT EXISTS`.

## 4. Indexes

Add an index when a filter/sort column is read often and the table is large.

```sql
CREATE INDEX CONCURRENTLY idx_orders_customer_created
  ON orders (customer_id, created_at DESC);   -- Postgres, no write lock
```

- Column order matters: equality columns first, then range/sort.
- A function or cast on the column disables the index (`WHERE lower(email)=...`
  needs an expression index).
- Every index costs write throughput and disk. Drop unused ones.
- Verify with `EXPLAIN`: look for `Seq Scan` where you expected `Index Scan`.

## 5. Migrations

1. Write the up **and** down migration; test both on a copy.
2. Additive first: add nullable column → backfill in batches → set NOT NULL →
   drop old column in a later release. Never rename-and-drop in one step.
3. Backfill in batches (`LIMIT 1000` loops) to avoid long locks.
4. Wrap in a transaction where the engine supports transactional DDL
   (Postgres, SQLite). MySQL does not.
5. Record the migration in the project's tool (Alembic, Flyway, Django, Prisma)
   rather than hand-editing the database.

## 6. Dialect quick reference

| Need | Postgres | SQLite | MySQL |
|---|---|---|---|
| Limit | `LIMIT n OFFSET m` | same | same |
| String concat | `a \|\| b` | `a \|\| b` | `CONCAT(a,b)` |
| Now | `now()` | `datetime('now')` | `NOW()` |
| Upsert | `ON CONFLICT DO UPDATE` | same | `ON DUPLICATE KEY UPDATE` |
| Boolean | `true/false` | `1/0` | `1/0` |
| Case-insensitive | `ILIKE` | `LIKE` (ASCII) | collation-dependent |

## Pitfalls

- `SELECT *` in application code breaks on schema change and hides wide columns.
- `NULL` comparisons need `IS NULL`; `col != 'x'` silently excludes NULLs.
- Integer division truncates: `7/2 = 3` in Postgres/SQLite.
- Timestamps without timezone compare against local time and drift.
- `COUNT(col)` skips NULLs; `COUNT(*)` does not. Know which you want.
- Deleting without a `WHERE` that you have tested on `SELECT COUNT(*)` first.

## Verify

- [ ] Row counts reconcile at every layer of the query
- [ ] `EXPLAIN` uses the index you added
- [ ] Migrations run up and down cleanly on a copy
- [ ] Any write was previewed with a `SELECT` of the same `WHERE` clause
