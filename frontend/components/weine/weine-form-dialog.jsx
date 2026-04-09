"use client";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

export function WeineFormDialog({
  availableRebsorten,
  dialogError,
  fieldErrors,
  formState,
  isOpen,
  lagerOptions,
  onCheckedChange,
  onInputChange,
  onOpenChange,
  onSave,
  regionOptions,
}) {
  const inputClassName = "mt-2";
  const selectTriggerClassName = (hasError) => `mt-2 ${hasError ? "border-destructive focus:ring-destructive" : ""}`;

  return (
    <Dialog open={isOpen} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Wein mit Bestand anlegen</DialogTitle>
        </DialogHeader>

        <div className="grid gap-3">
          {dialogError ? (
            <Alert variant="destructive">
              <AlertDescription>{dialogError}</AlertDescription>
            </Alert>
          ) : null}

          <div>
            <Label htmlFor="wein-name">Name</Label>
            <Input id="wein-name" className={inputClassName} value={formState.name} onChange={(event) => onInputChange("name", event.target.value)} />
            {fieldErrors.name ? <p className="text-xs text-destructive">{fieldErrors.name}</p> : null}
          </div>

          <div>
            <Label>Rebsorte</Label>
            {formState.create_rebsorte_if_missing ? (
              <Input
                className={inputClassName}
                value={formState.rebsorte}
                onChange={(event) => onInputChange("rebsorte", event.target.value)}
                placeholder="z. B. Auxerrois"
              />
            ) : (
              <Select value={formState.rebsorte || undefined} onValueChange={(value) => onInputChange("rebsorte", value)}>
                <SelectTrigger className={selectTriggerClassName(fieldErrors.rebsorte)}>
                  <SelectValue placeholder="Rebsorte auswählen" />
                </SelectTrigger>
                <SelectContent>
                  {availableRebsorten.map((rebsorte) => (
                    <SelectItem key={rebsorte} value={rebsorte}>
                      {rebsorte}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
            {fieldErrors.rebsorte ? <p className="text-xs text-destructive">{fieldErrors.rebsorte}</p> : null}
          </div>

          <label className="flex items-center gap-2 text-sm">
            <Checkbox checked={formState.create_rebsorte_if_missing} onCheckedChange={(checked) => onCheckedChange("create_rebsorte_if_missing", checked)} />
            Neue Rebsorte anlegen, falls sie noch nicht existiert
          </label>

          <div>
            <Label htmlFor="wein-jahrgang">Jahrgang</Label>
            <Input
              id="wein-jahrgang"
              className={inputClassName}
              type="number"
              value={formState.jahrgang}
              onChange={(event) => onInputChange("jahrgang", event.target.value)}
              placeholder="z. B. 2022"
            />
            {fieldErrors.jahrgang ? <p className="text-xs text-destructive">{fieldErrors.jahrgang}</p> : null}
          </div>

          <div>
            <Label htmlFor="wein-alkohol">Alkoholgehalt</Label>
            <Input
              id="wein-alkohol"
              className={inputClassName}
              type="number"
              step="0.1"
              value={formState.alkoholgehalt}
              onChange={(event) => onInputChange("alkoholgehalt", event.target.value)}
              placeholder="z. B. 12.5"
            />
            <p className="text-xs text-muted-foreground">Nur Zahl eingeben, ohne %.</p>
            {fieldErrors.alkoholgehalt ? <p className="text-xs text-destructive">{fieldErrors.alkoholgehalt}</p> : null}
          </div>

          <div>
            <Label htmlFor="wein-preis">Preis</Label>
            <Input
              id="wein-preis"
              className={inputClassName}
              type="number"
              step="0.01"
              value={formState.preis}
              onChange={(event) => onInputChange("preis", event.target.value)}
              placeholder="z. B. 11.90"
            />
            <p className="text-xs text-muted-foreground">Nur Zahl eingeben, ohne EUR.</p>
            {fieldErrors.preis ? <p className="text-xs text-destructive">{fieldErrors.preis}</p> : null}
          </div>

          <div>
            <Label>{formState.create_region_if_missing ? "Regionsname" : "Region"}</Label>
            {formState.create_region_if_missing ? (
              <Input
                className={inputClassName}
                value={formState.region_name}
                onChange={(event) => onInputChange("region_name", event.target.value)}
                placeholder="z. B. Rheingau"
              />
            ) : (
              <Select value={formState.region_name || undefined} onValueChange={(value) => onInputChange("region_name", value)}>
                <SelectTrigger className={selectTriggerClassName(fieldErrors.region_name)}>
                  <SelectValue placeholder="Region auswählen" />
                </SelectTrigger>
                <SelectContent>
                  {regionOptions.map((region) => (
                    <SelectItem key={region.id} value={region.name}>
                      {region.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
            {fieldErrors.region_name ? <p className="text-xs text-destructive">{fieldErrors.region_name}</p> : null}
          </div>

          <label className="flex items-center gap-2 text-sm">
            <Checkbox checked={formState.create_region_if_missing} onCheckedChange={(checked) => onCheckedChange("create_region_if_missing", checked)} />
            Neue Region anlegen, falls sie noch nicht existiert
          </label>

          {formState.create_region_if_missing ? (
            <div className="grid gap-3 rounded-md border p-3">
              <div>
                <Label htmlFor="region-land">Region Land</Label>
                <Input
                  id="region-land"
                  className={inputClassName}
                  value={formState.region_land}
                  onChange={(event) => onInputChange("region_land", event.target.value)}
                  placeholder="z. B. Deutschland"
                />
                <p className="text-xs text-muted-foreground">Pflichtfeld für neue Regionen.</p>
                {fieldErrors.region_land ? <p className="text-xs text-destructive">{fieldErrors.region_land}</p> : null}
              </div>

              <div>
                <Label htmlFor="region-subregion">Region Subregion (optional)</Label>
                <Input
                  id="region-subregion"
                  className={inputClassName}
                  value={formState.region_subregion}
                  onChange={(event) => onInputChange("region_subregion", event.target.value)}
                  placeholder="z. B. Rüdesheim"
                />
              </div>

              <div>
                <Label htmlFor="region-beschreibung">Region Beschreibung (optional)</Label>
                <Input
                  id="region-beschreibung"
                  className={inputClassName}
                  value={formState.region_beschreibung}
                  onChange={(event) => onInputChange("region_beschreibung", event.target.value)}
                />
              </div>
            </div>
          ) : null}

          <div>
            <Label>Lager</Label>
            <Select value={formState.lager_name || undefined} onValueChange={(value) => onInputChange("lager_name", value)}>
              <SelectTrigger className={selectTriggerClassName(fieldErrors.lager_name)}>
                <SelectValue placeholder="Lager auswählen" />
              </SelectTrigger>
              <SelectContent>
                {lagerOptions.map((lager) => (
                  <SelectItem key={lager.id} value={lager.name}>
                    {lager.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {fieldErrors.lager_name ? <p className="text-xs text-destructive">{fieldErrors.lager_name}</p> : null}
          </div>

          <div>
            <Label htmlFor="wein-quantitaet">Quantität</Label>
            <Input
              id="wein-quantitaet"
              className={inputClassName}
              type="number"
              value={formState.quantitaet}
              onChange={(event) => onInputChange("quantitaet", event.target.value)}
            />
            {fieldErrors.quantitaet ? <p className="text-xs text-destructive">{fieldErrors.quantitaet}</p> : null}
          </div>

          <Button type="button" onClick={onSave}>
            Speichern
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
