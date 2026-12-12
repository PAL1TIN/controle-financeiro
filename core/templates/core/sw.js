const PAGINA_OFFLINE = `<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sem conexão</title>
<body style="font-family:system-ui,sans-serif;padding:24px">
<h2>Sem conexão</h2>
<p>O app precisa de internet para mostrar e salvar seus dados.
O último envio não foi concluído. Tente de novo quando a conexão voltar.</p>
</body>`;

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", (event) => {
  if (event.request.mode !== "navigate") return;
  event.respondWith(
    fetch(event.request).catch(
      () =>
        new Response(PAGINA_OFFLINE, {
          status: 503,
          headers: { "Content-Type": "text/html; charset=utf-8" },
        })
    )
  );
});