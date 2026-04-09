import "./globals.css";

export const metadata = {
  title: "Weingut Verwaltung",
  description: "Admin Oberfläche für das Weingut-Datenbankprojekt",
};

export default function RootLayout({ children }) {
  return (
    <html lang="de">
      <body className="min-h-screen bg-muted/30">
        <main className="container py-8">{children}</main>
      </body>
    </html>
  );
}
