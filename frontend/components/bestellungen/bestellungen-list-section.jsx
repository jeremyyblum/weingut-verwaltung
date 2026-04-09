"use client";

import { Trash2 } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { formatCurrency, statusClass } from "@/components/bestellungen/helpers";

function groupOrders(rows) {
  const groups = [];
  const orderMap = new Map();

  for (const row of rows) {
    const key = String(row.bestellung_id);

    if (!orderMap.has(key)) {
      const group = {
        bestellung_id: row.bestellung_id,
        bestelldatum: row.bestelldatum,
        bestellstatus: row.bestellstatus,
        kunde_name: row.kunde_name,
        kunde_email: row.kunde_email,
        kunde_adresse: row.kunde_adresse,
        lieferadresse: row.lieferadresse,
        items: [],
      };
      orderMap.set(key, group);
      groups.push(group);
    }

    orderMap.get(key).items.push({
      wein_id: row.wein_id,
      wein_name: row.wein_name,
      menge: row.menge,
      stueckpreis: row.stueckpreis,
      positionswert: row.positionswert,
    });
  }

  return groups;
}

export function BestellungenListSection({
  deletingOrderId,
  error,
  formatDate,
  loading,
  onDeleteOrder,
  onReload,
  rows,
}) {
  const groupedOrders = groupOrders(rows);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Bestellungen</CardTitle>
        <CardDescription>{loading ? "Lade Daten..." : `${groupedOrders.length} Bestellungen`}</CardDescription>
        {error ? (
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <p className="text-sm text-destructive">{error}</p>
            <Button type="button" variant="secondary" size="sm" onClick={onReload}>
              Neu laden
            </Button>
          </div>
        ) : null}
      </CardHeader>

      <CardContent className="space-y-4">
        {groupedOrders.map((order) => (
          <section key={order.bestellung_id} className="overflow-hidden rounded-lg border bg-card">
            <div className="flex items-start justify-between gap-4 border-b bg-muted/30 px-4 py-4">
              <div className="grid flex-1 gap-4 md:grid-cols-4">
                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground">Bestellung</p>
                  <p className="mt-1 text-lg font-semibold">#{order.bestellung_id}</p>
                  <p className="mt-1 text-xs text-muted-foreground">{order.items.length} Positionen</p>
                </div>

                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground">Datum</p>
                  <p className="mt-1">{formatDate(order.bestelldatum)}</p>
                </div>

                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground">Status</p>
                  <Badge className={`mt-1 whitespace-nowrap ${statusClass(order.bestellstatus)}`} variant="secondary">
                    {order.bestellstatus || "-"}
                  </Badge>
                </div>

                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground">Kunde</p>
                  <p className="mt-1 font-medium">{order.kunde_name || "-"}</p>
                  <p className="text-sm text-muted-foreground">{order.kunde_email || ""}</p>
                </div>
              </div>

              <Button
                type="button"
                variant="destructive"
                size="sm"
                className="h-9 w-9 p-0"
                onClick={() => onDeleteOrder(order.bestellung_id)}
                disabled={deletingOrderId === order.bestellung_id}
                title="Bestellung löschen"
                aria-label={`Bestellung ${order.bestellung_id} löschen`}
              >
                <Trash2 className="h-4 w-4" />
              </Button>
            </div>

            <div className="grid gap-4 px-4 py-4 md:grid-cols-2">
              <div>
                <p className="text-xs uppercase tracking-wide text-muted-foreground">Kundenadresse</p>
                <p className="mt-1 whitespace-pre-line">{order.kunde_adresse || "-"}</p>
              </div>

              <div>
                <p className="text-xs uppercase tracking-wide text-muted-foreground">Lieferadresse</p>
                <p className="mt-1 whitespace-pre-line">{order.lieferadresse || "-"}</p>
              </div>
            </div>

            <div className="border-t px-4 py-4">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Pos.</TableHead>
                    <TableHead>Wein</TableHead>
                    <TableHead className="text-right">Menge</TableHead>
                    <TableHead className="text-right">Stückpreis</TableHead>
                    <TableHead className="text-right">Positionswert</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {order.items.map((item, index) => (
                    <TableRow key={`${order.bestellung_id}-${item.wein_id}-${index}`}>
                      <TableCell className="whitespace-nowrap text-muted-foreground">{index + 1}</TableCell>
                      <TableCell className="font-medium">{item.wein_name || "-"}</TableCell>
                      <TableCell className="text-right">{item.menge}</TableCell>
                      <TableCell className="text-right">{formatCurrency(item.stueckpreis)}</TableCell>
                      <TableCell className="text-right">{formatCurrency(item.positionswert)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </section>
        ))}

        {!loading && groupedOrders.length === 0 ? (
          <div className="rounded-md border border-dashed p-6 text-sm text-muted-foreground">
            Keine Bestellungen gefunden.
          </div>
        ) : null}
      </CardContent>
    </Card>
  );
}
