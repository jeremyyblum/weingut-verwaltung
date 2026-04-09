export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:5000/api";

export const REBSORTEN = [
  "Riesling",
  "Spätburgunder",
  "Grauburgunder",
  "Weißburgunder",
  "Silvaner",
  "Chardonnay",
  "Sauvignon Blanc",
  "Merlot",
  "Cabernet Sauvignon",
  "Dornfelder",
];

export function createInitialWeinFormState() {
  return {
    name: "",
    rebsorte: "",
    create_rebsorte_if_missing: false,
    jahrgang: "",
    alkoholgehalt: "",
    preis: "",
    region_name: "",
    create_region_if_missing: false,
    region_land: "",
    region_subregion: "",
    region_beschreibung: "",
    lager_name: "",
    quantitaet: "",
  };
}

export function dedupeByName(entries) {
  const seen = new Set();
  const deduped = [];

  for (const entry of entries || []) {
    const key = String(entry?.name || "").trim().toLowerCase();
    if (!key || seen.has(key)) {
      continue;
    }
    seen.add(key);
    deduped.push(entry);
  }

  return deduped;
}

export function getAvailableRebsorten(rows, formState) {
  const combinedValues = [
    ...REBSORTEN,
    ...(rows || []).map((row) => String(row?.rebsorte || "").trim()),
    String(formState?.rebsorte || "").trim(),
  ];
  const deduped = new Map();

  for (const value of combinedValues) {
    const trimmed = String(value || "").trim();
    if (!trimmed) {
      continue;
    }
    const key = trimmed.toLowerCase();
    if (!deduped.has(key)) {
      deduped.set(key, trimmed);
    }
  }

  return Array.from(deduped.values()).sort((left, right) => left.localeCompare(right, "de", { sensitivity: "base" }));
}

export function validateWeinForm(formState) {
  const nextFieldErrors = {};

  const rebsorte = String(formState.rebsorte || "").trim();
  const regionName = String(formState.region_name || "").trim();
  const lagerName = String(formState.lager_name || "").trim();
  const regionLand = String(formState.region_land || "").trim();

  if (!regionName) {
    nextFieldErrors.region_name = formState.create_region_if_missing
      ? "Bitte Regionsname für die neue Region eingeben"
      : "Bitte Region auswählen";
  }

  if (formState.create_region_if_missing && !regionLand) {
    nextFieldErrors.region_land = "Bitte Land für die neue Region eingeben";
  }

  if (!lagerName) {
    nextFieldErrors.lager_name = "Bitte Lager auswählen";
  }

  if (!String(formState.name || "").trim()) {
    nextFieldErrors.name = "Bitte Namen eingeben";
  }
  if (!rebsorte) {
    nextFieldErrors.rebsorte = formState.create_rebsorte_if_missing
      ? "Bitte neue Rebsorte eingeben"
      : "Bitte Rebsorte auswählen";
  }
  if (!String(formState.jahrgang || "").trim()) {
    nextFieldErrors.jahrgang = "Bitte Jahrgang eingeben";
  }
  if (!String(formState.alkoholgehalt || "").trim()) {
    nextFieldErrors.alkoholgehalt = "Bitte Alkoholgehalt eingeben";
  }
  if (!String(formState.preis || "").trim()) {
    nextFieldErrors.preis = "Bitte Preis eingeben";
  }
  if (!String(formState.quantitaet || "").trim()) {
    nextFieldErrors.quantitaet = "Bitte Quantität eingeben";
  }

  return {
    fieldErrors: nextFieldErrors,
    payload: {
      ...formState,
      rebsorte,
      region_name: regionName,
      region_land: regionLand,
      lager_name: lagerName,
    },
  };
}

export function filterWeineRows(rows, search) {
  if (!String(search || "").trim()) {
    return rows;
  }

  const term = String(search).toLowerCase();
  return rows.filter((row) =>
    [row.wein_name, row.rebsorte, row.region_name, row.lager_name]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(term))
  );
}

export function sortWeineRows(rows, sortBy, sortDir) {
  const toComparable = (row, key) => {
    const value = row[key];
    if (["wein_id", "quantitaet_im_lager", "gesamtbestand_wein"].includes(key)) {
      return Number(value ?? 0);
    }
    return String(value ?? "").toLowerCase();
  };

  return [...rows].sort((left, right) => {
    const a = toComparable(left, sortBy);
    const b = toComparable(right, sortBy);
    if (a < b) return sortDir === "asc" ? -1 : 1;
    if (a > b) return sortDir === "asc" ? 1 : -1;
    return 0;
  });
}
