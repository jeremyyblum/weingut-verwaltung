"use client";

import { ArrowDown, ArrowUp, ArrowUpDown, Trash2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

export function WeineListSection({
  deletingWeinId,
  error,
  loading,
  onDeleteWein,
  onToggleSort,
  rows,
  sortBy,
  sortDir,
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Weinbestand</CardTitle>
        <CardDescription>{loading ? "Lade Daten..." : `${rows.length} Zeilen`}</CardDescription>
        {error ? <p className="text-sm text-destructive">{error}</p> : null}
      </CardHeader>

      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("wein_id")}>
                  Wein-ID
                  {sortBy !== "wein_id" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("wein_name")}>
                  Name
                  {sortBy !== "wein_name" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("rebsorte")}>
                  Rebsorte
                  {sortBy !== "rebsorte" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("region_name")}>
                  Region
                  {sortBy !== "region_name" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("lager_name")}>
                  Lager
                  {sortBy !== "lager_name" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead>
                <Button type="button" variant="ghost" size="sm" className="h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("lager_ort")}>
                  Lager-Ort
                  {sortBy !== "lager_ort" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead className="text-right">
                <Button type="button" variant="ghost" size="sm" className="ml-auto h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("quantitaet_im_lager")}>
                  Menge im Lager
                  {sortBy !== "quantitaet_im_lager" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead className="text-right">
                <Button type="button" variant="ghost" size="sm" className="ml-auto h-auto px-0 text-xs font-medium text-muted-foreground hover:bg-transparent hover:text-foreground" onClick={() => onToggleSort("gesamtbestand_wein")}>
                  Gesamtbestand
                  {sortBy !== "gesamtbestand_wein" ? <ArrowUpDown className="ml-1 h-3.5 w-3.5" /> : sortDir === "asc" ? <ArrowUp className="ml-1 h-3.5 w-3.5" /> : <ArrowDown className="ml-1 h-3.5 w-3.5" />}
                </Button>
              </TableHead>
              <TableHead className="w-12 text-right">Aktion</TableHead>
            </TableRow>
          </TableHeader>

          <TableBody>
            {rows.map((row, index) => {
              const isFirstRowForWine = index === 0 || rows[index - 1].wein_id !== row.wein_id;

              return (
                <TableRow key={`${row.wein_id}-${row.lager_id ?? "none"}-${index}`}>
                  <TableCell>{row.wein_id}</TableCell>
                  <TableCell>{row.wein_name}</TableCell>
                  <TableCell>{row.rebsorte}</TableCell>
                  <TableCell>{row.region_name || "-"}</TableCell>
                  <TableCell>{row.lager_name || "-"}</TableCell>
                  <TableCell>{row.lager_ort || "-"}</TableCell>
                  <TableCell className="text-right">{row.quantitaet_im_lager}</TableCell>
                  <TableCell className="text-right">{row.gesamtbestand_wein}</TableCell>
                  <TableCell className="text-right">
                    {isFirstRowForWine ? (
                      <Button
                        type="button"
                        variant="destructive"
                        size="sm"
                        className="h-9 w-9 p-0"
                        onClick={() => onDeleteWein(row.wein_id, row.wein_name)}
                        disabled={deletingWeinId === row.wein_id}
                        title={`Wein ${row.wein_name} löschen`}
                        aria-label={`Wein ${row.wein_name} löschen`}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    ) : null}
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
