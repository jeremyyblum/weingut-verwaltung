"use client";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { BestellungenKundeSection, BestellungenLieferadresseSection, BestellungenPositionenSection } from "@/components/bestellungen/bestellungen-form-sections";

export function BestellungenFormDialog({
  availableWinesForSelectedLager,
  dialogError,
  fieldErrors,
  formState,
  hasInlineErrors,
  isOpen,
  isSaving,
  itemErrors,
  kundenOptions,
  lagerOptions,
  onAdresseChange,
  onAddItem,
  onCreateKundeChange,
  onKundeChange,
  onKundeSelection,
  onLagerChange,
  onOpenChange,
  onRemoveItem,
  onSave,
  onUseCustomerAddressChange,
  onItemChange,
  weineOptions,
}) {
  return (
    <Dialog open={isOpen} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[88vh] overflow-y-auto sm:max-w-5xl">
        <DialogHeader>
          <DialogTitle>Neue Bestellung</DialogTitle>
          <DialogDescription>Kunde, Lieferadresse, Versandlager und Positionen erfassen.</DialogDescription>
        </DialogHeader>

        <div className="grid gap-3">
          {dialogError ? (
            <Alert variant="destructive">
              <AlertDescription>{dialogError}</AlertDescription>
            </Alert>
          ) : null}

          <BestellungenKundeSection
            fieldErrors={fieldErrors}
            formState={formState}
            kundenOptions={kundenOptions}
            onCreateKundeChange={onCreateKundeChange}
            onKundeChange={onKundeChange}
            onKundeSelection={onKundeSelection}
          />

          <div>
            <Label>Bestellstatus</Label>
            <p className="mt-2 text-sm text-muted-foreground">
              Neue Bestellungen werden mit Status <strong>offen</strong> angelegt.
            </p>
          </div>

          <div>
            <Label>Bestelldatum</Label>
            <Input className="mt-2" type="date" value={formState.bestelldatum} onChange={(event) => onAdresseChange("bestelldatum", event.target.value)} />
          </div>

          <BestellungenLieferadresseSection
            fieldErrors={fieldErrors}
            formState={formState}
            lagerOptions={lagerOptions}
            onAdresseChange={onAdresseChange}
            onLagerChange={onLagerChange}
            onUseCustomerAddressChange={onUseCustomerAddressChange}
          />

          <BestellungenPositionenSection
            availableWinesForSelectedLager={availableWinesForSelectedLager}
            formState={formState}
            itemErrors={itemErrors}
            onAddItem={onAddItem}
            onItemChange={onItemChange}
            onRemoveItem={onRemoveItem}
            weineOptions={weineOptions}
          />

          <div className="flex flex-col gap-3 border-t pt-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="min-h-[2.5rem] flex-1">
              {(dialogError || hasInlineErrors) ? (
                <Alert variant="destructive">
                  <AlertDescription>{dialogError || "Bitte prüfe die markierten Felder."}</AlertDescription>
                </Alert>
              ) : null}
            </div>
            <div className="flex gap-2 sm:justify-end">
              <Button type="button" variant="secondary" onClick={() => onOpenChange(false)}>
                Abbrechen
              </Button>
              <Button type="button" onClick={onSave} disabled={isSaving}>
                {isSaving ? "Speichere..." : "Bestellung speichern"}
              </Button>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
