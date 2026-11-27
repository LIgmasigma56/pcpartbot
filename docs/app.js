const READ_KEY = "deal-tracker-read-ids";
const CATEGORY_LABELS = { ram: "RAM", cpu: "CPU", motherboard: "Moderkort" };

function getReadIds() {
  try {
    return new Set(JSON.parse(localStorage.getItem(READ_KEY) || "[]"));
  } catch {
    return new Set();
  }
}

function saveReadIds(set) {
  localStorage.setItem(READ_KEY, JSON.stringify([...set]));
}

function formatPrice(n) {
  return Math.round(n).toLocaleString("sv-SE") + " kr";
}

function formatRelativeTime(iso) {
  const diffMs = Date.now() - new Date(iso).getTime();
  const mins = Math.round(diffMs / 60000);
  if (mins < 60) return `${mins} min sedan`;
  const hours = Math.round(mins / 60);
  if (hours < 48) return `${hours} h sedan`;
  return new Date(iso).toLocaleDateString("sv-SE");
}

function cardHTML(item) {
  const tags = [];
  if (item.on_sale) tags.push('<span class="tag sale">REA</span>');
  if (item.is_new_low) tags.push('<span class="tag new-low">NYTT LÄGSTA PRIS</span>');
  const regular =
    item.regular_price && item.regular_price > item.price
      ? `<span class="regular-price">${formatPrice(item.regular_price)}</span>`
      : "";
  return `
    <a class="card" href="${item.url}" target="_blank" rel="noopener">
      <div class="name">${item.name}</div>
      <div class="price-row">
        <span class="price">${formatPrice(item.price)}</span>
        ${regular}
      </div>
      <div class="meta">
        <span>${item.source}</span>
        ${tags.join("")}
      </div>
    </a>`;
}

function renderDeals(data) {
  const updatedEl = document.getElementById("updated-at");
  if (data.updated_at) {
    updatedEl.textContent = `Senast uppdaterad: ${new Date(data.updated_at).toLocaleString("sv-SE")}`;
  } else {
    updatedEl.textContent = "Ingen data ännu.";
  }

  for (const cat of ["cpu", "motherboard", "ram"]) {
    const container = document.querySelector(`#col-${cat} .cards`);
    const items = (data.categories && data.categories[cat]) || [];
    if (!items.length) {
      container.innerHTML = '<p class="empty">Inga träffar just nu.</p>';
      continue;
    }
    container.innerHTML = items.map(cardHTML).join("");
  }
}

function notificationHTML(n, readIds) {
  const isRead = readIds.has(n.id);
  const tags = [];
  if (n.on_sale) tags.push('<span class="tag sale">REA</span>');
  if (n.is_new_low) tags.push('<span class="tag new-low">NYTT LÄGSTA PRIS</span>');
  return `
    <a class="notification ${isRead ? "read" : ""}" data-id="${n.id}" href="${n.url}" target="_blank" rel="noopener">
      <div class="top-row">
        <span>${CATEGORY_LABELS[n.category] || n.category} &middot; ${n.source}</span>
        <span>${formatRelativeTime(n.checked_at)}</span>
      </div>
      <div class="name">${n.name} &mdash; ${formatPrice(n.price)}</div>
      <div class="meta">${tags.join("")}</div>
    </a>`;
}

function renderNotifications(list) {
  const readIds = getReadIds();
  const container = document.querySelector(".notifications-list");
  if (!list.length) {
    container.innerHTML = '<p class="empty">Inga notiser ännu.</p>';
  } else {
    container.innerHTML = list.map((n) => notificationHTML(n, readIds)).join("");
    container.querySelectorAll(".notification").forEach((el) => {
      el.addEventListener("click", () => {
        const ids = getReadIds();
        ids.add(el.dataset.id);
        saveReadIds(ids);
        el.classList.add("read");
        updateUnreadBadge(list);
      });
    });
  }
  updateUnreadBadge(list);
}

function updateUnreadBadge(list) {
  const readIds = getReadIds();
  const unread = list.filter((n) => !readIds.has(n.id)).length;
  const badge = document.getElementById("unread-badge");
  if (unread > 0) {
    badge.hidden = false;
    badge.textContent = unread > 99 ? "99+" : unread;
  } else {
    badge.hidden = true;
  }
}

function setupTabs(notifications) {
  const buttons = document.querySelectorAll(".tab-btn");
  const views = {
    deals: document.getElementById("deals-view"),
    notifications: document.getElementById("notifications-view"),
  };
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      buttons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      Object.entries(views).forEach(([key, el]) => {
        el.hidden = key !== btn.dataset.tab;
      });
    });
  });

  document.getElementById("mark-all-read").addEventListener("click", () => {
    const ids = getReadIds();
    notifications.forEach((n) => ids.add(n.id));
    saveReadIds(ids);
    renderNotifications(notifications);
  });
}

async function init() {
  try {
    const [dealsRes, notifRes] = await Promise.all([
      fetch("data/deals.json", { cache: "no-store" }),
      fetch("data/notifications.json", { cache: "no-store" }),
    ]);
    const deals = dealsRes.ok ? await dealsRes.json() : { categories: {} };
    const notifications = notifRes.ok ? await notifRes.json() : [];

    renderDeals(deals);
    renderNotifications(notifications);
    setupTabs(notifications);
  } catch (e) {
    document.getElementById("updated-at").textContent =
      "Kunde inte ladda data. Har GitHub Actions kört ännu?";
    console.error(e);
  }
}

init();
