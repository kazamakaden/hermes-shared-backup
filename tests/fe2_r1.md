```html
<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>จัดการงาน</title>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    overflow-x: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Sarabun", "Tahoma", sans-serif;
    background: #f2f4f8;
    color: #1f2937;
  }
  .container {
    max-width: 720px;
    margin: 0 auto;
    padding: 16px;
    width: 100%;
  }
  h1 {
    font-size: 1.4rem;
    margin: 4px 0 16px;
    color: #111827;
  }
  .summary {
    display: flex;
    gap: 10px;
    margin-bottom: 16px;
    flex-wrap: wrap;
  }
  .summary-card {
    flex: 1 1 140px;
    background: #fff;
    border-radius: 10px;
    padding: 12px 14px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    min-width: 0;
  }
  .summary-card .label {
    font-size: 0.8rem;
    color: #6b7280;
    margin-bottom: 4px;
  }
  .summary-card .value {
    font-size: 1.5rem;
    font-weight: 700;
    color: #1d4ed8;
  }
  .summary-card.high .value {
    color: #c0392b;
  }
  form {
    background: #fff;
    border-radius: 10px;
    padding: 14px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    margin-bottom: 16px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  form input[type="text"] {
    flex: 1 1 180px;
    min-width: 0;
    padding: 10px 12px;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    font-size: 1rem;
    font-family: inherit;
  }
  form input[type="text"]:focus {
    outline: none;
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37,99,235,0.15);
  }
  form select {
    flex: 1 1 130px;
    min-width: 0;
    padding: 10px 12px;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    font-size: 1rem;
    font-family: inherit;
    background: #fff;
  }
  form button {
    flex: 1 1 100px;
    padding: 10px 16px;
    background: #2563eb;
    color: #fff;
    border: none;
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    font-family: inherit;
  }
  form button:hover { background: #1d4ed8; }
  .toolbar {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 10px;
  }
  .btn-clear {
    padding: 8px 16px;
    background: #ef4444;
    color: #fff;
    border: none;
    border-radius: 8px;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
    font-family: inherit;
  }
  .btn-clear:hover { background: #dc2626; }
  .table-wrap {
    background: #fff;
    border-radius: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    overflow: hidden;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
  }
  th, td {
    padding: 10px 8px;
    text-align: left;
    font-size: 0.9rem;
    word-wrap: break-word;
    overflow-wrap: break-word;
  }
  th {
    background: #f9fafb;
    color: #374151;
    font-weight: 600;
    font-size: 0.8rem;
  }
  th:last-child, td:last-child {
    text-align: center;
    width: 64px;
  }
  th:nth-child(2), td:nth-child(2) {
    width: 92px;
  }
  tbody tr { border-top: 1px solid #e5e7eb; }
  tbody tr:hover { background: #f9fafb; }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    white-space: nowrap;
  }
  .badge.high { background: #fee2e2; color: #b91c1c; }
  .badge.medium { background: #fef3c7; color: #92400e; }
  .badge.low { background: #dcfce7; color: #166534; }
  .btn-del {
    padding: 6px 10px;
    background: #fff;
    color: #dc2626;
    border: 1px solid #fca5a5;
    border-radius: 6px;
    font-size: 0.8rem;
    cursor: pointer;
    font-family: inherit;
  }
  .btn-del:hover { background: #fef2f2; }
  .empty {
    padding: 24px 12px;
    text-align: center;
    color: #9ca3af;
    font-size: 0.9rem;
  }
  @media (max-width: 420px) {
    .container { padding: 12px; }
    th, td { padding: 8px 6px; font-size: 0.82rem; }
    th:last-child, td:last-child { width: 56px; }
    th:nth-child(2), td:nth-child(2) { width: 78px; }
    .btn-del { padding: 5px 8px; font-size: 0.75rem; }
    form { padding: 10px; }
  }
</style>
</head>
<body>
<div class="container">
  <h1>จัดการงาน</h1>

  <div class="summary">
    <div class="summary-card">
      <div class="label">งานทั้งหมด</div>
      <div class="value" id="totalCount">0</div>
    </div>
    <div class="summary-card high">
      <div class="label">งานสำคัญสูง</div>
      <div class="value" id="highCount">0</div>
    </div>
  </div>

  <form id="taskForm">
    <input type="text" id="taskName" placeholder="ชื่องาน" required>
    <select id="taskPriority">
      <option value="low">ความสำคัญต่ำ</option>
      <option value="medium" selected>ความสำคัญปานกลาง</option>
      <option value="high">ความสำคัญสูง</option>
    </select>
    <button type="submit">เพิ่ม</button>
  </form>

  <div class="toolbar">
    <button id="clearBtn" class="btn-clear" type="button">ล้างทั้งหมด</button>
  </div>

  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>ชื่องาน</th>
          <th>ความสำคัญ</th>
          <th>ลบ</th>
        </tr>
      </thead>
      <tbody id="taskBody"></tbody>
    </table>
    <div id="emptyMsg" class="empty">ยังไม่มีงาน</div>
  </div>
</div>

<script>
(function () {
  var tasks = [];
  var form = document.getElementById('taskForm');
  var nameInput = document.getElementById('taskName');
  var prioritySelect = document.getElementById('taskPriority');
  var tbody = document.getElementById('taskBody');
  var totalEl = document.getElementById('totalCount');
  var highEl = document.getElementById('highCount');
  var emptyMsg = document.getElementById('emptyMsg');
  var clearBtn = document.getElementById('clearBtn');

  var labels = {
    low: 'ต่ำ',
    medium: 'ปานกลาง',
    high: 'สูง'
  };

  function render() {
    tbody.innerHTML = '';
    if (tasks.length === 0) {
      emptyMsg.style.display = 'block';
    } else {
      emptyMsg.style.display = 'none';
    }
    tasks.forEach(function (task) {
      var tr = document.createElement('tr');

      var tdName = document.createElement('td');
      tdName.textContent = task.name;

      var tdPri = document.createElement('td');
      var span = document.createElement('span');
      span.className = 'badge ' + task.priority;
      span.textContent = labels[task.priority];
      tdPri.appendChild(span);

      var tdDel = document.createElement('td');
      var btn = document.createElement('button');
      btn.className = 'btn-del';
      btn.type = 'button';
      btn.textContent = 'ลบ';
      btn.addEventListener('click', function () {
        tasks = tasks.filter(function (t) { return t.id !== task.id; });
        render();
      });
      tdDel.appendChild(btn);

      tr.appendChild(tdName);
      tr.appendChild(tdPri);
      tr.appendChild(tdDel);
      tbody.appendChild(tr);
    });

    totalEl.textContent = tasks.length;
    var highCount = tasks.filter(function (t) { return t.priority === 'high'; }).length;
    highEl.textContent = highCount;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = nameInput.value.trim();
    if (!name) return;
    tasks.push({
      id: Date.now() + Math.random(),
      name: name,
      priority: prioritySelect.value
    });
    nameInput.value = '';
    prioritySelect.value = 'medium';
    nameInput.focus();
    render();
  });

  clearBtn.addEventListener('click', function () {
    if (tasks.length === 0) {
      alert('ไม่มีงานให้ล้าง');
      return;
    }
    if (confirm('ต้องการล้างงานทั้งหมดหรือไม่?')) {
      tasks = [];
      render();
    }
  });

  render();
})();
</script>
</body>
</html>
```