"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import {
  API_BASE,
  createBestellungItem,
  createInitialFormState,
  filterBestellungenRows,
  formatDate,
  formatServerError,
  getAvailableWinesForSelectedLager,
  sortBestellungenRows,
  validateBestellungForm,
} from "@/components/bestellungen/helpers";
import { BestellungenFormDialog } from "@/components/bestellungen/bestellungen-form-dialog";
import { BestellungenListSection } from "@/components/bestellungen/bestellungen-list-section";
import { BestellungenSearchSection } from "@/components/bestellungen/bestellungen-search-section";
import { Button } from "@/components/ui/button";
import { requestJson } from "@/lib/api";

export default function BestellungenPage() {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");
  const [dialogError, setDialogError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [itemErrors, setItemErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState("");
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [kundenOptions, setKundenOptions] = useState([]);
  const [weineOptions, setWeineOptions] = useState([]);
  const [lagerOptions, setLagerOptions] = useState([]);
  const [formState, setFormState] = useState(createInitialFormState());
  const [isSaving, setIsSaving] = useState(false);
  const [deletingOrderId, setDeletingOrderId] = useState(null);

  const availableWinesForSelectedLager = useMemo(
    () => getAvailableWinesForSelectedLager(weineOptions, formState.lager_id),
    [weineOptions, formState.lager_id]
  );

  const availableWineIds = useMemo(
    () => new Set(availableWinesForSelectedLager.map((wein) => String(wein.id))),
    [availableWinesForSelectedLager]
  );

  const filteredRows = useMemo(() => filterBestellungenRows(rows, search), [rows, search]);
  const sortedRows = useMemo(() => sortBestellungenRows(filteredRows, "bestellung_id", "desc"), [filteredRows]);
  const hasInlineErrors = Object.keys(fieldErrors).length > 0 || Object.keys(itemErrors).length > 0;

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const [data, meta] = await Promise.all([
        requestJson(`${API_BASE}/views/bestellungen-uebersicht`),
        requestJson(`${API_BASE}/meta/bestellung-form`),
      ]);

      setRows(Array.isArray(data) ? data : []);
      setKundenOptions(Array.isArray(meta?.kunden) ? meta.kunden : []);
      setWeineOptions(Array.isArray(meta?.weine) ? meta.weine : []);
      setLagerOptions(Array.isArray(meta?.lager) ? meta.lager : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function resetDialogState() {
    setDialogError("");
    setFieldErrors({});
    setItemErrors({});
  }

  function resetFormDialog() {
    setFormState(createInitialFormState());
    resetDialogState();
  }

  function clearFieldError(key) {
    setFieldErrors((prev) => {
      if (!prev[key]) {
        return prev;
      }
      const next = { ...prev };
      delete next[key];
      return next;
    });
  }

  function setFormValue(key, value) {
    clearFieldError(key);
    setFormState((prev) => ({ ...prev, [key]: value }));
  }

  function setKundeValue(key, value) {
    clearFieldError(`kunde_${key}`);
    setFormState((prev) => ({
      ...prev,
      kunde: { ...prev.kunde, [key]: value },
    }));
  }

  function applyCustomerAddress(selectedKundeId = formState.kunde_id) {
    if (formState.create_kunde) {
      setFormState((prev) => ({
        ...prev,
        strasse: prev.kunde.strasse || "",
        plz: prev.kunde.plz || "",
        stadt: prev.kunde.stadt || "",
        land: prev.kunde.land || "Deutschland",
      }));
      clearFieldError("strasse");
      clearFieldError("plz");
      clearFieldError("stadt");
      clearFieldError("land");
      return;
    }

    const selectedCustomer = kundenOptions.find((kunde) => String(kunde.id) === String(selectedKundeId));
    if (!selectedCustomer) {
      setDialogError("Bitte zuerst einen Kunden auswählen oder anlegen.");
      return;
    }

    const adresse = selectedCustomer.adresse || {};
    setFormState((prev) => ({
      ...prev,
      strasse: adresse.strasse || "",
      plz: adresse.plz || "",
      stadt: adresse.stadt || "",
      land: adresse.land || "Deutschland",
    }));
    clearFieldError("strasse");
    clearFieldError("plz");
    clearFieldError("stadt");
    clearFieldError("land");
  }

  function handleDialogOpenChange(open) {
    setIsDialogOpen(open);
    if (!open) {
      resetFormDialog();
    }
  }

  function handleCreateKundeChange(checked) {
    setFormState((prev) => ({
      ...prev,
      create_kunde: Boolean(checked),
      kunde_id: checked ? "" : prev.kunde_id,
    }));
  }

  function handleKundeSelection(nextKundeId) {
    clearFieldError("kunde_id");
    setFormState((prev) => ({ ...prev, kunde_id: nextKundeId }));
    if (formState.lieferadresse_wie_kunde) {
      applyCustomerAddress(nextKundeId);
    }
  }

  function handleUseCustomerAddress(checked) {
    setFormState((prev) => ({
      ...prev,
      lieferadresse_wie_kunde: checked,
    }));

    if (checked) {
      applyCustomerAddress();
    }
  }

  function handleAdresseChange(key, value) {
    setFormValue(key, value);
  }

  function handleItemChange(index, key, value) {
    setItemErrors((prev) => {
      if (!(index in prev)) {
        return prev;
      }

      const next = { ...prev };
      const current = { ...(next[index] || {}) };
      delete current[key];

      if (Object.keys(current).length === 0) {
        delete next[index];
      } else {
        next[index] = current;
      }

      return next;
    });

    setFormState((prev) => {
      const nextItems = [...prev.items];
      const current = { ...nextItems[index], [key]: value };

      if (key === "wein_id" && !current.manuell_preis) {
        const wein = weineOptions.find((entry) => String(entry.id) === String(value));
        current.stueckpreis = wein ? Number(wein.preis).toFixed(2) : "";
      }

      if (key === "manuell_preis" && !value) {
        const wein = weineOptions.find((entry) => String(entry.id) === String(current.wein_id));
        current.stueckpreis = wein ? Number(wein.preis).toFixed(2) : current.stueckpreis;
      }

      nextItems[index] = current;
      return { ...prev, items: nextItems };
    });
  }

  function handleLagerChange(nextLagerId) {
    resetDialogState();
    clearFieldError("lager_id");
    setFormState((prev) => ({
      ...prev,
      lager_id: nextLagerId,
      items: prev.items.map((item) => {
        const wein = weineOptions.find((entry) => String(entry.id) === String(item.wein_id));
        const stock = (wein?.lagerbestaende || []).find((bestand) => String(bestand.lager_id) === String(nextLagerId));
        if (!item.wein_id || stock) {
          return item;
        }
        return { ...item, wein_id: "", stueckpreis: item.manuell_preis ? item.stueckpreis : "" };
      }),
    }));
  }

  function addItem() {
    setFormState((prev) => ({
      ...prev,
      items: [...prev.items, createBestellungItem()],
    }));
  }

  function removeItem(index) {
    setFormState((prev) => {
      if (prev.items.length <= 1) {
        return prev;
      }

      return {
        ...prev,
        items: prev.items.filter((_, itemIndex) => itemIndex !== index),
      };
    });

    setItemErrors((prev) => {
      const next = {};
      Object.entries(prev).forEach(([key, value]) => {
        const numericKey = Number(key);
        if (numericKey < index) next[numericKey] = value;
        if (numericKey > index) next[numericKey - 1] = value;
      });
      return next;
    });
  }

  async function handleCreate() {
    resetDialogState();

    const validation = validateBestellungForm(formState, availableWineIds, weineOptions);
    setFieldErrors(validation.fieldErrors);
    setItemErrors(validation.itemErrors);

    if (Object.keys(validation.fieldErrors).length > 0 || Object.keys(validation.itemErrors).length > 0) {
      setDialogError("Bitte prüfe die markierten Felder.");
      return;
    }

    setIsSaving(true);
    try {
      await requestJson(`${API_BASE}/operations/bestellung-komplett`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...formState,
          kunde_id: formState.create_kunde ? "" : formState.kunde_id,
          items: formState.items.map((item) => ({
            wein_id: item.wein_id,
            quantitaet: item.quantitaet,
            stueckpreis: item.stueckpreis,
          })),
        }),
      });

      await loadData();
      setIsDialogOpen(false);
      resetFormDialog();
    } catch (err) {
      const formatted = formatServerError(err);
      setDialogError(formatted?.message || err.message);

      if (formatted?.details?.position) {
        const itemIndex = Number(formatted.details.position) - 1;
        if (itemIndex >= 0) {
          setItemErrors((prev) => ({
            ...prev,
            [itemIndex]: {
              ...(prev[itemIndex] || {}),
              quantitaet:
                formatted.code === "missing_stock"
                  ? "Im gewählten Lager nicht verfügbar."
                  : formatted.code === "insufficient_stock"
                    ? `Nur ${formatted.details.verfügbar} im Lager verfügbar.`
                    : formatted.message,
            },
          }));
        }
      }
    } finally {
      setIsSaving(false);
    }
  }

  async function handleDeleteOrder(bestellungId) {
    const confirmed = window.confirm(`Bestellung ${bestellungId} wirklich löschen? Zugehörige Positionen und Lieferungen werden ebenfalls entfernt.`);
    if (!confirmed) {
      return;
    }

    setError("");
    setDeletingOrderId(bestellungId);
    try {
      await requestJson(`${API_BASE}/bestellungen/${bestellungId}`, { method: "DELETE" });
      await loadData();
    } catch (err) {
      setError(err.message);
    } finally {
      setDeletingOrderId(null);
    }
  }

  return (
    <>
      <p className="mb-4">
        <Link className="text-primary underline" href="/">
          Zur Übersicht
        </Link>
      </p>

      <div className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">Bestellungen</h1>
        <p className="mt-2 text-muted-foreground">Kunden, Lieferadressen und Weinpositionen im Blick.</p>
      </div>

      <BestellungenSearchSection
        search={search}
        onSearchChange={setSearch}
        action={
          <>
            <Button type="button" onClick={() => setIsDialogOpen(true)}>
              + Neue Bestellung
            </Button>
            <BestellungenFormDialog
              availableWinesForSelectedLager={availableWinesForSelectedLager}
              dialogError={dialogError}
              fieldErrors={fieldErrors}
              formState={formState}
              hasInlineErrors={hasInlineErrors}
              isOpen={isDialogOpen}
              isSaving={isSaving}
              itemErrors={itemErrors}
              kundenOptions={kundenOptions}
              lagerOptions={lagerOptions}
              onAdresseChange={handleAdresseChange}
              onAddItem={addItem}
              onCreateKundeChange={(checked) => handleCreateKundeChange(Boolean(checked))}
              onKundeChange={setKundeValue}
              onKundeSelection={handleKundeSelection}
              onLagerChange={handleLagerChange}
              onOpenChange={handleDialogOpenChange}
              onRemoveItem={removeItem}
              onSave={handleCreate}
              onUseCustomerAddressChange={(checked) => handleUseCustomerAddress(Boolean(checked))}
              onItemChange={handleItemChange}
              weineOptions={weineOptions}
            />
          </>
        }
      />

      <BestellungenListSection
        deletingOrderId={deletingOrderId}
        error={error}
        formatDate={formatDate}
        loading={loading}
        onDeleteOrder={handleDeleteOrder}
        onReload={loadData}
        rows={sortedRows}
      />
    </>
  );
}

