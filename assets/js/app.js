(function () {
  "use strict";

  var content = window.SITE_CONTENT || {};
  var defaultLang = "en";
  var savedLang = localStorage.getItem("siteLang");
  var activeLang = content[savedLang] ? savedLang : defaultLang;

  var state = {
    calendarMonth: new Date().getMonth(),
    calendarYear: new Date().getFullYear()
  };

  var i18nNodes = document.querySelectorAll("[data-i18n]");
  var langButtons = document.querySelectorAll(".lang-btn");
  var prioritiesGrid = document.getElementById("prioritiesGrid");
  var servicesGrid = document.getElementById("servicesGrid");
  var eventsList = document.getElementById("eventsList");
  var updatesGrid = document.getElementById("updatesGrid");
  var galleryGrid = document.getElementById("galleryGrid");
  var materialsGrid = document.getElementById("materialsGrid");
  var calendarGrid = document.getElementById("calendarGrid");
  var calendarLabel = document.getElementById("calendarLabel");
  var calendarPrev = document.getElementById("calendarPrev");
  var calendarNext = document.getElementById("calendarNext");
  var form = document.getElementById("contactForm");
  var formFeedback = document.getElementById("formFeedback");

  function fmtDate(isoDate) {
    var date = new Date(isoDate + "T12:00:00");
    var locale = activeLang === "fr" ? "fr-CA" : "en-CA";
    return date.toLocaleDateString(locale, {
      weekday: "short",
      year: "numeric",
      month: "short",
      day: "numeric"
    });
  }

  function setLanguage(lang) {
    activeLang = content[lang] ? lang : defaultLang;
    localStorage.setItem("siteLang", activeLang);
    document.documentElement.lang = activeLang;

    i18nNodes.forEach(function (node) {
      var key = node.getAttribute("data-i18n");
      if (content[activeLang][key]) {
        node.textContent = content[activeLang][key];
      }
    });

    langButtons.forEach(function (btn) {
      btn.classList.toggle("is-active", btn.getAttribute("data-lang") === activeLang);
    });

    renderPriorities();
    renderServices();
    renderEvents();
    renderUpdates();
    renderGallery();
    renderMaterials();
    renderCalendar();
  }

  function makeCard(item, withLink) {
    var title = '<h3>' + item.title + "</h3>";
    var copy = "<p>" + item.copy + "</p>";
    var link = "";

    if (withLink && item.link) {
      var label = activeLang === "fr" ? "Consulter" : "Open";
      link = '<p><a class="inline-link" target="_blank" rel="noopener noreferrer" href="' + item.link + '">' + label + "</a></p>";
    }

    return '<article class="card">' + title + copy + link + "</article>";
  }

  function renderPriorities() {
    prioritiesGrid.innerHTML = content[activeLang].priorities.map(function (item) {
      return makeCard(item, false);
    }).join("");
  }

  function renderServices() {
    servicesGrid.innerHTML = content[activeLang].services.map(function (item) {
      return makeCard(item, true);
    }).join("");
  }

  function renderEvents() {
    var html = content[activeLang].events.map(function (item) {
      return (
        '<article class="event-item">' +
          '<p class="event-date">' + fmtDate(item.date) + "</p>" +
          "<h3>" + item.title + "</h3>" +
          "<p>" + item.location + "</p>" +
        "</article>"
      );
    }).join("");

    eventsList.innerHTML = html;
  }

  function renderUpdates() {
    updatesGrid.innerHTML = content[activeLang].updates.map(function (item) {
      return makeCard(item, false);
    }).join("");
  }

  function renderGallery() {
    galleryGrid.innerHTML = content[activeLang].gallery.map(function (item) {
      if (typeof item === "string") {
        return '<article class="photo-tile"><span>' + item + "</span></article>";
      }

      return (
        '<article class="photo-tile">' +
          '<img src="' + item.src + '" alt="' + item.label + '">' +
          "<span>" + item.label + "</span>" +
        "</article>"
      );
    }).join("");
  }

  function renderMaterials() {
    if (!materialsGrid) {
      return;
    }

    var buttonLabel = activeLang === "fr" ? "Telecharger PDF" : "Download PDF";
    materialsGrid.innerHTML = content[activeLang].materials.map(function (item) {
      return (
        '<article class="card material-card">' +
          '<img src="' + item.preview + '" alt="' + item.title + '">' +
          "<h3>" + item.title + "</h3>" +
          "<p>" + item.copy + "</p>" +
          '<a class="btn btn-secondary" target="_blank" rel="noopener noreferrer" href="' + item.pdf + '">' + buttonLabel + "</a>" +
        "</article>"
      );
    }).join("");
  }

  function eventDaysForMonth(year, month) {
    return content[activeLang].events.filter(function (item) {
      var date = new Date(item.date + "T12:00:00");
      return date.getFullYear() === year && date.getMonth() === month;
    }).map(function (item) {
      return new Date(item.date + "T12:00:00").getDate();
    });
  }

  function renderCalendar() {
    var first = new Date(state.calendarYear, state.calendarMonth, 1);
    var daysInMonth = new Date(state.calendarYear, state.calendarMonth + 1, 0).getDate();
    var startIndex = (first.getDay() + 6) % 7;
    var locale = activeLang === "fr" ? "fr-CA" : "en-CA";
    var monthLabel = first.toLocaleDateString(locale, {
      year: "numeric",
      month: "long"
    });
    var eventDays = eventDaysForMonth(state.calendarYear, state.calendarMonth);
    var days = [];

    calendarLabel.textContent = monthLabel.charAt(0).toUpperCase() + monthLabel.slice(1);

    content[activeLang].weekdays.forEach(function (day) {
      days.push('<div class="day-label">' + day + "</div>");
    });

    for (var i = 0; i < startIndex; i += 1) {
      days.push('<div class="day is-empty" aria-hidden="true"></div>');
    }

    for (var dayNumber = 1; dayNumber <= daysInMonth; dayNumber += 1) {
      var classes = "day";
      if (eventDays.indexOf(dayNumber) !== -1) {
        classes += " is-event";
      }
      days.push('<div class="' + classes + '">' + dayNumber + "</div>");
    }

    calendarGrid.innerHTML = days.join("");
  }

  function moveCalendar(offset) {
    state.calendarMonth += offset;
    if (state.calendarMonth < 0) {
      state.calendarMonth = 11;
      state.calendarYear -= 1;
    }
    if (state.calendarMonth > 11) {
      state.calendarMonth = 0;
      state.calendarYear += 1;
    }
    renderCalendar();
  }

  function onSubmit(event) {
    event.preventDefault();
    var data = new FormData(form);
    var name = (data.get("name") || "").toString().trim();
    var email = (data.get("email") || "").toString().trim();
    var subject = (data.get("subject") || "").toString().trim();
    var message = (data.get("message") || "").toString().trim();

    if (!name || !email || !subject || !message) {
      formFeedback.textContent = content[activeLang].formRequired;
      formFeedback.style.color = "#b10d21";
      return;
    }

    var mailto = "mailto:michelgpotvin@gmail.com" +
      "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(
        "Name: " + name + "\n" +
        "Email: " + email + "\n\n" +
        message
      );

    formFeedback.textContent = content[activeLang].formSuccess;
    formFeedback.style.color = "#105019";
    window.location.href = mailto;
  }

  function initReveals() {
    var reveals = document.querySelectorAll(".reveal");
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, {
      threshold: 0.12
    });

    reveals.forEach(function (node) {
      observer.observe(node);
    });
  }

  langButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      setLanguage(btn.getAttribute("data-lang"));
    });
  });

  calendarPrev.addEventListener("click", function () {
    moveCalendar(-1);
  });

  calendarNext.addEventListener("click", function () {
    moveCalendar(1);
  });

  form.addEventListener("submit", onSubmit);
  initReveals();
  setLanguage(activeLang);
})();
