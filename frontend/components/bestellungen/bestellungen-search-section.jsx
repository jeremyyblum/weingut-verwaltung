"use client";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function BestellungenSearchSection({ action, search, onSearchChange }) {
  return (
    <Card className="mb-6">
      <CardHeader>
        <CardTitle>Suche und Aktionen</CardTitle>
        <CardDescription>Filter über Kunde, E-Mail, Wein, Status oder Lieferadresse.</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4 md:grid-cols-[minmax(0,1fr)_auto] md:items-end">
          <div>
            <Label>Suchbegriff</Label>
            <Input value={search} onChange={(event) => onSearchChange(event.target.value)} placeholder="z. B. Max Beispiel oder Riesling" />
          </div>
          <div className="flex items-end gap-2">{action}</div>
        </div>
      </CardContent>
    </Card>
  );
}
