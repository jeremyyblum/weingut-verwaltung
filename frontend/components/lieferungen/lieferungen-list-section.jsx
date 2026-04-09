"use client";

import { ArrowDown, ArrowUp, ArrowUpDown, Trash2 } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { deliveryStatusBadgeClass } from "@/components/lieferungen/helpers";

export function LieferungenListSection({
  deletingLieferungId,
  error,
  filteredCount,
  formatDate,
  lieferStatusOptions,
  loading,
  onChangeStatus,
  onDelete,
  onToggleSort,
  rows,
  sortBy,
  sortDir,
  updatingId,
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Lieferübersicht</CardTitle>
        <CardDescription>{loading ? "Lade Daten..." : `${filteredCount} Zeilen`}</CardDescription>
        {error ? <p className="text-sm text-destructive">{error}</p> : null}
      </CardHeader>

      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("lieferung_id")}>
                  Lieferung
                  {sortBy !== "lieferung_id" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("lieferstatus")}>
                  Status
                  {sortBy !== "lieferstatus" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("versanddatum")}>
                  Versanddatum
                  {sortBy !== "versanddatum" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("bestellung_id")}>
                  Bestellung
                  {sortBy !== "bestellung_id" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>Zieladresse</TableHead>
              <TableHead>Lager</TableHead>
              <TableHead>Lager-Ort</TableHead>
              <TableHead className="w-12 text-right">Aktion</TableHead>
            </TableRow>
          </TableHeader>

          <TableBody>
            {rows.map((row) => (
              <TableRow key={row.lieferung_id}>
                <TableCell className="whitespace-nowrap">{row.lieferung_id}</TableCell>
                <TableCell className="min-w-[220px]">
                  <div className="grid gap-2">
                    <Badge className={`w-fit ${deliveryStatusBadgeClass(row.lieferstatus)}`} variant="secondary">
                      {row.lieferstatus || "-"}
                    </Badge>
                    <Select
                      value={row.lieferstatus || "vorbereitet"}
                      onValueChange={(value) => onChangeStatus(row, value)}
                      disabled={updatingId === row.lieferung_id}
                    >
                      <SelectTrigger className="h-9">
                        <SelectValue placeholder="Status wählen" />
                      </SelectTrigger>
                      <SelectContent>
                        {lieferStatusOptions.map((status) => (
                          <SelectItem key={status} value={status}>
                            {status}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </TableCell>
                <TableCell className="whitespace-nowrap">{formatDate(row.versanddatum)}</TableCell>
                <TableCell className="whitespace-nowrap">#{row.bestellung_id || "-"}</TableCell>
                <TableCell>{row.zieladresse || "-"}</TableCell>
                <TableCell>{row.lager_name || "-"}</TableCell>
                <TableCell>{row.lager_ort || "-"}</TableCell>
                <TableCell className="text-right">
                  <Button
                    type="button"
                    variant="destructive"
                    size="sm"
                    className="h-9 w-9 p-0"
                    onClick={() => onDelete(row.lieferung_id)}
                    disabled={deletingLieferungId === row.lieferung_id}
                    title={`Lieferung ${row.lieferung_id} löschen`}
                    aria-label={`Lieferung ${row.lieferung_id} löschen`}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
