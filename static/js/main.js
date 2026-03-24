/* ── FundWatch – main.js ──────────────────────────────────────────── */
$(document).ready(function () {

  /* ── Auto-dismiss alerts ── */
  setTimeout(function () {
    $('.alert').fadeOut(600);
  }, 3500);

  /* ── Login / Register toggle ── */
  $('#showRegister').on('click', function (e) {
    e.preventDefault();
    $('#loginForm').hide();
    $('#registerForm').show();
    $('#authTitle').text('Create Account');
  });
  $('#showLogin').on('click', function (e) {
    e.preventDefault();
    $('#registerForm').hide();
    $('#loginForm').show();
    $('#authTitle').text('Welcome Back');
  });

  /* ── Login form validation ── */
  $('#loginForm').on('submit', function (e) {
    var email = $('#loginEmail').val().trim();
    var pass  = $('#loginPass').val();
    var ok = true;
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      showError('#loginEmail', 'Enter a valid email address.');
      ok = false;
    } else clearError('#loginEmail');
    if (!pass) {
      showError('#loginPass', 'Password is required.');
      ok = false;
    } else clearError('#loginPass');
    if (!ok) e.preventDefault();
  });

  /* ── Register form validation ── */
  $('#registerForm').on('submit', function (e) {
    var name  = $('#regName').val().trim();
    var email = $('#regEmail').val().trim();
    var pass  = $('#regPass').val();
    var conf  = $('#regConf').val();
    var ok = true;
    if (!name) { showError('#regName', 'Name is required.'); ok = false; } else clearError('#regName');
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      showError('#regEmail', 'Enter a valid email.'); ok = false;
    } else clearError('#regEmail');
    if (pass.length < 6) { showError('#regPass', 'Min 6 characters.'); ok = false; } else clearError('#regPass');
    if (pass !== conf) { showError('#regConf', 'Passwords do not match.'); ok = false; } else clearError('#regConf');
    if (!ok) e.preventDefault();
  });

  /* ── SIP form validation ── */
  $('#sipForm').on('submit', function (e) {
    var target = parseFloat($('#targetAmount').val());
    var years  = parseInt($('#years').val());
    var ret    = parseFloat($('#expectedReturn').val());
    var ok = true;
    if (!target || target < 1000) { showError('#targetAmount', 'Enter at least ₹1,000.'); ok = false; } else clearError('#targetAmount');
    if (!years || years < 1 || years > 40) { showError('#years', 'Enter 1–40 years.'); ok = false; } else clearError('#years');
    if (!ret || ret < 1 || ret > 50) { showError('#expectedReturn', 'Enter 1–50%.'); ok = false; } else clearError('#expectedReturn');
    if (!ok) e.preventDefault();
  });

  /* ── Live SIP preview ── */
  function updateSipPreview() {
    var target = parseFloat($('#targetAmount').val()) || 0;
    var years  = parseInt($('#years').val()) || 1;
    var ret    = parseFloat($('#expectedReturn').val()) || 12;
    if (target > 0) {
      var r = ret / 100 / 12;
      var n = years * 12;
      var sip = (r > 0) ? target * r / (Math.pow(1 + r, n) - 1) : target / n;
      $('#livePreview').text('≈ ₹' + Math.ceil(sip).toLocaleString('en-IN') + ' /month');
      $('#livePreviewBox').show();
    }
  }
  $('#targetAmount, #years, #expectedReturn').on('input', updateSipPreview);

  /* ── Compare page – checkbox logic ── */
  var selectedFunds = [];

  $(document).on('change', '.fund-check', function () {
    var id = parseInt($(this).val());
    if ($(this).is(':checked')) {
      if (selectedFunds.length >= 3) {
        $(this).prop('checked', false);
        alert('You can compare up to 3 funds at a time.');
        return;
      }
      selectedFunds.push(id);
    } else {
      selectedFunds = selectedFunds.filter(function (x) { return x !== id; });
    }
    updateCompareCount();
  });

  function updateCompareCount() {
    var n = selectedFunds.length;
    if (n > 0) {
      $('#compareBtn').text('Compare ' + n + ' Fund' + (n > 1 ? 's' : '')).prop('disabled', false);
    } else {
      $('#compareBtn').text('Select funds below').prop('disabled', true);
    }
  }

  $('#compareBtn').on('click', function () {
    if (selectedFunds.length < 2) { alert('Please select at least 2 funds.'); return; }
    $('#compareResultSection').show();
    $.ajax({
      url: '/api/compare',
      method: 'POST',
      contentType: 'application/json',
      data: JSON.stringify({ ids: selectedFunds }),
      success: function (data) { renderCompareTable(data); },
      error: function () { alert('Something went wrong.'); }
    });
  });

  function renderCompareTable(funds) {
    if (!funds.length) return;
    var metrics = [
      { label: 'Fund House',       key: 'fund_house' },
      { label: 'Category',         key: 'category' },
      { label: 'Risk',             key: 'risk' },
      { label: 'NAV (₹)',          key: 'nav' },
      { label: '1Y Return (%)',    key: '1y', highlight: true },
      { label: '3Y Return (%)',    key: '3y', highlight: true },
      { label: '5Y Return (%)',    key: '5y', highlight: true },
      { label: 'Expense Ratio (%)',key: 'expense' },
      { label: 'Min SIP (₹)',      key: 'min_sip' },
      { label: 'AUM',              key: 'aum' }
    ];

    var html = '<table class="table table-bordered compare-table"><thead><tr><th>Metric</th>';
    funds.forEach(function (f) { html += '<th>' + f.name + '</th>'; });
    html += '</tr></thead><tbody>';

    metrics.forEach(function (m) {
      html += '<tr><td><strong>' + m.label + '</strong></td>';
      if (m.highlight) {
        var vals = funds.map(function (f) { return parseFloat(f[m.key]); });
        var maxVal = Math.max.apply(null, vals);
        funds.forEach(function (f) {
          var v = parseFloat(f[m.key]);
          var cls = (v === maxVal) ? 'compare-highlight fw-bold text-success' : '';
          html += '<td class="' + cls + '">' + v + '%</td>';
        });
      } else {
        funds.forEach(function (f) { html += '<td>' + f[m.key] + '</td>'; });
      }
      html += '</tr>';
    });

    html += '</tbody></table>';
    $('#compareTable').html(html);
  }

  /* ── Fund search filter ── */
  $('#fundSearch').on('keyup', function () {
    var val = $(this).val().toLowerCase();
    $('.fund-card-wrap').each(function () {
      var text = $(this).text().toLowerCase();
      $(this).toggle(text.indexOf(val) > -1);
    });
  });

  /* ── Helpers ── */
  function showError(selector, msg) {
    $(selector).addClass('is-invalid');
    $(selector).siblings('.invalid-feedback').text(msg).show();
  }
  function clearError(selector) {
    $(selector).removeClass('is-invalid');
    $(selector).siblings('.invalid-feedback').hide();
  }
});
