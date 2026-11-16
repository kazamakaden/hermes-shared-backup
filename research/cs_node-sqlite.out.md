```mjs
ORDER: Write SQLite script
TO: Node.js
JOB: Create table, insert rows, query sum
DONE: Output JSON
FORMAT: .mjs file
REPORT: 

import { open } from 'node:sqlite';

async function main() {
  const db = await open(':memory:');

  await db.exec('CREATE TABLE items (id INTEGER, name TEXT, qty INTEGER)');

  const stmt = await db.prepare('INSERT INTO items (id, name, qty) VALUES (?, ?, ?)');
  await stmt.run(1, 'Item A', 10);
  await stmt.run(2, 'Item B', 20);
  await stmt.run(3, 'Item C', 30);
  await stmt.finalize();

  const { rows } = await db.prepare('SELECT COUNT(*) AS rows FROM items').get();
  const { total } = await db.prepare('SELECT SUM(qty) AS total FROM items').get();

  console.log(JSON.stringify({ rows, total }));

  await db.close();
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
```