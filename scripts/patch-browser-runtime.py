from pathlib import Path
import re

# The site publishes the upstream index.html as /runtime.html. The upstream
# code assumes its page URL is a directory, which makes FetchFS request
# /runtime.html/image/... (an HTML page), not /image/... (the JDK files).
# Mount the static image from the site origin root instead.
dotnet_index = Path("runtime/frontend/src/dotnet/index.ts")
dotnet_source = dotnet_index.read_text()
old_fetchbase = "const fetchbase = location.origin + location.pathname;"
new_fetchbase = "const fetchbase = location.origin;"
if old_fetchbase not in dotnet_source:
    raise SystemExit("Could not locate runtime FetchFS base URL.")
dotnet_index.write_text(dotnet_source.replace(old_fetchbase, new_fetchbase, 1))

# Honour the launcher's selected starting RAM. This is a Mono managed-heap cap,
# not an instruction to allocate all physical device memory.
old_gc = """
		.withEnvironmentVariable(
			"MONO_GC_PARAMS",
			"nursery-size=128m,tlab-size=64k,max-heap-size=3000m,default-allowance-ratio=2.0,major=marksweep-conc-par,minor=simple-par"
		)"""
new_gc = """
	const requestedHeap = Number(new URLSearchParams(location.search).get("memory") || 2048);
	const heapMiB = Math.max(1024, Math.min(4096, Number.isFinite(requestedHeap) ? Math.round(requestedHeap / 256) * 256 : 2048));
	console.info(`[memory] Selected starting RAM: ${heapMiB} MiB (Mono managed heap cap)`);
	builder.withEnvironmentVariable(
		"MONO_GC_PARAMS",
		`nursery-size=${Math.min(128, Math.max(64, Math.floor(heapMiB / 16)))}m,tlab-size=64k,max-heap-size=${heapMiB}m,default-allowance-ratio=2.0,major=marksweep-conc-par,minor=simple-par`
	)"""
if old_gc not in dotnet_source:
    raise SystemExit("Could not locate Mono heap configuration in upstream runtime.")
dotnet_source = dotnet_source.replace(old_gc, new_gc, 1)
dotnet_index.write_text(dotnet_source)

# The lazy in-place relinker can deadlock while Fabric's ASM tree classes are
# being emitted on the browser thread pool (RelinkDrainRefusal). Prefer eager
# resolution for correctness until the upstream relinker is safe for this workload.
for lazy_flag in ("IKVM_LAZY_CLASS_LOADING", "IKVM_LAZY_INPLACE", "IKVM_LAZY_SIG"):
    old_flag = f'.withEnvironmentVariable("{lazy_flag}", "1")'
    new_flag = f'.withEnvironmentVariable("{lazy_flag}", "0")'
    if old_flag not in dotnet_source:
        raise SystemExit(f"Could not locate {lazy_flag} runtime setting.")
    dotnet_source = dotnet_source.replace(old_flag, new_flag, 1)
# Fabric TinyRemapper launches parallel Java worker threads. IKVM's dynamic type
# relinker is not safe when multiple workers define ASM classes concurrently;
# the observed RelinkDrainRefusal comes from pool-1-thread-4. Restrict the JVM's
# reported processor count to one so TinyRemapper serializes class transformation.
old_cpu = '.withEnvironmentVariable("DOTNET_PROCESSOR_COUNT", String(Math.min(navigator.hardwareConcurrency || 4, 4)))'
new_cpu = '.withEnvironmentVariable("DOTNET_PROCESSOR_COUNT", "1")'
if old_cpu not in dotnet_source:
    raise SystemExit("Could not locate runtime processor-count setting.")
dotnet_source = dotnet_source.replace(old_cpu, new_cpu, 1)
dotnet_source = dotnet_source.replace('console.debug("PreInit...");', 'console.info("[ikvm] DOTNET_PROCESSOR_COUNT=1; Fabric remapping is serialized to avoid concurrent ASM class relinking.");\\n\\tconsole.debug("PreInit...");', 1)
dotnet_index.write_text(dotnet_source)

dotnet_index.write_text(dotnet_source)
# Inspect the exact file FetchFS exposes to the JVM before Java initializes TZDB.
# The published static asset is verified separately in the workflow; this probe tells us
# whether FetchFS mounted those same bytes at /ikvm/lib/tzdb.dat and which java.home Java uses.
ikvm_cs = Path("runtime/loader/IkvmWasm.cs")
ikvm_source = ikvm_cs.read_text()
tzdb_mount = '            Emscripten.MountFetchFile(0, "/ikvm/lib/tzdb.dat");'
tzdb_probe = tzdb_mount + """
            try
            {
                var tzdbBytes = File.ReadAllBytes("/ikvm/lib/tzdb.dat");
                var tzdbHeader = Convert.ToHexString(tzdbBytes.Take(Math.Min(12, tzdbBytes.Length)).ToArray());
                Console.WriteLine($"[tzdb] FetchFS /ikvm/lib/tzdb.dat: {tzdbBytes.Length} bytes; header={tzdbHeader}");
            }
            catch (Exception tzdbError)
            {
                Console.WriteLine("[tzdb] Could not read mounted file: " + tzdbError);
                throw;
            }
"""
if tzdb_mount not in ikvm_source:
    raise SystemExit("Could not locate TZDB FetchFS mount for diagnostics.")
ikvm_source = ikvm_source.replace(tzdb_mount, tzdb_probe, 1)
init_marker = "            InitializeJava(jars, props);"
init_probe = init_marker + """
            Console.WriteLine("[tzdb] Java java.home=" + java.lang.System.getProperty("java.home"));
"""
if init_marker not in ikvm_source:
    raise SystemExit("Could not locate Java initialization for java.home diagnostics.")
ikvm_source = ikvm_source.replace(init_marker, init_probe, 1)
ikvm_cs.write_text(ikvm_source)

path = Path("runtime/frontend/src/main.tsx")
source = path.read_text()


app_style = source.index("App.style = css")
return_start = source.rfind("\n\treturn (", 0, app_style)
return_end = source.index("\n\t);", return_start, app_style) + len("\n\t);")
if return_start < 0 or return_end < len("\n\t);"):
    raise SystemExit("Could not locate the upstream App render block; refusing to patch.")

replacement = """
	return (
		<Runner
			version="1.16.5"
			fabric="0.19.5"
			auth={{
				playerName: (() => {
					const raw = new URLSearchParams(location.search).get("username") || "Player";
					return raw.replace(/[^A-Za-z0-9_]/g, "").slice(0, 16) || "Player";
				})(),
				uuid: "",
				accessToken: "0",
				userType: "legacy",
			}}
		/>
	);
"""
source = source[:return_start] + replacement + source[return_end:]

# Remove diagnostic-only code that is no longer rendered.
source = source.replace('import { dumpWasmJit } from "./dotnet/jitbench";\\n','')
source = source.replace('import { LogView } from "./ui/LogView";\\n','')
source = source.replace('import { OpfsExplorer } from "./fs";\\n','')
thread_start = source.find('\\n\\tlet toFixed = (x: number) => x.toFixed(0);')
thread_end = source.find('\\n\\treturn (', thread_start)
if thread_start >= 0 and thread_end >= 0:
    source = source[:thread_start] + source[thread_end:]

# Request persistent origin storage before the first large OPFS download.
# This does not enlarge the browser quota, but prevents eviction and records useful diagnostics.
storage_preflight = """
			try {
				const storage = navigator.storage;
				let persistent = false;
				try { persistent = storage.persist ? await storage.persist() : false; } catch (storageError) {
					console.warn("[storage] Persistence request unavailable.", storageError);
				}
				const estimate = storage.estimate ? await storage.estimate() : {};
				const used = estimate.usage ?? 0;
				const quota = estimate.quota ?? 0;
				console.info(`[storage] OPFS available: ${Math.max(0, quota - used)} bytes; used: ${used}; quota: ${quota}; persistent: ${persistent}`);
			} catch (storageError) {
				console.warn("[storage] Could not inspect browser storage.", storageError);
			}
"""
start_marker = "\t\ttry {\n\t\t\tif (!runtimeReady) {"
if start_marker not in source:
    raise SystemExit("Could not locate Runner startup block for storage preflight.")
source = source.replace(start_marker, "\t\ttry {\n" + storage_preflight + "\t\t\tif (!runtimeReady) {", 1)

catch_old = """\t\t} catch (error) {
\t\t\tconsole.error("Minecraft launch failed", error);
\t\t\tthis.loadState = "Launch failed";
\t\t\tthis.loadError = error instanceof Error ? error.message : String(error);
\t\t\tthis.downloadProgress = null;
"""
catch_new = """\t\t} catch (error) {
\t\t\tconsole.error("Minecraft launch failed", error);
\t\t\tthis.loadState = "Launch failed";
\t\t\tconst message = error instanceof Error ? error.message : String(error);
\t\t\tif ((error instanceof DOMException && error.name === "QuotaExceededError") || /quota/i.test(message)) {
\t\t\t\tlet storageDetails = "";
\t\t\t\ttry {
\t\t\t\t\tconst estimate = await navigator.storage.estimate();
\t\t\t\t\tconst used = estimate.usage ?? 0, quota = estimate.quota ?? 0;
\t\t\t\t\tstorageDetails = `\\nStorage used: ${(used / 1048576).toFixed(1)} MiB; quota: ${(quota / 1048576).toFixed(1)} MiB; available: ${(Math.max(0, quota - used) / 1048576).toFixed(1)} MiB.`;
\t\t\t\t} catch {}
\t\t\t\tthis.loadError = "The browser ran out of storage while downloading Minecraft 1.16.5. Free up device storage, then retry. Existing downloaded files were not cleared." + storageDetails + "\\nOriginal error: " + message;
\t\t\t} else {
\t\t\t\tthis.loadError = message;
\t\t\t}
\t\t\ttry {
\t\t\t\twindow.parent.postMessage({
\t\t\t\t\ttype: "plt-minecraft-runtime-error",
\t\t\t\t\tname: error instanceof Error ? error.name : "Error",
\t\t\t\t\tmessage: this.loadError,
\t\t\t\t\tstack: error instanceof Error ? error.stack : "",
\t\t\t\t\tcause: error instanceof Error && error.cause instanceof Error ? error.cause.message : "",
\t\t\t\t}, location.origin);
\t\t\t} catch (reportError) {
\t\t\t\tconsole.error("Could not forward Minecraft launch error to parent page", reportError);
\t\t\t}
\t\t\tthis.downloadProgress = null;
"""
if catch_old not in source:
    raise SystemExit("Could not locate Runner error handler.")
source = source.replace(catch_old, catch_new, 1)

# Make large OPFS writes incremental. A single large write can exceed transient
# browser filesystem staging limits even when navigator.storage.estimate reports
# ample free space. Keep each queued write small and include the target path in errors.
minecraft_path = Path("runtime/frontend/src/minecraft.ts")
minecraft_source = minecraft_path.read_text()

# In production, try ordinary CORS-enabled HTTPS downloads before Wisp.
# Mojang/Prism/Minecraft CDN endpoints support browser downloads; routing every
# large JAR through the public Wisp socket can fail with an opaque "Failed to fetch".
# Keep Wisp as a fallback for hosts or browser contexts that reject direct fetch.
old_transport = "\treturn await client.fetch(target, init);"
new_transport = """\tlet siteProxyFailure = "not attempted";
\tconst siteProxyUrl = new URL("/api/proxy", location.origin);
\tsiteProxyUrl.searchParams.set("url", target.href);
\ttry {
\t\tconst response = await fetch(siteProxyUrl, init);
\t\tif (response.ok) {
\t\t\tconsole.info("[minecraft] Downloading through the site proxy: " + target.href);
\t\t\treturn response;
\t\t}
\t\tconst body = await response.clone().text().catch(() => "");
\t\t siteProxyFailure = "HTTP " + response.status + " " + response.statusText + (body ? ": " + body.slice(0, 300) : "");
\t\tconsole.warn("[minecraft] Site proxy failed for " + target.href + ": " + siteProxyFailure);
\t} catch (error) {
\t\tsiteProxyFailure = error instanceof Error ? error.message : String(error);
\t\tconsole.warn("[minecraft] Site proxy request failed for " + target.href, error);
\t}
\tlet directFailure: unknown;
\tif (!useWisp) {
\t\ttry {
\t\t\tconst response = await fetch(target, init);
\t\t\tif (response.ok) return response;
\t\t\tconsole.warn("[minecraft] Direct fetch returned HTTP " + response.status + " for " + target.href + "; trying Wisp.");
\t\t\tdirectFailure = new Error("HTTP " + response.status + " " + response.statusText);
\t\t} catch (error) {
\t\t\tdirectFailure = error;
\t\t\tconsole.warn("[minecraft] Direct fetch failed for " + target.href + "; trying Wisp.", error);
\t\t}
\t}
\ttry {
\t\treturn await client.fetch(target, init);
\t} catch (wispError) {
\t\tconst directMessage = directFailure instanceof Error ? directFailure.message : String(directFailure ?? "not attempted");
\t\tconst wispMessage = wispError instanceof Error ? wispError.message : String(wispError);
\t\tthrow new Error("All download transports failed for '" + target.href + "'. Site proxy: " + siteProxyFailure + "; direct fetch: " + directMessage + "; Wisp: " + wispMessage, { cause: wispError });
\t}"""
old_write = """\tconst writable = await fileHandle.createWritable();
\ttry {
\t\tawait writable.write(content);
\t\tawait writable.close();
\t} catch (error) {
\t\tawait writable.abort().catch(() => {});
\t\tthrow error;
\t}
"""
new_write = """\tconst writable = await fileHandle.createWritable();
\ttry {
\t\tif (content instanceof ArrayBuffer || ArrayBuffer.isView(content)) {
\t\t\tconst bytes = content instanceof ArrayBuffer
\t\t\t\t? new Uint8Array(content)
\t\t\t\t: new Uint8Array(content.buffer, content.byteOffset, content.byteLength);
\t\t\tconst chunkSize = 1024 * 1024;
\t\t\tfor (let offset = 0; offset < bytes.byteLength; offset += chunkSize) {
\t\t\t\tawait writable.write(bytes.subarray(offset, Math.min(offset + chunkSize, bytes.byteLength)));
\t\t\t}
\t\t} else {
\t\t\tawait writable.write(content);
\t\t}
\t\tawait writable.close();
\t} catch (error) {
\t\tawait writable.abort().catch(() => {});
\t\tconst detail = error instanceof Error ? error.message : String(error);
\t\tthrow new Error(`OPFS write failed for '${path}' (${content instanceof ArrayBuffer ? content.byteLength : ArrayBuffer.isView(content) ? content.byteLength : "unknown"} bytes): ${detail}`, { cause: error });
\t}
"""
if old_transport not in minecraft_source:
    raise SystemExit("Could not locate upstream download transport for direct-fetch fallback.")
minecraft_source = minecraft_source.replace(old_transport, new_transport, 1)

if old_write not in minecraft_source:
    raise SystemExit("Could not locate OPFS write function in upstream minecraft.ts.")
minecraft_path.write_text(minecraft_source.replace(old_write, new_write, 1))

# Keep the original launcher implementation type-checked but never mount it.
source = source.replace('\\n\\treturn (\\n\\t\\t<Runner', '\\n\\tvoid play;\\n\\tvoid Launcher;\\n\\treturn (\\n\\t\\t<Runner')

# Keep the runtime focused on the game: remove upstream diagnostics and file-browser chrome.
header_start = source.find('\n\t\t\t<div class="header">')
canvas_start = source.find('\n\t\t\t<div class="canvas">', header_start)
if header_start < 0 or canvas_start < 0:
    raise SystemExit("Could not locate Runner header and canvas.")
source = source[:header_start] + source[canvas_start:]
source = source.replace('\n\t\t\t<LogView scrolling={true} />', '')
source = source.replace('\n\t\t\t<OpfsExplorer open={use(this.fsOpen)} />', '')
source = re.sub(r'\s+class:inactive=\{use\(this\.downloadProgress\)\.map\(\s*\(progress\) => progress === null\s*\)\}', '', source)
source = source.replace('width: min(100%, calc(60dvh * 854 / 480));', 'width: 100%;')
source = source.replace('height: auto;\n\t\taspect-ratio: 854 / 480;\n\t\tflex: none;', 'height: 100%;\n\t\taspect-ratio: auto;\n\t\tflex: 1;')
source = source.replace('align-self: center;', 'align-self: stretch;')
source = source.replace('font-size: clamp(1.25rem, 3vw, 2rem);', 'font-size: clamp(1rem, 2.5vw, 1.4rem);')
source = source.replace('font-size: 4rem;', 'font-size: 1rem;')
if 'version="1.16.5"' not in source or 'userType: "legacy"' not in source:
    raise SystemExit("Offline launch patch verification failed.")
# IKVM's Java security provider in this WASM build does not expose MD5.
# Generate the standard offline UUID with .NET's managed MD5 implementation instead.
launcher = Path("runtime/loader/MinecraftLauncher.cs")
launcher_source = launcher.read_text()
old_md5 = """\t\tvar digest = java.security.MessageDigest.getInstance("MD5"); // mono-wasm doesn't have md5 but ikvm does lol
\t\tvar hash = digest.digest(Encoding.UTF8.GetBytes($"OfflinePlayer:{playerName}"));"""
new_md5 = """\t\tvar hash = ComputeOfflineMd5(Encoding.UTF8.GetBytes($"OfflinePlayer:{playerName}"));"""
if "private static byte[] ComputeOfflineMd5(" not in launcher_source:
    helper = """
\tprivate static byte[] ComputeOfflineMd5(byte[] input)
\t{
\t\t// Small self-contained RFC 1321 implementation. It avoids platform crypto
\t\t// providers, which are not available in this Mono/WebAssembly build.
\t\tuint[] shifts = { 7,12,17,22, 5,9,14,20, 4,11,16,23, 6,10,15,21 };
\t\tuint[] k = new uint[64];
\t\tfor (int i = 0; i < 64; i++) k[i] = (uint)(Math.Abs(Math.Sin(i + 1)) * 4294967296.0);
\t\tint paddedLength = ((input.Length + 9 + 63) / 64) * 64;
\t\tbyte[] data = new byte[paddedLength];
\t\tBuffer.BlockCopy(input, 0, data, 0, input.Length);
\t\tdata[input.Length] = 0x80;
\t\tulong bitLength = (ulong)input.Length * 8;
\t\tfor (int i = 0; i < 8; i++) data[paddedLength - 8 + i] = (byte)(bitLength >> (8 * i));
\t\tuint a0 = 0x67452301, b0 = 0xefcdab89, c0 = 0x98badcfe, d0 = 0x10325476;
\t\tfor (int offset = 0; offset < data.Length; offset += 64)
\t\t{
\t\t\tuint[] m = new uint[16];
\t\t\tfor (int i = 0; i < 16; i++) m[i] = (uint)(data[offset+i*4] | data[offset+i*4+1]<<8 | data[offset+i*4+2]<<16 | data[offset+i*4+3]<<24);
\t\t\tuint a=a0, b=b0, c=c0, d=d0;
\t\t\tfor (int i = 0; i < 64; i++)
\t\t\t{
\t\t\t\tuint f, g, shift;
\t\t\t\tif (i < 16) { f=(b & c) | (~b & d); g=(uint)i; shift=shifts[i%4]; }
\t\t\t\telse if (i < 32) { f=(d & b) | (~d & c); g=(uint)((5*i+1)%16); shift=shifts[4+i%4]; }
\t\t\t\telse if (i < 48) { f=b ^ c ^ d; g=(uint)((3*i+5)%16); shift=shifts[8+i%4]; }
\t\t\t\telse { f=c ^ (b | ~d); g=(uint)((7*i)%16); shift=shifts[12+i%4]; }
\t\t\t\tuint temp=d; d=c; c=b;
\t\t\t\tuint x=unchecked(a + f + k[i] + m[g]);
\t\t\t\tb=unchecked(b + ((x << (int)shift) | (x >> (32-(int)shift))));
\t\t\t\ta=temp;
\t\t\t}
\t\t\ta0=unchecked(a0+a); b0=unchecked(b0+b); c0=unchecked(c0+c); d0=unchecked(d0+d);
\t\t}
\t\tbyte[] hash = new byte[16];
\t\tuint[] words={a0,b0,c0,d0};
\t\tfor(int i=0;i<4;i++) for(int j=0;j<4;j++) hash[i*4+j]=(byte)(words[i]>>(8*j));
\t\treturn hash;
\t}

"""
    marker = "\tprivate static void SetSystemProperty(string key, string value)"
    if marker not in launcher_source: raise SystemExit("Could not locate helper insertion point.")
    launcher_source = launcher_source.replace(marker, helper + marker, 1)

if old_md5 not in launcher_source:
    raise SystemExit("Could not locate the upstream offline UUID MD5 call; refusing to patch.")
launcher_source = launcher_source.replace(old_md5, new_md5, 1)
launcher.write_text(launcher_source)

path.write_text(source)
print("Patched IKVMcraft to mount its download-aware Minecraft 1.16.5 Runner with an offline legacy profile.")
