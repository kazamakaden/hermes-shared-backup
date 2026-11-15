```html
<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>จัดการงาน</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    font-family: "Sarabun", "Noto Sans Thai", "Leelawadee UI", system-ui, -apple-system, "Segoe UI", sans-serif;
    background: #eef2f7;
    color: #0f172a;
    line-height: 1.5;
    -webkit-text-size-adjust: 100%;
  }
  .wrap {
    max-width: 780px;
    margin: 0 auto;
    padding: 16px 14px 32px;
  }
  h1 {
    font-size: 20px;
    margin: 0 0 4px;
    letter-spacing: -0.01em;
  }
  .subtitle {
    font-size: 13px;
    color: #64748b;
    margin: 0 0 14px;
  }

  /* ---------- สรุป ---------- */
  .summary {
    display: flex;
    gap: 10px;
    margin-bottom: 14px;
  }
  .card {
    flex: 1 1 0;
    min-width: 0;
    background: #fff;
    border-radius: 10px;
    padding: 10px 12px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, .08);
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .card-label {
    font-size: 12px;
    color: #64748b;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .card-value {
    font-size: 22px;
    font-weight: 700;
    line-height: 1.2;
  }
  .card-high .card-value { color: #dc2626; }

  /* ---------- ฟอร์ม ---------- */
  .panel {
    background: #fff;
    border-radius: 10px;
    padding: 12px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, .08);
    margin-bottom: 14px;
  }
  .task-form {
    display: grid;
    grid-template-columns: 1fr;
    gap: 10px;
  }
  .field {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
  }
  .field label {
    font-size: 12px;
    font-weight: 600;
    color: #475569;
  }
  input[type="text"], select {
    width: 100%;
    min-width: 0;
    padding: 9px 10px;
    font-family: inherit;
    font-size: 14px;
    color: #0f172a;
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    outline: none;
  }
  input[type="text"]:focus, select:focus {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, .15);
  }
  .btn {
    font-family: inherit;
    cursor: pointer;
    border-radius: 8px;
    font-weight: 600;
    border: 0;
  }
  .btn-add {
    background: #2563eb;
    color: #fff;
    font-size: 14px;
    padding: 10px 16px;
    width: 100%;
  }
  .btn-add:hover { background: #1d4ed8; }

  /* ---------- ตาราง ---------- */
  .table-panel { padding: 0; overflow: hidden; }
  table {
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
  }
  thead th {
    background: #f8fafc;
    color: #475569;
    font-size: 12px;
    font-weight: 600;
    text-align: left;
    padding: 9px 8px;
    border-bottom: 1px solid #e2e8f0;
    white-space: nowrap;
  }
  tbody td {
    padding: 9px 8px;
    font-size: 13px;
    vertical-align: middle;
    border-bottom: 1px solid #f1f5f9;
    overflow