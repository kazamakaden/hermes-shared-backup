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