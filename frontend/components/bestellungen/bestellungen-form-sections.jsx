"use client";

import { BESTELLUNG_INPUT_CLASS_NAME, formatCurrency, getWineById, getWineStockForSelectedLager, selectClass } from "@/components/bestellungen/helpers";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

export function BestellungenKundeSection({
  fieldErrors,
  formState,
  kundenOptions,
  onCreateKundeChange,
  onKundeChange,
  onKundeSelection,
}) {
  return (
    <>
      <div>
        <Label>Kunde</Label>
        {!formState.create_kunde ? (
          <Select value={formState.kunde_id} onValueChange={onKundeSelection}>
            <SelectTrigger className={selectClass(Boolean(fieldErrors.kunde_id))}>
              <SelectValue placeholder="Bitte wählen" />
            </SelectTrigger>
            <SelectContent>
              {kundenOptions.map((kunde) => (
                <SelectItem key={kunde.id} value={String(kunde.id)}>
                  {kunde.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        ) : null}
        {fieldErrors.kunde_id ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_id}</p> : null}
        <label className="mt-3 flex items-center gap-2 text-sm">
          <Checkbox checked={formState.create_kunde} onCheckedChange={onCreateKundeChange} />
          Neuen Kunden direkt anlegen
        </label>
      </div>

      {formState.create_kunde ? (
        <div className="grid gap-2 rounded-md border p-3">
          <div className="grid gap-2 md:grid-cols-2">
            <div>
              <Label>Vorname</Label>
              <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.kunde_vorname ? "border-destructive" : ""}`} value={formState.kunde.vorname} onChange={(event) => onKundeChange("vorname", event.target.value)} />
              {fieldErrors.kunde_vorname ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_vorname}</p> : null}
            </div>
            <div>
              <Label>Nachname</Label>
              <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.kunde_nachname ? "border-destructive" : ""}`} value={formState.kunde.nachname} onChange={(event) => onKundeChange("nachname", event.target.value)} />
              {fieldErrors.kunde_nachname ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_nachname}</p> : null}
            </div>
          </div>

          <div>
            <Label>E-Mail</Label>
            <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.kunde_email ? "border-destructive" : ""}`} value={formState.kunde.email} onChange={(event) => onKundeChange("email", event.target.value)} />
            {fieldErrors.kunde_email ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_email}</p> : null}
          </div>

          <div>
            <Label>Telefon (optional)</Label>
            <Input className={BESTELLUNG_INPUT_CLASS_NAME} value={formState.kunde.telefonnummer} onChange={(event) => onKundeChange("telefonnummer", event.target.value)} />
          </div>

          <div>
            <Label>Straße</Label>
            <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.kunde_strasse ? "border-destructive" : ""}`} value={formState.kunde.strasse} onChange={(event) => onKundeChange("strasse", event.target.value)} />
            {fieldErrors.kunde_strasse ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_strasse}</p> : null}
          </div>

          <div className="grid gap-2 md:grid-cols-3">
            <div>
              <Label>PLZ</Label>
              <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.kunde_plz ? "border-destructive" : ""}`} value={formState.kunde.plz} onChange={(event) => onKundeChange("plz", event.target.value)} />
              {fieldErrors.kunde_plz ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_plz}</p> : null}
            </div>
            <div>
              <Label>Stadt</Label>
              <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.kunde_stadt ? "border-destructive" : ""}`} value={formState.kunde.stadt} onChange={(event) => onKundeChange("stadt", event.target.value)} />
              {fieldErrors.kunde_stadt ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_stadt}</p> : null}
            </div>
            <div>
              <Label>Land</Label>
              <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.kunde_land ? "border-destructive" : ""}`} value={formState.kunde.land} onChange={(event) => onKundeChange("land", event.target.value)} />
              {fieldErrors.kunde_land ? <p className="mt-1 text-xs text-destructive">{fieldErrors.kunde_land}</p> : null}
            </div>
          </div>
        </div>
      ) : null}
    </>
  );
}

export function BestellungenLieferadresseSection({
  fieldErrors,
  formState,
  lagerOptions,
  onAdresseChange,
  onLagerChange,
  onUseCustomerAddressChange,
}) {
  return (
    <>
      <div className="grid gap-3 md:grid-cols-[1.2fr_1fr] md:items-start">
        <div>
          <Label>Lieferadresse</Label>
          <Input
            className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.strasse ? "border-destructive" : ""}`}
            value={formState.strasse}
            disabled={formState.lieferadresse_wie_kunde}
            onChange={(event) => onAdresseChange("strasse", event.target.value)}
          />
          <label className="mt-2 flex items-center gap-2 text-sm text-muted-foreground">
            <Checkbox checked={formState.lieferadresse_wie_kunde} onCheckedChange={onUseCustomerAddressChange} />
            Kundenadresse übernehmen
          </label>
          {fieldErrors.strasse ? <p className="mt-1 text-xs text-destructive">{fieldErrors.strasse}</p> : null}
        </div>

        <div>
          <Label>Versandlager</Label>
          <Select value={formState.lager_id} onValueChange={onLagerChange}>
            <SelectTrigger className={selectClass(Boolean(fieldErrors.lager_id))}>
              <SelectValue placeholder="Bitte wählen" />
            </SelectTrigger>
            <SelectContent>
              {lagerOptions.map((lager) => (
                <SelectItem key={lager.id} value={String(lager.id)}>
                  {lager.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <div className="mt-2 min-h-5 text-sm text-muted-foreground">
            {formState.lager_id ? "Das ausgewählte Lager gilt für die gesamte Bestellung." : ""}
          </div>
          {fieldErrors.lager_id ? <p className="mt-1 text-xs text-destructive">{fieldErrors.lager_id}</p> : null}
        </div>
      </div>

      <div className="grid gap-2 md:grid-cols-3">
        <div>
          <Label>PLZ</Label>
          <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.plz ? "border-destructive" : ""}`} value={formState.plz} disabled={formState.lieferadresse_wie_kunde} onChange={(event) => onAdresseChange("plz", event.target.value)} />
          {fieldErrors.plz ? <p className="mt-1 text-xs text-destructive">{fieldErrors.plz}</p> : null}
        </div>
        <div>
          <Label>Stadt</Label>
          <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.stadt ? "border-destructive" : ""}`} value={formState.stadt} disabled={formState.lieferadresse_wie_kunde} onChange={(event) => onAdresseChange("stadt", event.target.value)} />
          {fieldErrors.stadt ? <p className="mt-1 text-xs text-destructive">{fieldErrors.stadt}</p> : null}
        </div>
        <div>
          <Label>Land</Label>
          <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${fieldErrors.land ? "border-destructive" : ""}`} value={formState.land} disabled={formState.lieferadresse_wie_kunde} onChange={(event) => onAdresseChange("land", event.target.value)} />
          {fieldErrors.land ? <p className="mt-1 text-xs text-destructive">{fieldErrors.land}</p> : null}
        </div>
      </div>
    </>
  );
}

export function BestellungenPositionenSection({
  availableWinesForSelectedLager,
  formState,
  itemErrors,
  onAddItem,
  onItemChange,
  onRemoveItem,
  weineOptions,
}) {
  return (
    <div className="rounded-md border p-3">
      <div className="mb-3 flex items-center justify-between">
        <div>
          <Label>Wein-Positionen</Label>
          <p className="mt-1 text-xs text-muted-foreground">
            {formState.lager_id
              ? `${availableWinesForSelectedLager.length} verfügbare Weine im gewählten Lager`
              : "Bitte zuerst ein Versandlager wählen"}
          </p>
        </div>
        <Button type="button" variant="secondary" size="sm" onClick={onAddItem}>
          + Position
        </Button>
      </div>

      <div className="grid gap-3">
        {formState.items.map((item, index) => {
          const currentItemErrors = itemErrors[index] || {};
          const stock = getWineStockForSelectedLager(weineOptions, formState.lager_id, item.wein_id);
          const selectedWein = getWineById(weineOptions, item.wein_id);

          return (
            <div key={index} className="rounded-md border p-3">
              <div className="mb-2 text-xs text-muted-foreground">Position {index + 1}</div>

              <div>
                <Label>Wein</Label>
                <Select value={item.wein_id} onValueChange={(value) => onItemChange(index, "wein_id", value)} disabled={!formState.lager_id}>
                  <SelectTrigger className={selectClass(Boolean(currentItemErrors.wein_id))}>
                    <SelectValue placeholder={formState.lager_id ? "Bitte wählen" : "Erst Versandlager wählen"} />
                  </SelectTrigger>
                  <SelectContent>
                    {availableWinesForSelectedLager.map((wein) => (
                      <SelectItem key={wein.id} value={String(wein.id)}>
                        {wein.name} ({wein.rebsorte})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>

                {item.wein_id ? (
                  <div className="mt-2 grid gap-2 rounded-md bg-muted/40 px-3 py-2 text-xs text-muted-foreground md:grid-cols-3">
                    <div>
                      <span className="font-medium text-foreground">Rebsorte:</span> {selectedWein?.rebsorte || "-"}
                    </div>
                    <div>
                      <span className="font-medium text-foreground">Standardpreis:</span> {selectedWein ? formatCurrency(selectedWein.preis) : "-"}
                    </div>
                    <div>
                      <span className="font-medium text-foreground">Bestand:</span> {stock ? stock.quantitaet : "-"}
                    </div>
                  </div>
                ) : null}

                {currentItemErrors.wein_id ? <p className="mt-1 text-xs text-destructive">{currentItemErrors.wein_id}</p> : null}
              </div>

              <div className="mt-2 grid gap-2 md:grid-cols-2">
                <div>
                  <Label>Menge</Label>
                  <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${currentItemErrors.quantitaet ? "border-destructive" : ""}`} type="number" min="1" value={item.quantitaet} onChange={(event) => onItemChange(index, "quantitaet", event.target.value)} />
                  {stock ? <p className="mt-1 text-xs text-muted-foreground">Im Lager verfügbar: {stock.quantitaet}</p> : null}
                  {currentItemErrors.quantitaet ? <p className="mt-1 text-xs text-destructive">{currentItemErrors.quantitaet}</p> : null}
                </div>

                <div>
                  <Label>Stückpreis</Label>
                  <Input className={`${BESTELLUNG_INPUT_CLASS_NAME} ${currentItemErrors.stueckpreis ? "border-destructive" : ""}`} type="number" step="0.01" value={item.stueckpreis} disabled={!item.manuell_preis} onChange={(event) => onItemChange(index, "stueckpreis", event.target.value)} />
                  <label className="mt-2 flex items-center gap-2 text-xs">
                    <Checkbox checked={item.manuell_preis} onCheckedChange={(checked) => onItemChange(index, "manuell_preis", Boolean(checked))} />
                    Preis manuell anpassen (z. B. Rabatt)
                  </label>
                  {!item.manuell_preis ? (
                    <p className="text-xs text-muted-foreground">
                      Standardpreis aus Weindaten: {selectedWein ? formatCurrency(selectedWein.preis) : "-"}
                    </p>
                  ) : null}
                  {currentItemErrors.stueckpreis ? <p className="mt-1 text-xs text-destructive">{currentItemErrors.stueckpreis}</p> : null}
                </div>
              </div>

              <div className="mt-2">
                <Button type="button" variant="secondary" size="sm" onClick={() => onRemoveItem(index)}>
                  Position entfernen
                </Button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
