"use client";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function LieferungenSearchSection({ action, search, onSearchChange }) {
  return (
    <Card className="mb-6">
      <CardHeader>
        <CardTitle>Suche & Aktionen</CardTitle>
        <CardDescription>Filter über Lieferstatus, Bestellstatus, Zieladresse oder Lager.</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <Label>Suchbegriff</Label>
            <Input value={search} onChange={(event) => onSearchChange(event.target.value)} placeholder="z. B. versendet" />
          </div>
          <div className="flex items-end gap-2">{action}</div>
        </div>
      </CardContent>
    </Card>
  );
}
