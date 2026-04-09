export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:5000/api";
export const BESTELLUNG_INPUT_CLASS_NAME = "mt-2";

export function createBestellungItem() {
  return {
    wein_id: "",
    quantitaet: "",
    stueckpreis: "",
    manuell_preis: false,
  };
}

export function createInitialFormState() {
  return {
    kunde_id: "",
    create_kunde: false,
    kunde: {
      vorname: "",
      nachname: "",
      email: "",
      telefonnummer: "",
      strasse: "",
      plz: "",
      stadt: "",
      land: "Deutschland",
    },
    status: "offen",
    bestelldatum: "",
    lieferadresse_wie_kunde: false,
    strasse: "",
    plz: "",
    stadt: "",
    land: "Deutschland",
    lager_id: "",
    items: [createBestellungItem()],
  };
}

export function statusClass(status) {
  const normalized = String(status || "").toLowerCase();
  if (normalized === "offen") return "bg-amber-100 text-amber-800";
  if (normalized === "in bearbeitung") return "bg-blue-100 text-blue-800";
  if (normalized === "abgeschlossen") return "bg-emerald-100 text-emerald-800";
  if (normalized === "storniert") return "bg-rose-100 text-rose-800";
  return "bg-muted text-foreground";
}

export function selectClass(hasError = false) {
  return `mt-2 ${hasError ? "border-destructive focus:ring-destructive" : ""}`;
}

export function formatCurrency(value) {
  const amount = Number(value || 0);
  return `${amount.toFixed(2)} EUR`;
}

export function formatDate(value) {
  if (!value) {
    return "-";
  }

  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return String(value);
  }

  return parsed.toLocaleDateString("de-DE");
}

export function formatServerError(err) {
  if (!err || typeof err !== "object") {
    return null;
  }

  return {
    message: String(err.message || "Unbekannter Fehler"),
    code: err.code || null,
    details: err.details || null,
  };
}

export function filterBestellungenRows(rows, search) {
  if (!search.trim()) {
    return rows;
  }

  const term = search.toLowerCase();
  return rows.filter((row) =>
    [row.kunde_name, row.kunde_email, row.wein_name, row.bestellstatus, row.lieferadresse]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(term))
  );
}

export function sortBestellungenRows(rows, sortBy, sortDir) {
  const toComparable = (row, key) => {
    const value = row[key];
    if (key === "bestelldatum") {
      return value ? new Date(value).getTime() : 0;
    }
    if (["bestellung_id", "menge", "stueckpreis", "positionswert"].includes(key)) {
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

export function getAvailableWinesForSelectedLager(weineOptions, lagerId) {
  if (!lagerId) {
    return [];
  }

  return weineOptions.filter((wein) =>
    (wein.lagerbestaende || []).some(
      (bestand) => String(bestand.lager_id) === String(lagerId) && Number(bestand.quantitaet) > 0
    )
  );
}

export function getWineById(weineOptions, weinId) {
  return weineOptions.find((wein) => String(wein.id) === String(weinId));
}

export function getWineStockForSelectedLager(weineOptions, lagerId, weinId) {
  const wein = getWineById(weineOptions, weinId);
  if (!wein || !lagerId) {
    return null;
  }

  return (wein.lagerbestaende || []).find((bestand) => String(bestand.lager_id) === String(lagerId)) || null;
}

export function validateBestellungForm(formState, availableWineIds, weineOptions) {
  const fieldErrors = {};
  const itemErrors = {};

  if (!formState.create_kunde && !String(formState.kunde_id || "").trim()) {
    fieldErrors.kunde_id = "Bitte Kunde auswählen.";
  }

  if (formState.create_kunde) {
    const kunde = formState.kunde;
    if (!String(kunde.vorname || "").trim()) fieldErrors.kunde_vorname = "Vorname fehlt.";
    if (!String(kunde.nachname || "").trim()) fieldErrors.kunde_nachname = "Nachname fehlt.";
    if (!String(kunde.email || "").trim()) fieldErrors.kunde_email = "E-Mail fehlt.";
    if (!String(kunde.strasse || "").trim()) fieldErrors.kunde_strasse = "Straße fehlt.";
    if (!String(kunde.plz || "").trim()) fieldErrors.kunde_plz = "PLZ fehlt.";
    if (!String(kunde.stadt || "").trim()) fieldErrors.kunde_stadt = "Stadt fehlt.";
    if (!String(kunde.land || "").trim()) fieldErrors.kunde_land = "Land fehlt.";
  }

  if (!String(formState.strasse || "").trim()) fieldErrors.strasse = "Lieferstraße fehlt.";
  if (!String(formState.plz || "").trim()) fieldErrors.plz = "Liefer-PLZ fehlt.";
  if (!String(formState.stadt || "").trim()) fieldErrors.stadt = "Lieferstadt fehlt.";
  if (!String(formState.land || "").trim()) fieldErrors.land = "Lieferland fehlt.";
  if (!String(formState.lager_id || "").trim()) fieldErrors.lager_id = "Bitte Lager auswählen.";

  formState.items.forEach((item, index) => {
    const itemError = {};

    if (!String(item.wein_id || "").trim()) {
      itemError.wein_id = "Bitte Wein auswählen.";
    } else if (formState.lager_id && !availableWineIds.has(String(item.wein_id))) {
      itemError.wein_id = "Dieser Wein ist im gewählten Lager nicht verfügbar.";
    }

    const quantity = Number(item.quantitaet);
    if (!String(item.quantitaet || "").trim()) {
      itemError.quantitaet = "Bitte Menge eingeben.";
    } else if (!Number.isInteger(quantity) || quantity <= 0) {
      itemError.quantitaet = "Menge muss eine positive ganze Zahl sein.";
    } else {
      const stock = getWineStockForSelectedLager(weineOptions, formState.lager_id, item.wein_id);
      if (stock && quantity > Number(stock.quantitaet)) {
        itemError.quantitaet = `Im Lager sind nur ${Number(stock.quantitaet)} verfügbar.`;
      }
    }

    const price = Number(item.stueckpreis);
    if (!String(item.stueckpreis || "").trim()) {
      itemError.stueckpreis = "Preis fehlt.";
    } else if (!Number.isFinite(price) || price < 0) {
      itemError.stueckpreis = "Preis darf nicht negativ sein.";
    }

    if (Object.keys(itemError).length > 0) {
      itemErrors[index] = itemError;
    }
  });

  return { fieldErrors, itemErrors };
}
