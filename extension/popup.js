const DATA_URL = "https://at1.in/verses.json";
const IMAGE_BASE = "https://at1.in/images/";
const SITE_URL = "https://at1.in/";

let verses = {};
let keys = [];
let currentIndex = 0;

const image = document.getElementById("verseImage");
const statusEl = document.getElementById("status");
const dateLabel = document.getElementById("dateLabel");
const referenceEl = document.getElementById("reference");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");

function localDateKey() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return y + "-" + m + "-" + d;
}

function formatDate(key) {
  const date = new Date(key + "T00:00:00");
  return new Intl.DateTimeFormat(undefined, {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric"
  }).format(date);
}

function imageUrl(key) {
  return IMAGE_BASE + key + ".jpg";
}

function setStatus(message) {
  statusEl.textContent = message;
  statusEl.style.display = "flex";
}

function hideStatus() {
  statusEl.style.display = "none";
}

function showVerse() {
  if (!keys.length) return;

  const key = keys[currentIndex];
  const value = verses[key];

  dateLabel.textContent = formatDate(key);
  referenceEl.textContent = typeof value === "string"
    ? value
    : (value?.reference || value?.ref || "");

  image.alt = "Bible verse for " + formatDate(key);
  image.src = imageUrl(key);

  image.onload = hideStatus;
  image.onerror = () => setStatus("Verse image could not be loaded.");

  prevBtn.disabled = currentIndex <= 0;
  nextBtn.disabled = currentIndex >= keys.length - 1;
}

async function loadVerses() {
  try {
    const response = await fetch(DATA_URL, { cache: "no-store" });
    if (!response.ok) throw new Error("HTTP " + response.status);

    verses = await response.json();
    keys = Object.keys(verses).sort();

    if (!keys.length) throw new Error("No verses found.");

    const today = localDateKey();
    const todayIndex = keys.indexOf(today);

    currentIndex = todayIndex >= 0
      ? todayIndex
      : keys.findIndex(k => k > today);

    if (currentIndex < 0) currentIndex = keys.length - 1;

    showVerse();
  } catch (error) {
    console.error(error);
    setStatus("Unable to load verses. Please check your internet connection.");
    prevBtn.disabled = true;
    nextBtn.disabled = true;
  }
}

prevBtn.addEventListener("click", () => {
  if (currentIndex > 0) {
    currentIndex--;
    showVerse();
  }
});

nextBtn.addEventListener("click", () => {
  if (currentIndex < keys.length - 1) {
    currentIndex++;
    showVerse();
  }
});

document.getElementById("todayBtn").addEventListener("click", () => {
  const today = localDateKey();
  const index = keys.indexOf(today);
  if (index >= 0) {
    currentIndex = index;
    showVerse();
  }
});

document.getElementById("openSite").addEventListener("click", () => {
  chrome.tabs.create({ url: SITE_URL });
});

document.getElementById("shareBtn").addEventListener("click", async () => {
  if (!keys.length) return;

  const key = keys[currentIndex];
  const value = verses[key];
  const reference = typeof value === "string"
    ? value
    : (value?.reference || value?.ref || "");

  const text = "Daily Bible Verse" +
    (reference ? " – " + reference : "") +
    "\n" + SITE_URL;

  try {
    if (navigator.share) {
      await navigator.share({
        title: "AT1 – Daily Bible Verse",
        text
      });
    } else {
      await navigator.clipboard.writeText(text);
      alert("Verse link copied to clipboard.");
    }
  } catch (error) {
    if (error.name !== "AbortError") {
      try {
        await navigator.clipboard.writeText(text);
        alert("Verse link copied to clipboard.");
      } catch {
        alert("Unable to share this verse.");
      }
    }
  }
});

document.getElementById("downloadBtn").addEventListener("click", async () => {
  if (!keys.length) return;

  const key = keys[currentIndex];

  try {
    const response = await fetch(imageUrl(key));
    if (!response.ok) throw new Error("HTTP " + response.status);

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "AT1-" + key + ".jpg";
    document.body.appendChild(a);
    a.click();
    a.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (error) {
    console.error(error);
    chrome.tabs.create({ url: imageUrl(key) });
  }
});

loadVerses();