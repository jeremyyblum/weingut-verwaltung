export async function requestJson(url, options = {}) {
  const res = await fetch(url, options);
  const contentType = res.headers.get("content-type") || "";
  const text = await res.text();

  let data = null;
  if (contentType.includes("application/json") && text) {
    try {
      data = JSON.parse(text);
    } catch {
      throw new Error("Antwort war kein gueltiges JSON.");
    }
  }

  if (!res.ok) {
    const message =
      data?.error ||
      (res.status === 405
        ? `HTTP 405: Anfrage an ${url} wurde vom Server nicht akzeptiert. Bitte Seite neu laden und Backend pruefen.`
        : `HTTP ${res.status}: ${text.slice(0, 120).replace(/\s+/g, " ").trim() || "Unbekannter Fehler"}`);

    const error = new Error(message);
    error.status = res.status;
    error.code = data?.code || null;
    error.details = data?.details || null;
    error.payload = data || null;
    throw error;
  }

  return data;
}
