# CODER(samba) <-> SEARCHER transcript — node-sqlite2
- 2026-11-16 05:36

## R1 CODER ขอค้น (1.0s, 767/388 tok)
```json
["node:sqlite open database example", "node:sqlite prepare run all usage", "sqlite sum column query node"]
```

## R2 SEARCHER (3.08s, 37 URLs)
queries: ['node:sqlite open database example', 'node:sqlite prepare run all usage', 'sqlite sum column query node']
[web_search_exa] Title: SQLite | Node.js v26.13.1 Documentation
URL: https://nodejs.org/api/sqlite.html
Published: N/A
Author: N/A
Highlights:
The `node:sqlite` module facilitates working with SQLite databases. To access it:

`import sqlite from 'node:sqlite';
``const sqlite = require('node:sqlite');
`

This module is only available under the `node:` scheme. SQL trace events can be observed via the `diagnostics_channel` module. See `'sqlite.db.query'` for details.

The following example shows the basic usage of the `node:sqlite` module to open an in-memory database, write data to the database, and then read the data back.

`import { Database } from 'node:sqlite';
const database = new Database(':memory:');

// Execute SQL statements from strings.
database.exec(`
 CREATE TABLE data(
 key INTEGER PRIMARY KEY,
 value TEXT
 ) STRICT
`);
// Create a prepared statement to insert data into the database.
const insert = database.prepare('INSERT INTO data (key, value) VALUES (?, ?)');
// Execute the prepared statement with bound values.
insert.run(1, 'hello');
insert.run(2, 'world');
// Finalize the prepared statement once it is no longer needed.
insert.close();
// Create a prepared statement…

## R3 CODER ส่งงาน (1.5s, 2320/607 tok)
```
import { Database } from 'node:sqlite';

const db = new Database(':memory:');

// Create table
db.exec(`
  CREATE TABLE items (
    id INTEGER,
    name TEXT,
    qty INTEGER
  )
`);

// Insert rows
const insert = db.prepare('INSERT INTO items (id, name, qty) VALUES (?, ?, ?)');
insert.run(1, 'Apple', 10);
insert.run(2, 'Banana', 20);
insert.run(3, 'Cherry', 30);
insert.close();

// Query total rows and sum of qty
const query = db.prepare('SELECT COUNT(*) AS rows, SUM(qty) AS total FROM items');
const result = query.all()[0];
query.close();

console.log(JSON.stringify({ rows: result.rows, total: result.total }));
```

## สรุป
- รอบ: 3 · MCP: exa+parallel · URLs: 37 · เวลารวม: 5.6s
- token: เข้า 3087 / ออก 995 · ต้นทุน ~$0.0013