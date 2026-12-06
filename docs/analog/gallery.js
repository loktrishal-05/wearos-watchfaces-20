const faces = [
  ["01-last-light", "Last Light"], ["02-tide-line", "Tide Line"],
  ["03-lantern-reef", "Lantern Reef"], ["04-koi-after-rain", "Koi After Rain"],
  ["05-salt-mirror", "Salt Mirror"], ["06-cold-signal", "Cold Signal"],
  ["07-aurora-fold", "Aurora Fold"], ["08-thunder-seam", "Thunder Seam"],
  ["09-ember-watch", "Ember Watch"], ["10-copper-orchard", "Copper Orchard"],
  ["11-canyon-aperture", "Canyon Aperture"], ["12-lighthouse-watch", "Lighthouse Watch"],
  ["13-night-ferry", "Night Ferry"], ["14-fern-glass", "Fern Glass"],
  ["15-basalt-coast", "Basalt Coast"], ["16-understory", "Understory"],
  ["17-ice-bloom", "Ice Bloom"], ["18-umbra", "Umbra"],
  ["19-orbital-limb", "Orbital Limb"], ["20-moth-hour", "Moth Hour"],
];

const dial = document.querySelector("#dial");
const heading = document.querySelector("#dial-name");
const status = document.querySelector("#status");
const ambient = document.querySelector("#ambient");
const download = document.querySelector("#download");
const collection = document.querySelector("#collection");
const rotation = /rotate\((-?[\d.]+)/;
let selected = 0;
let tick;

function rotatingPart(element, speed) {
  const original = element.getAttribute("transform");
  return time => element.setAttribute("transform", original.replace(rotation, `rotate(${speed(time)}`));
}

function startClock(svg) {
  const hour = svg.querySelector('g[transform*="rotate"][id*="hour-hand" i]');
  const minute = svg.querySelector('g[transform*="rotate"][id*="minute-hand" i]');
  if (!hour || !minute) return false;

  const parts = [
    rotatingPart(hour, time => time.getHours() * 30 + time.getMinutes() / 2),
    rotatingPart(minute, time => time.getMinutes() * 6 + time.getSeconds() / 10),
  ];
  const central = svg.querySelector('g[id^="Central-seconds-"]');
  const orbit = svg.querySelector('g[id^="Travelling-seconds-"]');
  const subdial = svg.querySelector('g[id^="Small-seconds-"] > g[transform*="rotate"]')?.parentElement;

  if (central) parts.push(rotatingPart(central, time => time.getSeconds() * 6));
  if (orbit || subdial) {
    const indicator = (orbit || subdial).querySelector('g[transform*="rotate"]');
    const original = Number(indicator.getAttribute("transform").match(rotation)[1]);
    const center = subdial?.querySelector("circle");
    const pivot = center ? `${center.getAttribute("cx")} ${center.getAttribute("cy")}` : "233 233";
    const rotatingElements = orbit ? [orbit] : [indicator.previousElementSibling, indicator];
    const transforms = rotatingElements.map(element => element.getAttribute("transform") || "");
    parts.push(time => rotatingElements.forEach((element, index) => {
      element.setAttribute("transform", `rotate(${time.getSeconds() * 6 - original} ${pivot}) ${transforms[index]}`);
    }));
  }

  const update = () => {
    const time = new Date();
    for (const apply of parts) apply(time);
  };
  update();
  tick = setInterval(update, 200);
  return true;
}

function show(index) {
  clearInterval(tick);
  selected = index;
  const [slug, name] = faces[index];
  const path = `faces/${slug}`;
  heading.textContent = name;
  download.href = `${path}/active.svg`;
  download.download = `${slug}.svg`;
  [...collection.children].forEach((button, position) => button.setAttribute("aria-pressed", position === index));

  if (ambient.checked) {
    const image = new Image();
    image.alt = `${name}, always-on artwork`;
    image.src = `${path}/always-on.${index === 0 ? "png" : "svg"}`;
    dial.replaceChildren(image);
    status.textContent = "Always-on artwork · fixed preview time";
    return;
  }

  status.textContent = "Loading dial…";
  const object = document.createElement("object");
  object.type = "image/svg+xml";
  object.setAttribute("aria-label", `${name}, analogue watch face`);
  object.addEventListener("load", () => {
    if (object.parentNode !== dial) return;
    status.textContent = object.contentDocument && startClock(object.contentDocument)
      ? "Live · local time"
      : "Still preview";
  });
  object.addEventListener("error", () => {
    if (object.parentNode === dial) status.textContent = "Could not load the live dial. Select a design to retry.";
  });
  const fallback = new Image();
  fallback.alt = name;
  fallback.src = `${path}/preview.webp`;
  object.append(fallback);
  object.data = `${path}/active.svg`;
  dial.replaceChildren(object);
}

for (const [index, [slug, name]] of faces.entries()) {
  const button = document.createElement("button");
  button.type = "button";
  const image = new Image(160, 160);
  image.src = `faces/${slug}/preview.webp`;
  image.alt = "";
  image.loading = "lazy";
  button.append(image, name);
  button.addEventListener("click", () => {
    show(index);
    heading.scrollIntoView({ block: "nearest" });
  });
  collection.append(button);
}
ambient.addEventListener("change", () => show(selected));
show(selected);
