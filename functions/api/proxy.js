const ALLOWED_HOSTS = new Set([
  "meta.prismlauncher.org",
  "piston-meta.mojang.com",
  "piston-data.mojang.com",
  "launcher.mojang.com",
  "resources.download.minecraft.net",
  "libraries.minecraft.net",
  "repo1.maven.org",
  "repo.maven.apache.org",
  "maven.fabricmc.net",
  "gist.githubusercontent.com"
]);

export async function onRequest({ request }) {
  const incoming = new URL(request.url);
  const target = incoming.searchParams.get("url");
  if (!target) return new Response("Missing url parameter", { status: 400 });

  let parsed;
  try { parsed = new URL(target); } catch {
    return new Response("Invalid URL", { status: 400 });
  }
  if (parsed.protocol !== "https:" || !ALLOWED_HOSTS.has(parsed.hostname)) {
    return new Response("Upstream host is not allowed: " + parsed.hostname, { status: 403 });
  }

  try {
    const upstream = await fetch(parsed.toString(), {
      method: request.method === "HEAD" ? "HEAD" : "GET",
      headers: { "User-Agent": "Plt-JAVA browser launcher" },
      redirect: "follow"
    });
    const headers = new Headers();
    for (const name of ["content-type", "content-length", "etag", "last-modified", "cache-control", "content-range", "accept-ranges"]) {
      const value = upstream.headers.get(name);
      if (value) headers.set(name, value);
    }
    headers.set("Access-Control-Allow-Origin", incoming.origin);
    headers.set("X-Content-Type-Options", "nosniff");
    headers.set("Cache-Control", "public, max-age=300");
    return new Response(upstream.body, { status: upstream.status, headers });
  } catch (error) {
    return new Response("Upstream fetch failed for " + parsed.hostname + ": " + (error instanceof Error ? error.message : String(error)), { status: 502 });
  }
}
