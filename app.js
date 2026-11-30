(function () {
  var C = window.DBC_CONFIG || {};
  var bank = (window.DAYS && window.DAYS.days) || [];
  var tz = C.timezone || "America/Chicago";

  function todayISO() {
    try {
      return new Intl.DateTimeFormat("en-CA", {
        timeZone: tz,
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
      }).format(new Date());
    } catch (e) {
      return new Date().toISOString().slice(0, 10);
    }
  }

  function findDay(iso) {
    for (var i = 0; i < bank.length; i++) {
      if (bank[i].date === iso) return bank[i];
    }
    return null;
  }

  function prettyDate(iso, weekday) {
    var parts = iso.split("-");
    var months = ["January","February","March","April","May","June","July","August","September","October","November","December"];
    var m = months[parseInt(parts[1], 10) - 1] || parts[1];
    var d = parseInt(parts[2], 10);
    return (weekday ? weekday + ", " : "") + m + " " + d + ", " + parts[0];
  }

  function pickEntry() {
    var today = todayISO();
    var current = findDay(today);
    if (current) {
      return {
        day: current,
        when: "This morning · " + prettyDate(current.date, current.weekday),
        sample: false
      };
    }
    var first = bank[0];
    if (!first) return null;
    if (today < first.date) {
      return {
        day: first,
        when: "A sample of the first morning · " + prettyDate(first.date, first.weekday),
        sample: true
      };
    }
    return {
      day: first,
      when: "A sample from the starter bank · " + prettyDate(first.date, first.weekday),
      sample: true
    };
  }

  function fillSample() {
    var when = document.getElementById("sampleWhen");
    var text = document.getElementById("sampleText");
    var cite = document.getElementById("sampleCite");
    var note = document.getElementById("sampleNote");
    if (!text) return;
    var picked = pickEntry();
    if (!picked) {
      text.textContent = "The December readings are being prepared.";
      return;
    }
    var d = picked.day;
    if (when) when.textContent = picked.when;
    text.textContent = d.text;
    if (cite) cite.textContent = d.ref + " · " + (d.citation || "BSB");
    if (note) note.textContent = d.encouragement;
    var lead = document.getElementById("previewLead");
    if (lead && picked.sample) {
      lead.textContent = "December mornings begin on the first. Until then, here is a free look at the opening reading. Members will receive each day’s note by email.";
    }
  }

  function setupJoin() {
    var btns = document.querySelectorAll("#joinBtn");
    var link = (C.paymentLink || "").trim();
    btns.forEach(function (btn) {
      if (link) {
        btn.href = link;
        btn.removeAttribute("aria-disabled");
        btn.textContent = "Join the club · $1/month";
      } else {
        btn.href = "#join";
        btn.setAttribute("aria-disabled", "true");
        btn.addEventListener("click", function (e) { e.preventDefault(); });
        btn.textContent = "Opens soon · $1/month";
      }
    });
    var contact = (C.contact || "").trim();
    var line = document.getElementById("contactLine");
    var a = document.getElementById("contact");
    if (contact && line && a) {
      a.href = "mailto:" + contact;
      a.textContent = contact;
      line.hidden = false;
    }
  }

  fillSample();
  setupJoin();
})();
