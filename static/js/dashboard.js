(function () {
  var page = document.querySelector('.dashboard-page');
  var sessionDate = page ? page.dataset.sessionDate : '';
  var selectedPending = null;
  var toastTimer = null;

  document.getElementById('btn-cancel-assign').addEventListener('click', deselectPending);

  document.addEventListener('click', function (e) {
    var item = e.target.closest('.pending-item');
    if (item) {
      if (item === selectedPending) {
        deselectPending();
      } else {
        selectPending(item);
      }
      return;
    }

    var cell = e.target.closest('td.slot-empty');
    if (cell && selectedPending) {
      if (!cell.classList.contains('slot-disabled')) {
        doAssign(cell);
      }
      return;
    }

    var btn = e.target.closest('.btn-unassign');
    if (btn) {
      e.stopPropagation();
      doUnassign(btn);
      return;
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    var item = e.target.closest('.pending-item');
    if (!item) return;
    e.preventDefault();
    if (item === selectedPending) {
      deselectPending();
    } else {
      selectPending(item);
    }
  });

  function selectPending(item) {
    if (selectedPending) {
      selectedPending.classList.remove('pending-selected');
    }
    selectedPending = item;
    item.classList.add('pending-selected');
    updateAssignBar();
    updateCellStates();
  }

  function deselectPending() {
    if (selectedPending) {
      selectedPending.classList.remove('pending-selected');
      selectedPending = null;
    }
    document.getElementById('assign-bar').classList.add('hidden');
    clearCellStates();
  }

  function updateAssignBar() {
    var name = selectedPending.dataset.name;
    var topic = cap(selectedPending.dataset.topic);
    var preferred = selectedPending.dataset.preferred;
    var text = name + ' \u00b7 ' + topic;
    if (preferred && preferred !== 'No preference') {
      text += ' \u00b7 prefers ' + preferred;
    }
    document.getElementById('assign-bar-text').textContent = text;
    document.getElementById('assign-bar').classList.remove('hidden');
  }

  function updateCellStates() {
    clearCellStates();
    if (!selectedPending) return;
    var topic = selectedPending.dataset.topic;
    document.querySelectorAll('td.slot-empty').forEach(function (cell) {
      var lawyerTopics = cell.dataset.lawyerTopics.split(',').map(function (t) { return t.trim(); });
      if (lawyerTopics.indexOf(topic) === -1) {
        cell.classList.add('slot-disabled');
        cell.title = cell.dataset.lawyerName + ' covers ' + lawyerTopics.join(' and ');
      }
    });
  }

  function clearCellStates() {
    document.querySelectorAll('td.slot-empty').forEach(function (cell) {
      cell.classList.remove('slot-disabled');
      cell.title = '';
    });
  }

  function doAssign(cell) {
    var slotTime = cell.dataset.slot;
    var lawyerId = parseInt(cell.dataset.lawyerId, 10);
    var lawyerName = cell.dataset.lawyerName;
    var refCode = selectedPending.dataset.ref;

    fetch('/assign', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        ref_code: refCode,
        lawyer_id: lawyerId,
        slot_time: slotTime,
        session_date: sessionDate
      })
    })
      .then(function (r) { return r.json(); })
      .then(function (result) {
        if (result.ok) {
          var pendingItem = selectedPending;
          deselectPending();
          setAssigned(cell, result.cell);
          pendingItem.remove();
          updatePendingCount();
          showToast('Assigned to ' + lawyerName + ', ' + slotTime);
        } else if (result.reason === 'taken') {
          showToast('That slot was just taken \u2013 please choose another');
          window.location.reload();
        } else if (result.reason === 'topic') {
          showToast('Topic does not match this lawyer');
        } else {
          showToast('Could not assign \u2013 please try again');
        }
      })
      .catch(function () {
        showToast('Network error \u2013 please try again');
      });
  }

  function setAssigned(cell, data) {
    cell.className = 'slot-assigned';
    cell.dataset.appointmentId = data.appointment_id;
    cell.title = '';
    cell.innerHTML =
      '<span class="slot-name">' + esc(data.given_name) + '</span>' +
      '<span class="slot-topic">' + esc(cap(data.topic)) + '</span>' +
      '<button class="btn-unassign" type="button" data-appointment-id="' + data.appointment_id + '">Unassign</button>';
  }

  function doUnassign(btn) {
    var appointmentId = parseInt(btn.dataset.appointmentId, 10);

    fetch('/unassign', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ appointment_id: appointmentId })
    })
      .then(function (r) { return r.json(); })
      .then(function (result) {
        if (result.ok) {
          var cell = btn.closest('td');
          setEmpty(cell);
          addPendingItem(result.pending);
          updatePendingCount();
        } else {
          showToast('Could not unassign \u2013 please reload');
        }
      })
      .catch(function () {
        showToast('Network error \u2013 please try again');
      });
  }

  function setEmpty(cell) {
    cell.className = 'slot-empty';
    cell.removeAttribute('data-appointment-id');
    cell.title = '';
    cell.innerHTML = '';
  }

  function addPendingItem(pending) {
    var panel = document.querySelector('.pending-panel');
    var emptyMsg = panel.querySelector('.pending-empty');
    if (emptyMsg) emptyMsg.remove();

    var div = document.createElement('div');
    div.className = 'pending-item';
    div.setAttribute('role', 'button');
    div.setAttribute('tabindex', '0');
    div.dataset.ref = pending.ref_code;
    div.dataset.topic = pending.topic;
    div.dataset.name = pending.given_name;
    div.dataset.preferred = pending.preferred_date_label || '';
    div.innerHTML =
      '<span class="pending-name">' + esc(pending.given_name) + '</span>' +
      '<span class="pending-meta">' + esc(cap(pending.topic)) + '</span>' +
      '<span class="pending-meta">' + esc(pending.preferred_date_label || 'No preference') + '</span>' +
      '<span class="pending-ref">' + esc(pending.ref_code) + '</span>';
    panel.appendChild(div);
  }

  function updatePendingCount() {
    var items = document.querySelectorAll('.pending-item').length;
    var heading = document.querySelector('.pending-panel h2');
    var countEl = document.querySelector('.pending-panel .pending-count');
    var panel = document.querySelector('.pending-panel');

    if (items === 0) {
      if (countEl) countEl.remove();
      if (!panel.querySelector('.pending-empty')) {
        var p = document.createElement('p');
        p.className = 'pending-empty';
        p.textContent = 'No pending requests.';
        panel.appendChild(p);
      }
    } else {
      if (panel.querySelector('.pending-empty')) {
        panel.querySelector('.pending-empty').remove();
      }
      if (countEl) {
        countEl.textContent = '(' + items + ')';
      } else {
        var span = document.createElement('span');
        span.className = 'pending-count';
        span.textContent = '(' + items + ')';
        heading.appendChild(document.createTextNode('\u00a0'));
        heading.appendChild(span);
      }
    }
  }

  function showToast(msg) {
    var toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.classList.add('visible');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toast.classList.remove('visible');
    }, 3000);
  }

  function cap(s) {
    if (!s) return s;
    return s.charAt(0).toUpperCase() + s.slice(1);
  }

  function esc(s) {
    if (s == null) return '';
    return String(s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }
})();
