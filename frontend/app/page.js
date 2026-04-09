import Link from "next/link";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function HomePage() {
  return (
    <div className="mx-auto w-full max-w-6xl px-4 py-10">
      <div className="mb-4 max-w-3xl">
        <h1 className="text-3xl font-semibold tracking-tight">Weingut Verwaltung</h1>
        <p className="mt-1 text-muted-foreground">
          Zentrale Bereiche für Bestand, Bestellungen und Lieferungen.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
        <Link href="/weine">
          <Card className="h-full min-h-[170px] transition-colors hover:bg-accent/40">
            <CardHeader className="space-y-2 p-4">
              <CardTitle className="text-xl">Weine</CardTitle>
              <CardDescription>Stammdaten, Regionen und Lagerbestände</CardDescription>
            </CardHeader>
            <CardContent className="p-4 pt-0 text-sm text-muted-foreground">
              Bestand pro Lager anzeigen und neue Weine anlegen.
            </CardContent>
          </Card>
        </Link>

        <Link href="/bestellungen">
          <Card className="h-full min-h-[170px] transition-colors hover:bg-accent/40">
            <CardHeader className="space-y-2 p-4">
              <CardTitle className="text-xl">Bestellungen</CardTitle>
              <CardDescription>Kunden, Lieferadressen und Weinpositionen</CardDescription>
            </CardHeader>
            <CardContent className="p-4 pt-0 text-sm text-muted-foreground">
              Bestellungen erfassen und Positionen im Kontext prüfen.
            </CardContent>
          </Card>
        </Link>

        <Link href="/lieferungen">
          <Card className="h-full min-h-[170px] transition-colors hover:bg-accent/40">
            <CardHeader className="space-y-2 p-4">
              <CardTitle className="text-xl">Lieferungen</CardTitle>
              <CardDescription>Versandstatus, Zieladresse und Lagerquelle</CardDescription>
            </CardHeader>
            <CardContent className="p-4 pt-0 text-sm text-muted-foreground">
              Lieferungen anlegen und Versandstatus nachverfolgen.
            </CardContent>
          </Card>
        </Link>
      </div>
    </div>
  );
}
