export const DELIVERY_LIFECYCLE_RANK = {
  vorbereitet: 1,
  versendet: 2,
  zugestellt: 3,
  retourniert: 4,
};

export const DEFAULT_DELIVERY_STATUS_OPTIONS = ["vorbereitet", "versendet", "zugestellt", "retourniert"];

export function createInitialDeliveryFormState() {
  return {
    bestellung_id: "",
    lager_id: "",
    create_lager: false,
    lager: {
      name: "",
      strasse: "",
      plz: "",
      stadt: "",
      land: "Deutschland",
    },
  };
}

export function formatDeliveryDate(value) {
  if (!value) {
    return "-";
  }

  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return String(value);
  }

  return parsed.toLocaleDateString("de-DE");
}

export function deliveryStatusBadgeClass(status) {
  const normalized = String(status || "").toLowerCase();
  if (normalized === "vorbereitet") return "bg-slate-100 text-slate-800";
  if (normalized === "versendet") return "bg-blue-100 text-blue-800";
  if (normalized === "zugestellt") return "bg-emerald-100 text-emerald-800";
  if (normalized === "retourniert") return "bg-rose-100 text-rose-800";
  return "bg-secondary text-secondary-foreground";
}

export function filterLieferungenRows(rows, search) {
  if (!String(search || "").trim()) {
    return rows;
  }

  const term = String(search).toLowerCase();
  return rows.filter((row) =>
    [row.lieferstatus, row.bestellstatus, row.zieladresse, row.lager_name, row.lager_ort]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(term))
  );
}

export function sortLieferungenRows(rows, sortBy, sortDir) {
  const toComparable = (row, key) => {
    const value = row[key];
    if (key === "versanddatum") {
      return value ? new Date(value).getTime() : 0;
    }
    if (key === "lieferung_id" || key === "bestellung_id") {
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
