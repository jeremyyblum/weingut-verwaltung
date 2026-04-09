"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  API_BASE,
  createInitialWeinFormState,
  dedupeByName,
  filterWeineRows,
  getAvailableRebsorten,
  sortWeineRows,
  validateWeinForm,
} from "@/components/weine/helpers";
import { WeineFormDialog } from "@/components/weine/weine-form-dialog";
import { WeineListSection } from "@/components/weine/weine-list-section";
import { WeineSearchSection } from "@/components/weine/weine-search-section";
import { requestJson } from "@/lib/api";


export default function WeinePage() {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");
  const [dialogError, setDialogError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState("wein_id");
  const [sortDir, setSortDir] = useState("asc");
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [deletingWeinId, setDeletingWeinId] = useState(null);
  const [regionOptions, setRegionOptions] = useState([]);
  const [lagerOptions, setLagerOptions] = useState([]);
  const [formState, setFormState] = useState(createInitialWeinFormState());

  useEffect(() => {
    loadData();
  }, []);

  function setFormValue(key, value) {
    setFieldErrors((prev) => {
      if (!prev[key]) {
        return prev;
      }
      const next = { ...prev };
      delete next[key];
      return next;
    });

    setFormState((prev) => ({
      ...prev,
      [key]: value,
    }));
  }

  async function loadData() {
      setLoading(true);
      setError("");

      try {
        const data = await requestJson(`${API_BASE}/views/weine-uebersicht`);
        setRows(Array.isArray(data) ? data : []);

        let meta = null;
        try {
          meta = await requestJson(`${API_BASE}/meta/wein-form`);
        } catch {
          const [regionen, lager] = await Promise.all([
            requestJson(`${API_BASE}/regionen`),
            requestJson(`${API_BASE}/lager`),
          ]);
          meta = {
            regionen: (regionen || []).map((row) => ({ id: row.id, name: row.name })),
            lager: (lager || []).map((row) => ({ id: row.id, name: row.name })),
          };
        }

        setRegionOptions(dedupeByName(Array.isArray(meta?.regionen) ? meta.regionen : []));
        setLagerOptions(dedupeByName(Array.isArray(meta?.lager) ? meta.lager : []));
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
  }

  async function handleCreate() {
    setDialogError("");
    const { fieldErrors: nextFieldErrors, payload } = validateWeinForm(formState);
    setFieldErrors(nextFieldErrors);
    if (Object.keys(nextFieldErrors).length > 0) {
      return;
    }

    try {
      await requestJson(`${API_BASE}/operations/wein-mit-bestand`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      setIsDialogOpen(false);
      setFieldErrors({});
      setFormState(createInitialWeinFormState());
      await loadData();
    } catch (err) {
      setDialogError(err.message);
    }
  }

  async function handleDeleteWein(weinId, weinName) {
    const confirmed = window.confirm(`Wein "${weinName}" wirklich löschen? Zugehörige Lagerbestände werden ebenfalls entfernt.`);
    if (!confirmed) {
      return;
    }

    setError("");
    setDeletingWeinId(weinId);
    try {
      await requestJson(`${API_BASE}/weine/${weinId}`, { method: "DELETE" });
      await loadData();
    } catch (err) {
      setError(err.message);
    } finally {
      setDeletingWeinId(null);
    }
  }

  const filteredRows = useMemo(() => filterWeineRows(rows, search), [rows, search]);
  const availableRebsorten = useMemo(() => getAvailableRebsorten(rows, formState), [rows, formState]);

  function toggleSort(key) {
    if (sortBy === key) {
      setSortDir((prevDir) => (prevDir === "asc" ? "desc" : "asc"));
      return;
    }
    setSortBy(key);
    setSortDir("asc");
  }

  const sortedRows = useMemo(() => sortWeineRows(filteredRows, sortBy, sortDir), [filteredRows, sortBy, sortDir]);

  return (
    <>
      <p className="mb-4">
        <Link className="text-primary underline" href="/">
          ← Zur Übersicht
        </Link>
      </p>

      <div className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">Weine</h1>
        <p className="mt-2 text-muted-foreground">Welche Weine sind im System und wie ist der Bestand je Lager.</p>
      </div>

      <WeineSearchSection
        search={search}
        onSearchChange={setSearch}
        action={
          <>
            <Button type="button" onClick={() => setIsDialogOpen(true)}>
              + Wein hinzufügen
            </Button>
            <WeineFormDialog
              availableRebsorten={availableRebsorten}
              dialogError={dialogError}
              fieldErrors={fieldErrors}
              formState={formState}
              isOpen={isDialogOpen}
              lagerOptions={lagerOptions}
              onCheckedChange={(key, checked) => setFormValue(key, Boolean(checked))}
              onInputChange={setFormValue}
              onOpenChange={setIsDialogOpen}
              onSave={handleCreate}
              regionOptions={regionOptions}
            />
          </>
        }
      />

      <WeineListSection
        deletingWeinId={deletingWeinId}
        error={error}
        loading={loading}
        onDeleteWein={handleDeleteWein}
        onToggleSort={toggleSort}
        rows={sortedRows}
        sortBy={sortBy}
        sortDir={sortDir}
      />
    </>
  );
}
