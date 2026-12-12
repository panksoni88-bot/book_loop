// BookLoop - UI interactions
document.addEventListener("DOMContentLoaded", function () {
  /* ---------- Sticky navbar shadow ---------- */
  var navbar = document.querySelector(".navbar");

  function onScroll() {
    if (navbar) {
      navbar.classList.toggle("scrolled", window.scrollY > 8);
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile navigation ---------- */
  var navToggle = document.querySelector(".nav-toggle");
  var navLinks = document.querySelector(".nav-links");
  var navDropdown = document.querySelector(".nav-dropdown");
  var dropToggle = document.querySelector(".nav-dropdown-toggle");

  function closeNav() {
    if (!navLinks || !navToggle) return;
    navLinks.classList.remove("open");
    navToggle.setAttribute("aria-expanded", "false");
    if (navDropdown) {
      navDropdown.classList.remove("open");
      if (dropToggle) {
        dropToggle.setAttribute("aria-expanded", "false");
      }
    }
  }

  /* ---------- Account dropdown ---------- */
  if (navDropdown && dropToggle) {
    dropToggle.addEventListener("click", function (event) {
      event.stopPropagation();
      var open = navDropdown.classList.toggle("open");
      dropToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    document.addEventListener("click", function (event) {
      if (!event.target.closest(".nav-dropdown")) {
        navDropdown.classList.remove("open");
        dropToggle.setAttribute("aria-expanded", "false");
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        navDropdown.classList.remove("open");
        dropToggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  if (navToggle && navLinks) {
    navToggle.addEventListener("click", function () {
      var open = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    // Close menu when a link is tapped
    navLinks.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", closeNav);
    });

    // Close menu on outside click
    document.addEventListener("click", function (event) {
      if (!event.target.closest(".navbar")) {
        closeNav();
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        closeNav();
      }
    });
  }

  /* ---------- Scroll-reveal animations ---------- */
  var revealSelectors = [
    ".feature-card",
    ".book-card",
    ".auth-card",
    ".form-container",
    ".contact-info",
    ".contact-form",
    ".about-content",
    ".about-section > div",
    ".join-section",
    ".checkout-book",
    ".requested-book",
    ".chat-container",
  ];

  var revealEls = document.querySelectorAll(revealSelectors.join(","));

  if ("IntersectionObserver" in window && revealEls.length) {
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry, i) {
          if (entry.isIntersecting) {
            var el = entry.target;
            // Stagger siblings so cards cascade in
            el.style.transitionDelay = i * 70 + "ms";
            el.classList.add("visible");
            setTimeout(function () {
              el.style.transitionDelay = "";
            }, 900);
            observer.unobserve(el);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -30px 0px" },
    );

    revealEls.forEach(function (el) {
      el.classList.add("reveal");
      observer.observe(el);
    });
  } else {
    revealEls.forEach(function (el) {
      el.classList.add("visible");
    });
  }

  /* ---------- Toast alerts ---------- */
  var alerts = document.querySelectorAll(".messages-container .alert");

  alerts.forEach(function (alert) {
    // Add a close button
    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "alert-close";
    closeBtn.setAttribute("aria-label", "Dismiss message");
    closeBtn.innerHTML = "&times;";
    alert.appendChild(closeBtn);

    function dismiss() {
      alert.classList.add("leaving");
      setTimeout(function () {
        alert.remove();
        var container = document.querySelector(".messages-container");
        if (container && !container.children.length) {
          container.remove();
        }
      }, 320);
    }

    closeBtn.addEventListener("click", dismiss);

    // Auto-dismiss after 5 seconds
    setTimeout(dismiss, 5000);
  });

  /* ---------- Chat: scroll to latest message ---------- */
  var chatBox = document.querySelector(".chat-messages");
  if (chatBox) {
    chatBox.scrollTop = chatBox.scrollHeight;

    // Keep focus in the message input
    var chatInput = document.querySelector(".chat-form input");
    if (chatInput) {
      chatInput.focus();
    }
  }

  /* ---------- Prevent double form submission ---------- */
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function () {
      var btn = form.querySelector(
        'button[type="submit"], input[type="submit"]',
      );
      if (btn && !btn.disabled) {
        btn.disabled = true;
        if (btn.tagName === "BUTTON") {
          btn.dataset.originalText = btn.textContent;
          btn.textContent = "Please wait...";
        }
      }
    });
  });

  /* ---------- Back to top button ---------- */
  var toTop = document.createElement("button");
  toTop.type = "button";
  toTop.className = "back-to-top";
  toTop.setAttribute("aria-label", "Back to top");
  toTop.innerHTML = "&uarr;";
  document.body.appendChild(toTop);

  toTop.addEventListener("click", function () {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  function toggleToTop() {
    toTop.classList.toggle("visible", window.scrollY > 500);
  }
  window.addEventListener("scroll", toggleToTop, { passive: true });
  toggleToTop();

  /* ---------- Image fallback for broken book images ---------- */
  document
    .querySelectorAll(
      ".book-card img, .book-detail-image img, .checkout-book img",
    )
    .forEach(function (img) {
      img.addEventListener("error", function () {
        img.style.display = "none";
        var fallback = document.createElement("div");
        fallback.className = "no-image";
        fallback.style.height = "220px";
        fallback.textContent = "No Image Available";
        img.parentNode.insertBefore(fallback, img);
      });
    });

  /* ---------- Scroll progress bar ---------- */
  var progress = document.createElement("div");
  progress.className = "scroll-progress";
  document.body.appendChild(progress);

  function updateProgress() {
    var doc = document.documentElement;
    var max = doc.scrollHeight - doc.clientHeight;
    progress.style.width = (max > 0 ? (window.scrollY / max) * 100 : 0) + "%";
  }
  window.addEventListener("scroll", updateProgress, { passive: true });
  updateProgress();

  /* ---------- Highlight active nav link ---------- */
  var currentPath = window.location.pathname;
  // Only top-level links - dropdown items keep their own colors
  document.querySelectorAll(".nav-links > a").forEach(function (a) {
    var href = a.getAttribute("href");
    if (href && href !== "/" && currentPath.indexOf(href) === 0) {
      a.classList.add("active");
    } else if (href === "/" && currentPath === "/") {
      a.classList.add("active");
    }
  });

  /* ---------- Live search filtering on book list ---------- */
  var searchInput = document.querySelector('.search-form input[name="search"]');
  var bookCards = document.querySelectorAll(".book-card[data-title]");
  var searchMeta = null;

  if (searchInput && bookCards.length) {
    searchMeta = document.createElement("p");
    searchMeta.className = "search-meta";
    searchInput
      .closest(".search-form")
      .insertAdjacentElement("afterend", searchMeta);

    var totalCards = bookCards.length;

    function applyFilter() {
      var q = searchInput.value.trim().toLowerCase();
      var shown = 0;
      bookCards.forEach(function (card) {
        var haystack =
          card.dataset.title +
          " " +
          card.dataset.author +
          " " +
          card.dataset.category;
        var match = !q || haystack.indexOf(q) !== -1;
        card.style.display = match ? "" : "none";
        if (match) shown++;
      });
      searchMeta.innerHTML = q
        ? "Showing <mark>" + shown + "</mark> of " + totalCards + " books"
        : "";
    }

    searchInput.addEventListener("input", applyFilter);
    applyFilter();

    // Keyboard shortcut hint + "/" to focus
    var hint = document.createElement("span");
    hint.className = "search-hint";
    hint.textContent = "/";
    searchInput.parentElement.appendChild(hint);
  }

  document.addEventListener("keydown", function (e) {
    if (
      e.key === "/" &&
      !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)
    ) {
      var si = document.querySelector('.search-form input[name="search"]');
      if (si) {
        e.preventDefault();
        si.focus();
      }
    }
  });

  /* ---------- Ripple effect on clickable elements ---------- */
  document.addEventListener("click", function (e) {
    var host = e.target.closest(
      "button, .btn-primary, .btn-secondary, .btn-outline, .book-info a, .join-section a, .hero-buttons a",
    );
    if (!host || host.tagName === "INPUT") return;

    var rect = host.getBoundingClientRect();
    var size = Math.max(rect.width, rect.height);
    var ripple = document.createElement("span");
    ripple.className = "ripple";
    ripple.style.width = ripple.style.height = size + "px";
    ripple.style.left = e.clientX - rect.left - size / 2 + "px";
    ripple.style.top = e.clientY - rect.top - size / 2 + "px";
    host.appendChild(ripple);
    setTimeout(function () {
      ripple.remove();
    }, 650);
  });

  /* ---------- Lightbox for book detail image ---------- */
  var detailImg = document.querySelector(".book-detail-image img");
  if (detailImg) {
    detailImg.addEventListener("click", function () {
      var box = document.createElement("div");
      box.className = "lightbox";

      var img = document.createElement("img");
      img.src = detailImg.src;
      img.alt = detailImg.alt || "Book cover";
      box.appendChild(img);
      document.body.appendChild(box);

      requestAnimationFrame(function () {
        box.classList.add("open");
      });

      function close() {
        box.classList.remove("open");
        setTimeout(function () {
          box.remove();
        }, 320);
      }

      box.addEventListener("click", close);
      document.addEventListener("keydown", function escHandler(e) {
        if (e.key === "Escape") {
          close();
          document.removeEventListener("keydown", escHandler);
        }
      });
    });
  }

  /* ---------- Remove shimmer once images finish loading ---------- */
  document
    .querySelectorAll(
      ".book-card img, .book-detail-image img, .checkout-book img",
    )
    .forEach(function (img) {
      function markLoaded() {
        img.classList.add("loaded");
      }
      if (img.complete) {
        markLoaded();
      } else {
        img.addEventListener("load", markLoaded);
      }
    });

  /* ---------- Red asterisk for required fields ---------- */
  document
    .querySelectorAll("input[required], textarea[required], select[required]")
    .forEach(function (field) {
      var label = null;

      // 1) label linked via for="field.id" (Django forms)
      if (field.id) {
        label = document.querySelector('label[for="' + field.id + '"]');
      }

      // 2) label immediately before the field (hand-written forms)
      if (
        !label &&
        field.previousElementSibling &&
        field.previousElementSibling.tagName === "LABEL"
      ) {
        label = field.previousElementSibling;
      }

      // 3) first label inside the same wrapper <p>
      if (!label) {
        var wrapper = field.closest("p");
        if (wrapper) {
          label = wrapper.querySelector("label");
        }
      }

      if (label && !label.querySelector(".req")) {
        var star = document.createElement("span");
        star.className = "req";
        star.textContent = " *";
        star.title = "Required";
        label.appendChild(star);
      }
    });

  /* ---------- Prefetch pages on link hover ---------- */
  var prefetched = {};
  document.addEventListener(
    "mouseover",
    function (e) {
      var link = e.target.closest('a[href^="/"]');
      if (!link) return;
      var href = link.href;
      if (prefetched[href]) return;
      prefetched[href] = true;
      fetch(href, { credentials: "same-origin" }).catch(function () {});
    },
    { passive: true },
  );


  /* ---------- Modals (Smart Search & Auth) ---------- */
  function openModal(modalId) {
    var modal = document.getElementById(modalId);
    if (!modal) return;
    modal.hidden = false;
    document.body.style.overflow = "hidden";
    var firstInput = modal.querySelector("input:not([type='hidden'])");
    if (firstInput) {
      setTimeout(function () { firstInput.focus(); }, 40);
    }
  }

  function closeModal(modal) {
    if (!modal) return;
    modal.hidden = true;
    document.body.style.overflow = "";
  }

  var searchBtn = document.getElementById("openSearchModal");
  if (searchBtn) {
    searchBtn.addEventListener("click", function () {
      openModal("searchModal");
    });
  }

  document.querySelectorAll(".open-auth-modal").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      var authModal = document.getElementById("authModal");
      if (!authModal) return;
      e.preventDefault();
      var tab = btn.getAttribute("data-auth-tab") || "login";
      switchAuthTab(tab === "register" ? "registerPanel" : "loginPanel");
      openModal("authModal");
    });
  });

  document.querySelectorAll("[data-close-modal]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      closeModal(document.getElementById(btn.getAttribute("data-close-modal")));
    });
  });

  document.querySelectorAll(".modal-backdrop").forEach(function (backdrop) {
    backdrop.addEventListener("click", function (e) {
      if (e.target === backdrop) {
        closeModal(backdrop);
      }
    });
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      document.querySelectorAll(".modal-backdrop:not([hidden])").forEach(closeModal);
    }
  });

  /* ---------- Auth Login / Register Toggle ---------- */
  function switchAuthTab(panelId) {
    document.querySelectorAll(".auth-tab").forEach(function (t) {
      var isTarget = t.getAttribute("data-auth-panel") === panelId;
      t.classList.toggle("active", isTarget);
      t.setAttribute("aria-selected", isTarget ? "true" : "false");
    });
    document.querySelectorAll(".auth-panel").forEach(function (p) {
      var isTarget = p.id === panelId;
      p.classList.toggle("active", isTarget);
      p.hidden = !isTarget;
    });
  }

  document.querySelectorAll(".auth-tab").forEach(function (tab) {
    tab.addEventListener("click", function () {
      switchAuthTab(tab.getAttribute("data-auth-panel"));
    });
  });

  /* ---------- Realtime Password Checklist (4 Django rules) ---------- */
  var COMMON_PASSWORDS = [
    "password", "12345678", "123456789", "qwerty123", "qwertyuiop",
    "letmein", "welcome", "admin123", "iloveyou", "sunshine",
    "princess", "football", "baseball", "dragon", "monkey",
    "passw0rd", "bookloop", "abcd1234", "11111111", "00000000"
  ];

  document.querySelectorAll("[data-pw-checklist-form]").forEach(function (form) {
    var pwInput = form.querySelector("[data-pw-input]");
    var confirmInput = form.querySelector("[data-pw-confirm]");
    var matchHint = form.querySelector("[data-pw-match]");
    var userInput = form.querySelector("[data-pw-username]");
    var emailInput = form.querySelector("[data-pw-email]");

    if (!pwInput) return;

    function setRuleState(ruleName, passed, hasInput) {
      var li = form.querySelector('.pw-checklist li[data-rule="' + ruleName + '"]');
      if (!li) return;
      li.classList.toggle("is-valid", hasInput && passed);
      li.classList.toggle("is-invalid", hasInput && !passed);
    }

    function evaluate() {
      var pw = pwInput.value || "";
      var hasInput = pw.length > 0;
      var lower = pw.toLowerCase();

      var username = (userInput ? userInput.value : "").trim().toLowerCase();
      var emailRaw = (emailInput ? emailInput.value : "").trim().toLowerCase();
      var emailLocal = emailRaw.split("@")[0] || "";

      var similar = false;
      if (hasInput) {
        if (username.length >= 3 && lower.indexOf(username) !== -1) similar = true;
        if (emailLocal.length >= 3 && lower.indexOf(emailLocal) !== -1) similar = true;
      }

      var lenOk = pw.length >= 8;
      var notCommon = COMMON_PASSWORDS.indexOf(lower) === -1;
      var notNumeric = !/^\d+$/.test(pw);

      setRuleState("personal", !similar, hasInput);
      setRuleState("length", lenOk, hasInput);
      setRuleState("common", notCommon, hasInput);
      setRuleState("numeric", notNumeric, hasInput);

      if (confirmInput && matchHint) {
        var cval = confirmInput.value || "";
        if (!cval.length) {
          matchHint.textContent = "";
          matchHint.className = "pw-match-hint";
        } else if (cval === pw) {
          matchHint.textContent = "Passwords match.";
          matchHint.className = "pw-match-hint match";
        } else {
          matchHint.textContent = "Passwords do not match.";
          matchHint.className = "pw-match-hint mismatch";
        }
      }
    }

    pwInput.addEventListener("input", evaluate);
    if (confirmInput) confirmInput.addEventListener("input", evaluate);
    if (userInput) userInput.addEventListener("input", evaluate);
    if (emailInput) emailInput.addEventListener("input", evaluate);
  });

  /* ---------- Live Smart Search Popup ---------- */
  var smartForm = document.getElementById("smartSearchPopupForm");
  var smartInput = document.getElementById("smartSearchInput");
  var smartResults = document.getElementById("smartSearchResults");

  if (smartForm && smartInput && smartResults) {
    function runPopupSearch(q) {
      if (!q) {
        smartResults.innerHTML = '<p class="smart-popup-hint">Type a query and press Enter or click Search to find matching books.</p>';
        return;
      }
      smartResults.innerHTML = '<p class="smart-popup-hint">Searching books...</p>';
      fetch("/books/smart-search/?ajax=1&q=" + encodeURIComponent(q), {
        headers: { "X-Requested-With": "XMLHttpRequest" }
      })
        .then(function (res) { return res.json(); })
        .then(function (data) {
          if (!data.results || !data.results.length) {
            smartResults.innerHTML = '<p class="smart-popup-hint">No matching books found for "' + q.replace(/</g, "&lt;") + '".</p>';
            return;
          }
          smartResults.innerHTML = data.results.map(function (book) {
            return (
              '<a href="' + book.url + '" class="smart-result-item">' +
                '<div class="smart-result-info">' +
                  '<h4>' + book.title.replace(/</g, "&lt;") + '</h4>' +
                  '<p>By ' + book.author.replace(/</g, "&lt;") + ' · ' + book.category.replace(/</g, "&lt;") + ' · ' + book.condition.replace(/</g, "&lt;") + '</p>' +
                '</div>' +
                '<span class="smart-result-price">₹' + book.price + '</span>' +
              '</a>'
            );
          }).join("");
        })
        .catch(function () {
          smartForm.submit();
        });
    }

    smartForm.addEventListener("submit", function (e) {
      e.preventDefault();
      runPopupSearch(smartInput.value.trim());
    });
  }
});
