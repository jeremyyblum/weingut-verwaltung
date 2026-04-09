"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import { LieferungFormDialog } from "@/components/lieferungen/lieferungen-form-dialog";
import {
  createInitialDeliveryFormState,
  DEFAULT_DELIVERY_STATUS_OPTIONS,
  DELIVERY_LIFECYCLE_RANK,
  filterLieferungenRows,
  formatDeliveryDate,
  sortLieferungenRows,
} from "@/components/lieferungen/helpers";
import { LieferungenListSection } from "@/components/lieferungen/lieferungen-list-section";
import { LieferungenSearchSection } from "@/components/lieferungen/lieferungen-search-section";
import { requestJson } from "@/lib/api";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:5000/api";

export default function LieferungenPage() {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");
  const [dialogError, setDialogError] = useState("");
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState("lieferung_id");
  const [sortDir, setSortDir] = useState("desc");
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [bestellungOptions, setBestellungOptions] = useState([]);
  const [lagerOptions, setLagerOptions] = useState([]);
  const [lieferStatusOptions, setLieferStatusOptions] = useState(DEFAULT_DELIVERY_STATUS_OPTIONS);
  const [formState, setFormState] = useState(createInitialDeliveryFormState());
  const [isSaving, setIsSaving] = useState(false);
  const [updatingId, setUpdatingId] = useState(null);
  const [deletingLieferungId, setDeletingLieferungId] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const [data, meta] = await Promise.all([
        requestJson(`${API_BASE}/views/lieferungen-uebersicht`),
        requestJson(`${API_BASE}/meta/lieferung-form`),
      ]);
      setRows(Array.isArray(data) ? data : []);
      setBestellungOptions(Array.isArray(meta?.bestellungen) ? meta.bestellungen : []);
      setLagerOptions(Array.isArray(meta?.lager) ? meta.lager : []);
      setLieferStatusOptions(Array.isArray(meta?.liefer_status) ? meta.liefer_status : DEFAULT_DELIVERY_STATUS_OPTIONS);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleCreate() {
    setDialogError("");
    setIsSaving(true);
    try {
      await requestJson(`${API_BASE}/operations/lieferung-anlegen`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          bestellung_id: formState.bestellung_id,
          lager_id: formState.lager_id,
          create_lager: formState.create_lager,
          lager: formState.lager,
        }),
      });
      await loadData();
      setIsDialogOpen(false);
      setFormState(createInitialDeliveryFormState());
    } catch (err) {
      setDialogError(err.message);
    } finally {
      setIsSaving(false);
    }
  }

  function toggleSort(key) {
    if (sortBy === key) {
      setSortDir((prevDir) => (prevDir === "asc" ? "desc" : "asc"));
      return;
    }
    setSortBy(key);
    setSortDir("asc");
  }

  async function changeDeliveryStatus(row, nextStatus) {
    if (!nextStatus || nextStatus === row.lieferstatus) {
      return;
    }

    const currentStatus = String(row.lieferstatus || "").toLowerCase();
    const nextNormalized = String(nextStatus || "").toLowerCase();
    const currentRank = DELIVERY_LIFECYCLE_RANK[currentStatus] ?? 0;
    const nextRank = DELIVERY_LIFECYCLE_RANK[nextNormalized] ?? 0;

    if (nextRank < currentRank || nextNormalized === "retourniert") {
      const confirmed = window.confirm(
        `Statuswechsel von \"${currentStatus || "-"}\" zu \"${nextNormalized}\" kann kritisch sein. Trotzdem speichern?`
      );
      if (!confirmed) {
        return;
      }
    }

    setError("");
    setUpdatingId(row.lieferung_id);
    try {
      await requestJson(`${API_BASE}/operations/lieferung-status/${row.lieferung_id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: nextStatus }),
      });
      await loadData();
    } catch (err) {
      setError(err.message);
    } finally {
      setUpdatingId(null);
    }
  }

  async function handleDeleteLieferung(lieferungId) {
    const confirmed = window.confirm(`Lieferung ${lieferungId} wirklich löschen?`);
    if (!confirmed) {
      return;
    }

    setError("");
    setDeletingLieferungId(lieferungId);
    try {
      await requestJson(`${API_BASE}/lieferungen/${lieferungId}`, { method: "DELETE" });
      await loadData();
    } catch (err) {
      setError(err.message);
    } finally {
      setDeletingLieferungId(null);
    }
  }

  function setFormValue(key, value) {
    setFormState((prev) => ({ ...prev, [key]: value }));
  }

  function setLagerFieldValue(key, value) {
    setFormState((prev) => ({
      ...prev,
      lager: { ...prev.lager, [key]: value },
    }));
  }

  const filteredRows = useMemo(() => filterLieferungenRows(rows, search), [rows, search]);
  const sortedRows = useMemo(() => sortLieferungenRows(filteredRows, sortBy, sortDir), [filteredRows, sortBy, sortDir]);

  return (
    <>
      <p className="mb-4">
        <Link className="underline text-primary" href="/">
          ← Zur Übersicht
        </Link>
      </p>

      <div className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">Lieferungen</h1>
        <p className="mt-2 text-muted-foreground">Status der Lieferung, Zieladresse und Lagerquelle pro Bestellung.</p>
      </div>

      <LieferungenSearchSection
        search={search}
        onSearchChange={setSearch}
        action={
          <>
            <Button type="button" onClick={() => setIsDialogOpen(true)}>
              + Neue Lieferung
            </Button>
            <LieferungFormDialog
              bestellungOptions={bestellungOptions}
              dialogError={dialogError}
              formState={formState}
              isOpen={isDialogOpen}
              isSaving={isSaving}
              lagerOptions={lagerOptions}
              onCreate={handleCreate}
              onFormChange={setFormValue}
              onLagerFieldChange={setLagerFieldValue}
              onOpenChange={setIsDialogOpen}
            />
          </>
        }
      />

      <LieferungenListSection
        deletingLieferungId={deletingLieferungId}
        error={error}
        filteredCount={filteredRows.length}
        formatDate={formatDeliveryDate}
        lieferStatusOptions={lieferStatusOptions}
        loading={loading}
        onChangeStatus={changeDeliveryStatus}
        onDelete={handleDeleteLieferung}
        onToggleSort={toggleSort}
        rows={sortedRows}
        sortBy={sortBy}
        sortDir={sortDir}
        updatingId={updatingId}
      />
    </>
  );
}
