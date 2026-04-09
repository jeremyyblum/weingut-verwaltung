"use client";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

export function LieferungFormDialog({
  bestellungOptions,
  dialogError,
  formState,
  isOpen,
  isSaving,
  lagerOptions,
  onCreate,
  onFormChange,
  onLagerFieldChange,
  onOpenChange,
}) {
  const inputClassName = "mt-2";

  return (
    <Dialog open={isOpen} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Neue Lieferung</DialogTitle>
          <DialogDescription>Bestellung auswählen und Versandlager festlegen.</DialogDescription>
        </DialogHeader>

        <div className="grid gap-4">
          {dialogError ? (
            <Alert variant="destructive">
              <AlertDescription>{dialogError}</AlertDescription>
            </Alert>
          ) : null}

          <div className="grid gap-2">
            <Label htmlFor="lieferung-bestellung">Bestellung</Label>
            <Select value={formState.bestellung_id || undefined} onValueChange={(value) => onFormChange("bestellung_id", value)}>
              <SelectTrigger id="lieferung-bestellung" className={inputClassName}>
                <SelectValue placeholder="Bitte wählen" />
              </SelectTrigger>
              <SelectContent>
                {bestellungOptions.map((bestellung) => (
                  <SelectItem key={bestellung.id} value={String(bestellung.id)}>
                    {bestellung.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div className="grid gap-3">
            <div className="grid gap-2">
              <Label htmlFor="lieferung-lager">Versandlager</Label>
              {!formState.create_lager ? (
                <Select value={formState.lager_id || undefined} onValueChange={(value) => onFormChange("lager_id", value)}>
                  <SelectTrigger id="lieferung-lager" className={inputClassName}>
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
              ) : null}
            </div>

            <label className="flex items-center gap-2 text-sm">
              <Checkbox
                checked={formState.create_lager}
                onCheckedChange={(checked) => {
                  const nextChecked = Boolean(checked);
                  onFormChange("create_lager", nextChecked);
                  if (nextChecked) {
                    onFormChange("lager_id", "");
                  }
                }}
              />
              Neues Lager direkt anlegen
            </label>
          </div>

          {formState.create_lager ? (
            <div className="grid gap-3 rounded-md border p-4">
              <div className="grid gap-2">
                <Label htmlFor="lager-name">Lagername</Label>
                <Input id="lager-name" className={inputClassName} value={formState.lager.name} onChange={(event) => onLagerFieldChange("name", event.target.value)} />
              </div>

              <div className="grid gap-2">
                <Label htmlFor="lager-strasse">Straße</Label>
                <Input id="lager-strasse" className={inputClassName} value={formState.lager.strasse} onChange={(event) => onLagerFieldChange("strasse", event.target.value)} />
              </div>

              <div className="grid gap-3 md:grid-cols-3">
                <div className="grid gap-2">
                  <Label htmlFor="lager-plz">PLZ</Label>
                  <Input id="lager-plz" className={inputClassName} value={formState.lager.plz} onChange={(event) => onLagerFieldChange("plz", event.target.value)} />
                </div>

                <div className="grid gap-2">
                  <Label htmlFor="lager-stadt">Stadt</Label>
                  <Input id="lager-stadt" className={inputClassName} value={formState.lager.stadt} onChange={(event) => onLagerFieldChange("stadt", event.target.value)} />
                </div>

                <div className="grid gap-2">
                  <Label htmlFor="lager-land">Land</Label>
                  <Input id="lager-land" className={inputClassName} value={formState.lager.land} onChange={(event) => onLagerFieldChange("land", event.target.value)} />
                </div>
              </div>
            </div>
          ) : null}

          <Button type="button" onClick={onCreate} disabled={isSaving}>
            {isSaving ? "Speichere..." : "Lieferung speichern"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
