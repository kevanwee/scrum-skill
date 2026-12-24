document.addEventListener('DOMContentLoaded', function () {
  var topicSelect = document.getElementById('topic');
  var slotList = document.getElementById('slot-list');
  var descTextarea = document.getElementById('description');
  var descCount = document.getElementById('desc-count');

  function updateDescCount() {
    var remaining = 200 - descTextarea.value.length;
    descCount.textContent = remaining + ' character' + (remaining === 1 ? '' : 's') + ' remaining';
  }

  if (descTextarea && descCount) {
    updateDescCount();
    descTextarea.addEventListener('input', updateDescCount);
  }

  function renderSlots(data) {
    if (!slotList) return;

    var html = '';

    if (data.dates && data.dates.length) {
      html += '<fieldset class="slot-fieldset">';
      html += '<legend class="field-label">Choose an available slot</legend>';

      data.dates.forEach(function (dateGroup) {
        html += '<div class="slot-date-group">';
        html += '<h3 class="slot-date-group__label">' + escHtml(dateGroup.label) + '</h3>';
        html += '<div class="slot-options">';

        dateGroup.slots.forEach(function (slot) {
          var fullClass = slot.available ? '' : ' slot-option--full';
          var disabledAttr = slot.available ? '' : ' disabled';
          var labelText = slot.available ? escHtml(slot.label) : escHtml(slot.label) + ' &mdash; Full';
          html += '<label class="slot-option' + fullClass + '">';
          html += '<input type="radio" name="slot" value="' + escHtml(slot.value) + '"' + disabledAttr + '>';
          html += '<span class="slot-option__label">' + labelText + '</span>';
          html += '</label>';
        });

        html += '</div></div>';
      });

      if (data.all_full) {
        html += '<p class="slot-no-availability">No slots are available right now \u2014 please call the clinic to be added to a waiting list.</p>';
      }

      html += '</fieldset>';
    }

    slotList.innerHTML = html;
    slotList.removeAttribute('hidden');
  }

  function escHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function fetchSlots(topic) {
    if (!topic) {
      if (slotList) slotList.setAttribute('hidden', '');
      return;
    }
    var url = '/slots?topic=' + encodeURIComponent(topic) + '&_=' + Date.now();
    fetch(url)
      .then(function (res) { return res.json(); })
      .then(function (data) { renderSlots(data); })
      .catch(function () {});
  }

  if (topicSelect && slotList) {
    if (topicSelect.value) {
      fetchSlots(topicSelect.value);
    }

    topicSelect.addEventListener('change', function () {
      var radioInputs = slotList.querySelectorAll('input[type="radio"]');
      radioInputs.forEach(function (r) { r.checked = false; });
      fetchSlots(topicSelect.value);
    });
  }
});
