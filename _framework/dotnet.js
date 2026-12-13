//! Licensed to the .NET Foundation under one or more agreements.
//! The .NET Foundation licenses this file to you under the MIT license.

const e=()=>(async()=>{try{return new WebAssembly.Module(Uint8Array.from(atob("AGFzbQEAAAABBAFgAAADAgEAChABDgACaR9AAQMAAAsACxoL"),e=>e.codePointAt(0))),!0}catch(e){return!1}})(),o=async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,15,1,13,0,65,1,253,15,65,2,253,15,253,128,2,11])),t=async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,10,1,8,0,65,0,253,15,253,98,11])),n=Symbol.for("wasm promise_control");function r(e,o){let t=null;const r=new Promise(function(n,r){t={isDone:!1,promise:null,resolve:o=>{t.isDone||(t.isDone=!0,n(o),e&&e())},reject:e=>{t.isDone||(t.isDone=!0,r(e),o&&o())}}});t.promise=r;const i=r;return i[n]=t,{promise:i,promise_control:t}}function i(e){return e[n]}function s(e){e&&function(e){return void 0!==e[n]}(e)||Ve(!1,"Promise is not controllable")}const a="__mono_message__",l=["debug","log","trace","warn","info","error"],c="MONO_WASM: ";let d,u,m,f;function g(e){f=e}function p(e){if(Ue.diagnosticTracing){const o="function"==typeof e?e():e;console.debug(c+o)}}function h(e,...o){console.info(c+e,...o)}function b(e,...o){console.info(e,...o)}function w(e,...o){console.warn(c+e,...o)}function y(e,...o){if(o&&o.length>0&&o[0]&&"object"==typeof o[0]){if(o[0].silent)return;if(o[0].toString)return void console.error(c+e,o[0].toString())}console.error(c+e,...o)}let v,_,A="",T=(new Date).valueOf();function x(e,o,t){return function(...n){try{let r=n[0];if(void 0===r)r="undefined";else if(null===r)r="null";else if("function"==typeof r)r=r.toString();else if("string"!=typeof r)try{r=JSON.stringify(r)}catch(e){r=r.toString()}if("string"==typeof r){if(Pe&&-1!==r.indexOf("keeping the worker alive for asynchronous operation"))return;if(0===r.indexOf("MONO_WASM: ")||0===r.indexOf("[MONO]")){const e=new Date;T!==e.valueOf()&&(A=e.toISOString().substring(11,23),T=e.valueOf()),r=`[${f} ${A}] ${r}`}}o(t?JSON.stringify({method:e,payload:r,arguments:n.slice(1)}):[e+r,...n.slice(1)])}catch(e){m.error(`proxyConsole failed: ${e}`)}}}function E(e,o,t){u=o,f=e,m={...o};const n=`${t}/console`.replace("https://","wss://").replace("http://","ws://");d=new WebSocket(n),d.addEventListener("error",S),d.addEventListener("close",M),function(){for(const e of l)u[e]=x(`console.${e}`,j,!0)}()}function R(e){let o=30;const t=()=>{d?0==d.bufferedAmount||0==o?(e&&b(e),function(){for(const e of l)u[e]=x(`console.${e}`,m.log,!1)}(),d.removeEventListener("error",S),d.removeEventListener("close",M),d.close(1e3,e),d=void 0):(o--,globalThis.setTimeout(t,100)):e&&m&&m.log(e)};t()}function j(e){d&&d.readyState===WebSocket.OPEN?d.send(e):m.log(e)}function S(e){m.error(`[${f}] proxy console websocket error: ${e}`,e)}function M(e){m.debug(`[${f}] proxy console websocket closed: ${e}`,e)}function D(){Ue.preferredIcuAsset=P(Ue.config);let e="invariant"==Ue.config.globalizationMode;if(!e)if(Ue.preferredIcuAsset)Ue.diagnosticTracing&&p("ICU data archive(s) available, disabling invariant mode");else{if("custom"===Ue.config.globalizationMode||"all"===Ue.config.globalizationMode||"sharded"===Ue.config.globalizationMode){const e="invariant globalization mode is inactive and no ICU data archives are available";throw y(`ERROR: ${e}`),new Error(e)}Ue.diagnosticTracing&&p("ICU data archive(s) not available, using invariant globalization mode"),e=!0,Ue.preferredIcuAsset=null}const o="DOTNET_SYSTEM_GLOBALIZATION_INVARIANT",t=Ue.config.environmentVariables;if(void 0===t[o]&&e&&(t[o]="1"),void 0===t.TZ)try{const e=Intl.DateTimeFormat().resolvedOptions().timeZone||null;e&&(t.TZ=e)}catch(e){h("failed to detect timezone, will fallback to UTC")}}function P(e){var o;if((null===(o=e.resources)||void 0===o?void 0:o.icu)&&"invariant"!=e.globalizationMode){const o=e.applicationCulture||(Oe?globalThis.navigator&&globalThis.navigator.languages&&globalThis.navigator.languages[0]:Intl.DateTimeFormat().resolvedOptions().locale);e.applicationCulture||(e.applicationCulture=o);const t=e.resources.icu;let n=null;if("custom"===e.globalizationMode){if(t.length>=1)return t[0].name}else o&&"all"!==e.globalizationMode?"sharded"===e.globalizationMode&&(n=function(e){const o=e.split("-")[0];return"en"===o||["fr","fr-FR","it","it-IT","de","de-DE","es","es-ES"].includes(e)?"icudt_EFIGS.dat":["zh","ko","ja"].includes(o)?"icudt_CJK.dat":"icudt_no_CJK.dat"}(o)):n="icudt.dat";if(n)for(let e=0;e<t.length;e++){const o=t[e];if(o.virtualPath===n)return o.name}}return e.globalizationMode="invariant",null}const O=class{constructor(e){this.url=e}toString(){return this.url}};async function C(e){if(Ce&&"function"!=typeof globalThis.atob){const e="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";globalThis.atob=o=>{const t=String(o).replace(/=+$/,"");let n="";for(let o=0,r=0,i=0;i<t.length;i++){const s=e.indexOf(t.charAt(i));-1!==s&&(r=o%4?64*r+s:s,o++%4&&(n+=String.fromCharCode(255&r>>(-2*o&6))))}return n}}if(Se){const e=await import(/*! webpackIgnore: true */"process"),o=14;if(e.versions.node.split(".")[0]<o)throw new Error(`NodeJS at '${e.execPath}' has too low version '${e.versions.node}', please use at least ${o}.`)}const o=/*! webpackIgnore: true */import.meta.url,t=o.indexOf("?");var n;if(t>0&&(Ue.modulesUniqueQuery=o.substring(t)),Ue.scriptUrl=o.replace(/\\/g,"/").replace(/[?#].*/,""),Ue.scriptDirectory=(n=Ue.scriptUrl).slice(0,n.lastIndexOf("/"))+"/",Ue.locateFile=e=>"URL"in globalThis&&globalThis.URL!==O?new URL(e,Ue.scriptDirectory).toString():N(e)?e:Ue.scriptDirectory+e,Ue.fetch_like=I,Ue.out=console.log,Ue.err=console.error,Ue.onDownloadResourceProgress=e.onDownloadResourceProgress,Oe&&globalThis.navigator){const e=globalThis.navigator,o=e.userAgentData&&e.userAgentData.brands;o&&o.length>0?Ue.isChromium=o.some(e=>"Google Chrome"===e.brand||"Microsoft Edge"===e.brand||"Chromium"===e.brand):e.userAgent&&(Ue.isChromium=e.userAgent.includes("Chrome"),Ue.isFirefox=e.userAgent.includes("Firefox"))}void 0===globalThis.URL&&(globalThis.URL=O)}async function I(e,o){try{const t="function"==typeof globalThis.fetch;if(Se){const n=e.startsWith("file://");if(!n&&t)return globalThis.fetch(e,o||{credentials:"same-origin"});v||(_=await import(/*! webpackIgnore: true */"url"),v=await import(/*! webpackIgnore: true */"fs")),n&&(e=_.fileURLToPath(e));const r=await v.promises.readFile(e);return{ok:!0,headers:{length:0,get:()=>null},url:e,arrayBuffer:()=>r,json:()=>JSON.parse(r),text:()=>{throw new Error("NotImplementedException")}}}if(t)return globalThis.fetch(e,o||{credentials:"same-origin"});if("function"==typeof read)return{ok:!0,url:e,headers:{length:0,get:()=>null},arrayBuffer:()=>new Uint8Array(read(e,"binary")),json:()=>JSON.parse(read(e,"utf8")),text:()=>read(e,"utf8")}}catch(o){return{ok:!1,url:e,status:500,headers:{length:0,get:()=>null},statusText:"ERR28: "+o,arrayBuffer:()=>{throw o},json:()=>{throw o},text:()=>{throw o}}}throw new Error("No fetch implementation available")}const k=/^[a-zA-Z][a-zA-Z\d+\-.]*?:\/\//,U=/[a-zA-Z]:[\\/]/;function N(e){return Se||Ce?e.startsWith("/")||e.startsWith("\\")||-1!==e.indexOf("///")||U.test(e):k.test(e)}let L,$=0;const z=[],W=[],F=new Map,B={"js-module-runtime":!0,"js-module-dotnet":!0,"js-module-native":!0,"js-module-diagnostics":!0},V={...B,"js-module-library-initializer":!0},J={...B,dotnetwasm:!0,heap:!0,manifest:!0},q={...V,manifest:!0},H={...V,dotnetwasm:!0},Q={dotnetwasm:!0,symbols:!0},Z={...V,dotnetwasm:!0,symbols:!0},G={symbols:!0};function K(e){return!("icu"==e.behavior&&e.name!=Ue.preferredIcuAsset)}function X(e,o,t){null!=o||(o=[]),Ve(1==o.length,`Expect to have one ${t} asset in resources`);const n=o[0];return n.behavior=t,Y(n),e.push(n),n}function Y(e){J[e.behavior]&&F.set(e.behavior,e)}function ee(e){Ve(J[e],`Unknown single asset behavior ${e}`);const o=F.get(e);if(o&&!o.resolvedUrl)if(o.resolvedUrl=Ue.locateFile(o.name),B[o.behavior]){const e=pe(o);e?("string"!=typeof e&&Ve(!1,"loadBootResource response for 'dotnetjs' type should be a URL string"),o.resolvedUrl=e):o.resolvedUrl=de(o.resolvedUrl,o.behavior)}else if("dotnetwasm"!==o.behavior)throw new Error(`Unknown single asset behavior ${e}`);return o}function oe(e){const o=ee(e);return Ve(o,`Single asset for ${e} not found`),o}let te=!1;async function ne(){var e;if(!te){te=!0,Ue.diagnosticTracing&&p("mono_download_assets");try{const o=[],t=[],n=!Pe&&"0"!==(null===(e=Ue.config.environmentVariables)||void 0===e?void 0:e.MONO_WASM_WEBCIL_RANGE)&&[...z,...W].some(e=>"assembly"===e.behavior&&e.name.endsWith(".wasm")),r=[],i=(e,o)=>{!Z[e.behavior]&&K(e)&&Ue.expected_instantiated_assets_count++,!H[e.behavior]&&K(e)&&(Ue.expected_downloaded_assets_count++,o.push(ae(e)))};for(const e of z)i(e,o);for(const e of W)i(e,t);Ue.allDownloadsQueued.promise_control.resolve(),Promise.all([...o,...t]).then(()=>{Ue.allDownloadsFinished.promise_control.resolve()}).catch(e=>{throw Ue.err("Error in mono_download_assets: "+e),eo(1,e),e}),await Ue.runtimeModuleLoaded.promise;const s=async e=>{const o=await e;if(Q[o.behavior])return"symbols"===o.behavior&&(await ke.instantiate_symbols_asset(o),he(o)),void++Ue.actual_downloaded_assets_count;if(o.buffer){if(!Z[o.behavior]){o.buffer&&"object"==typeof o.buffer||Ve(!1,"asset buffer must be array-like or buffer-like or promise of these"),"string"!=typeof o.resolvedUrl&&Ve(!1,"resolvedUrl must be string");const e=o.resolvedUrl,t=await o.buffer,r=new Uint8Array(t);he(o);let i=null;n&&"assembly"===o.behavior&&r.length>8&&0===r[0]&&97===r[1]&&115===r[2]&&109===r[3]&&(i=WebAssembly.compile(r).then(e=>WebAssembly.Module.exports(e).some(e=>"getWebcilRange"===e.name)?e:null,()=>null)),await ke.beforeOnRuntimeInitialized.promise,await ke.afterInstantiateWasm.promise;const s=i?await i:null;s&&await ke.instantiate_webcil_range_asset(o,e,s)||ke.instantiate_asset(o,e,r)}}else o.isOptional||Ve(!1,"Expected asset to have the downloaded buffer"),!H[o.behavior]&&K(o)&&Ue.expected_downloaded_assets_count--,!Z[o.behavior]&&K(o)&&Ue.expected_instantiated_assets_count--},a=[],l=[],c=e=>{const o=s(e);return r.push(e.then(e=>"assembly"===e.behavior?o:void 0,()=>{})),o};for(const e of o)a.push(c(e));for(const e of t)l.push(c(e));n?Promise.all(r).catch(()=>{}).then(()=>ke.afterWebcilRange.promise_control.resolve()):ke.afterWebcilRange.promise_control.resolve(),Promise.all(a).then(()=>{Pe||ke.coreAssetsInMemory.promise_control.resolve()}).catch(e=>{throw Ue.err("Error in mono_download_assets: "+e),eo(1,e),e}),Promise.all(l).then(async()=>{Pe||(await ke.coreAssetsInMemory.promise,ke.allAssetsInMemory.promise_control.resolve())}).catch(e=>{throw Ue.err("Error in mono_download_assets: "+e),eo(1,e),e})}catch(e){throw Ue.err("Error in mono_download_assets: "+e),e}}}let re=!1;function ie(){if(re)return;re=!0;const e=Ue.config,o=[];if(e.assets)for(const o of e.assets)"object"!=typeof o&&Ve(!1,`asset must be object, it was ${typeof o} : ${o}`),"string"!=typeof o.behavior&&Ve(!1,"asset behavior must be known string"),"string"!=typeof o.name&&Ve(!1,"asset name must be string"),o.resolvedUrl&&"string"!=typeof o.resolvedUrl&&Ve(!1,"asset resolvedUrl could be string"),o.hash&&"string"!=typeof o.hash&&Ve(!1,"asset resolvedUrl could be string"),o.pendingDownload&&"object"!=typeof o.pendingDownload&&Ve(!1,"asset pendingDownload could be object"),o.isCore?z.push(o):W.push(o),Y(o);else if(e.resources){const t=e.resources;t.wasmNative||Ve(!1,"resources.wasmNative must be defined"),t.jsModuleNative||Ve(!1,"resources.jsModuleNative must be defined"),t.jsModuleRuntime||Ve(!1,"resources.jsModuleRuntime must be defined"),X(W,t.wasmNative,"dotnetwasm"),X(o,t.jsModuleNative,"js-module-native"),X(o,t.jsModuleRuntime,"js-module-runtime"),t.jsModuleDiagnostics&&X(o,t.jsModuleDiagnostics,"js-module-diagnostics");const n=(e,o,t)=>{const n=e;n.behavior=o,t?(n.isCore=!0,z.push(n)):W.push(n)};if(t.coreAssembly)for(let e=0;e<t.coreAssembly.length;e++)n(t.coreAssembly[e],"assembly",!0);if(t.assembly)for(let e=0;e<t.assembly.length;e++)n(t.assembly[e],"assembly",!t.coreAssembly);if(0!=e.debugLevel&&Ue.isDebuggingSupported()){if(t.corePdb)for(let e=0;e<t.corePdb.length;e++)n(t.corePdb[e],"pdb",!0);if(t.pdb)for(let e=0;e<t.pdb.length;e++)n(t.pdb[e],"pdb",!t.corePdb)}if(e.loadAllSatelliteResources&&t.satelliteResources)for(const e in t.satelliteResources)for(let o=0;o<t.satelliteResources[e].length;o++){const r=t.satelliteResources[e][o];r.culture=e,n(r,"resource",!t.coreAssembly)}if(t.coreVfs)for(let e=0;e<t.coreVfs.length;e++)n(t.coreVfs[e],"vfs",!0);if(t.vfs)for(let e=0;e<t.vfs.length;e++)n(t.vfs[e],"vfs",!t.coreVfs);const r=P(e);if(r&&t.icu)for(let e=0;e<t.icu.length;e++){const o=t.icu[e];o.name===r&&n(o,"icu",!1)}if(t.wasmSymbols)for(let e=0;e<t.wasmSymbols.length;e++)n(t.wasmSymbols[e],"symbols",!1)}if(e.appsettings)for(let o=0;o<e.appsettings.length;o++){const t=e.appsettings[o],n=be(t);"appsettings.json"!==n&&n!==`appsettings.${e.applicationEnvironment}.json`||W.push({name:t,behavior:"vfs",cache:"no-cache",useCredentials:!0})}e.assets=[...z,...W,...o]}async function se(e){const o=await ae(e);return await o.pendingDownloadInternal.response,o.buffer}async function ae(e){try{return await le(e)}catch(o){if(!Ue.enableDownloadRetry)throw o;if(Ce||Se)throw o;if(e.pendingDownload&&e.pendingDownloadInternal==e.pendingDownload)throw o;if(e.resolvedUrl&&-1!=e.resolvedUrl.indexOf("file://"))throw o;if(o&&404==o.status)throw o;e.pendingDownloadInternal=void 0,await Ue.allDownloadsQueued.promise;try{return Ue.diagnosticTracing&&p(`Retrying download '${e.name}'`),await le(e)}catch(o){return e.pendingDownloadInternal=void 0,await new Promise(e=>globalThis.setTimeout(e,100)),Ue.diagnosticTracing&&p(`Retrying download (2) '${e.name}' after delay`),await le(e)}}}async function le(e){for(;L;)await L.promise;try{++$,$==Ue.maxParallelDownloads&&(Ue.diagnosticTracing&&p("Throttling further parallel downloads"),L=r());const o=await async function(e){if(e.pendingDownload&&(e.pendingDownloadInternal=e.pendingDownload),e.pendingDownloadInternal&&e.pendingDownloadInternal.response)return e.pendingDownloadInternal.response;if(e.buffer){const o=await e.buffer;return e.resolvedUrl||(e.resolvedUrl="undefined://"+e.name),e.pendingDownloadInternal={url:e.resolvedUrl,name:e.name,response:Promise.resolve({ok:!0,arrayBuffer:()=>o,json:()=>JSON.parse(new TextDecoder("utf-8").decode(o)),text:()=>new TextDecoder("utf-8").decode(o),headers:{get:()=>{}}})},e.pendingDownloadInternal.response}const o=e.loadRemote&&Ue.config.remoteSources?Ue.config.remoteSources:[""];let t;for(let n of o){n=n.trim(),"./"===n&&(n="");const o=ce(e,n);e.name===o?Ue.diagnosticTracing&&p(`Attempting to download '${o}'`):Ue.diagnosticTracing&&p(`Attempting to download '${o}' for ${e.name}`);try{e.resolvedUrl=o;const n=fe(e);if(e.pendingDownloadInternal=n,t=await n.response,!t||!t.ok)continue;return t}catch(e){t||(t={ok:!1,url:o,status:0,statusText:""+e});continue}}const n=e.isOptional||e.name.match(/\.pdb$/)&&Ue.config.ignorePdbLoadErrors;if(t||Ve(!1,`Response undefined ${e.name}`),!n){const o=new Error(`download '${t.url}' for ${e.name} failed ${t.status} ${t.statusText}`);throw o.status=t.status,o}h(`optional download '${t.url}' for ${e.name} failed ${t.status} ${t.statusText}`)}(e);return o?(Q[e.behavior]||(e.buffer=await o.arrayBuffer(),++Ue.actual_downloaded_assets_count),e):e}finally{if(--$,L&&$==Ue.maxParallelDownloads-1){Ue.diagnosticTracing&&p("Resuming more parallel downloads");const e=L;L=void 0,e.promise_control.resolve()}}}function ce(e,o){let t;return null==o&&Ve(!1,`sourcePrefix must be provided for ${e.name}`),e.resolvedUrl?t=e.resolvedUrl:(t=""===o?"assembly"===e.behavior||"pdb"===e.behavior?e.name:"resource"===e.behavior&&e.culture&&""!==e.culture?`${e.culture}/${e.name}`:e.name:o+e.name,t=de(Ue.locateFile(t),e.behavior)),t&&"string"==typeof t||Ve(!1,"attemptUrl need to be path or url string"),t}function de(e,o){return Ue.modulesUniqueQuery&&q[o]&&(e+=Ue.modulesUniqueQuery),e}let ue=0;const me=new Set;function fe(e){try{e.resolvedUrl||Ve(!1,"Request's resolvedUrl must be set");const o=function(e){let o=e.resolvedUrl;if(Ue.loadBootResource){const t=pe(e);if(t instanceof Promise)return t;"string"==typeof t&&(o=t)}const t={};return e.cache?t.cache=e.cache:Ue.config.disableNoCacheFetch||(t.cache="no-cache"),e.useCredentials?t.credentials="include":!Ue.config.disableIntegrityCheck&&e.hash&&(t.integrity=e.hash),Ue.fetch_like(o,t)}(e),t={name:e.name,url:e.resolvedUrl,response:o};return me.add(e.name),t.response.then(()=>{"assembly"==e.behavior&&Ue.loadedAssemblies.push(e.name),ue++,Ue.onDownloadResourceProgress&&Ue.onDownloadResourceProgress(ue,me.size)}),t}catch(o){const t={ok:!1,url:e.resolvedUrl,status:500,statusText:"ERR29: "+o,arrayBuffer:()=>{throw o},json:()=>{throw o}};return{name:e.name,url:e.resolvedUrl,response:Promise.resolve(t)}}}const ge={resource:"assembly",assembly:"assembly",pdb:"pdb",icu:"globalization",vfs:"configuration",manifest:"manifest",dotnetwasm:"dotnetwasm","js-module-dotnet":"dotnetjs","js-module-native":"dotnetjs","js-module-runtime":"dotnetjs"};function pe(e){var o;if(Ue.loadBootResource){const t=null!==(o=e.hash)&&void 0!==o?o:"",n=e.resolvedUrl,r=ge[e.behavior];if(r){const o=Ue.loadBootResource(r,e.name,n,t,e.behavior);return"string"==typeof o?function(e){return"string"!=typeof e&&Ve(!1,"url must be a string"),!N(e)&&0!==e.indexOf("./")&&0!==e.indexOf("../")&&globalThis.URL&&globalThis.document&&globalThis.document.baseURI&&(e=new URL(e,globalThis.document.baseURI).toString()),e}(o):o}}}function he(e){e.pendingDownloadInternal=null,e.pendingDownload=null,e.buffer=null,e.moduleExports=null}function be(e){let o=e.lastIndexOf("/");return o>=0&&o++,e.substring(o)}async function we(e){e&&await Promise.all((null!=e?e:[]).map(e=>async function(e){try{const o=e.name;if(!e.moduleExports){const t=de(Ue.locateFile(o),"js-module-library-initializer");Ue.diagnosticTracing&&p(`Attempting to import '${t}' for ${e}`),e.moduleExports=await import(/*! webpackIgnore: true */t)}Ue.libraryInitializers.push({scriptName:o,exports:e.moduleExports})}catch(o){w(`Failed to import library initializer '${e}': ${o}`)}}(e)))}async function ye(e,o){if(!Ue.libraryInitializers)return;const t=[];for(let n=0;n<Ue.libraryInitializers.length;n++){const r=Ue.libraryInitializers[n];r.exports[e]&&t.push(ve(r.scriptName,e,()=>r.exports[e](...o)))}await Promise.all(t)}async function ve(e,o,t){try{await t()}catch(t){throw w(`Failed to invoke '${o}' on library initializer '${e}': ${t}`),eo(1,t),t}}function _e(e,o){if(e===o)return e;const t={...o};return void 0!==t.assets&&t.assets!==e.assets&&(t.assets=[...e.assets||[],...t.assets||[]]),void 0!==t.resources&&(t.resources=Te(e.resources||{assembly:[],jsModuleNative:[],jsModuleRuntime:[],wasmNative:[]},t.resources)),void 0!==t.environmentVariables&&(t.environmentVariables={...e.environmentVariables||{},...t.environmentVariables||{}}),void 0!==t.runtimeOptions&&t.runtimeOptions!==e.runtimeOptions&&(t.runtimeOptions=[...e.runtimeOptions||[],...t.runtimeOptions||[]]),Object.assign(e,t)}function Ae(e,o){if(e===o)return e;const t={...o};return t.config&&(e.config||(e.config={}),t.config=_e(e.config,t.config)),Object.assign(e,t)}function Te(e,o){if(e===o)return e;const t={...o};return void 0!==t.coreAssembly&&(t.coreAssembly=[...e.coreAssembly||[],...t.coreAssembly||[]]),void 0!==t.assembly&&(t.assembly=[...e.assembly||[],...t.assembly||[]]),void 0!==t.lazyAssembly&&(t.lazyAssembly=[...e.lazyAssembly||[],...t.lazyAssembly||[]]),void 0!==t.corePdb&&(t.corePdb=[...e.corePdb||[],...t.corePdb||[]]),void 0!==t.pdb&&(t.pdb=[...e.pdb||[],...t.pdb||[]]),void 0!==t.jsModuleNative&&(t.jsModuleNative=[...e.jsModuleNative||[],...t.jsModuleNative||[]]),void 0!==t.jsModuleDiagnostics&&(t.jsModuleDiagnostics=[...e.jsModuleDiagnostics||[],...t.jsModuleDiagnostics||[]]),void 0!==t.jsModuleRuntime&&(t.jsModuleRuntime=[...e.jsModuleRuntime||[],...t.jsModuleRuntime||[]]),void 0!==t.wasmSymbols&&(t.wasmSymbols=[...e.wasmSymbols||[],...t.wasmSymbols||[]]),void 0!==t.wasmNative&&(t.wasmNative=[...e.wasmNative||[],...t.wasmNative||[]]),void 0!==t.icu&&(t.icu=[...e.icu||[],...t.icu||[]]),void 0!==t.satelliteResources&&(t.satelliteResources=function(e,o){if(e===o)return e;for(const t in o)e[t]=[...e[t]||[],...o[t]||[]];return e}(e.satelliteResources||{},t.satelliteResources||{})),void 0!==t.modulesAfterConfigLoaded&&(t.modulesAfterConfigLoaded=[...e.modulesAfterConfigLoaded||[],...t.modulesAfterConfigLoaded||[]]),void 0!==t.modulesAfterRuntimeReady&&(t.modulesAfterRuntimeReady=[...e.modulesAfterRuntimeReady||[],...t.modulesAfterRuntimeReady||[]]),void 0!==t.extensions&&(t.extensions={...e.extensions||{},...t.extensions||{}}),void 0!==t.vfs&&(t.vfs=[...e.vfs||[],...t.vfs||[]]),Object.assign(e,t)}function xe(){const e=Ue.config;if(e.environmentVariables=e.environmentVariables||{},e.runtimeOptions=e.runtimeOptions||[],e.resources=e.resources||{assembly:[],jsModuleNative:[],jsModuleRuntime:[],wasmNative:[],vfs:[],satelliteResources:{}},e.assets){Ue.diagnosticTracing&&p("config.assets is deprecated, use config.resources instead");for(const o of e.assets){const t={};switch(o.behavior){case"assembly":t.assembly=[o];break;case"pdb":t.pdb=[o];break;case"resource":t.satelliteResources={},t.satelliteResources[o.culture]=[o];break;case"icu":t.icu=[o];break;case"symbols":t.wasmSymbols=[o];break;case"vfs":t.vfs=[o];break;case"dotnetwasm":t.wasmNative=[o];break;case"js-module-runtime":t.jsModuleRuntime=[o];break;case"js-module-native":t.jsModuleNative=[o];break;case"js-module-diagnostics":t.jsModuleDiagnostics=[o];break;case"js-module-dotnet":break;default:throw new Error(`Unexpected behavior ${o.behavior} of asset ${o.name}`)}Te(e.resources,t)}}e.debugLevel,void 0===e.virtualWorkingDirectory&&(e.virtualWorkingDirectory=Ie),e.applicationEnvironment||(e.applicationEnvironment="Production"),Number.isInteger(e.pthreadPoolInitialSize)||(e.pthreadPoolInitialSize=7),Number.isInteger(e.pthreadPoolUnusedSize)||(e.pthreadPoolUnusedSize=1),null==e.jsThreadBlockingMode&&(e.jsThreadBlockingMode="PreventSynchronousJSExport"),void 0===e.environmentVariables.MONO_SLEEP_ABORT_LIMIT&&(e.environmentVariables.MONO_SLEEP_ABORT_LIMIT="5000"),e.applicationCulture&&(e.environmentVariables.LANG=`${e.applicationCulture}.UTF-8`),ke.diagnosticTracing=Ue.diagnosticTracing=!!e.diagnosticTracing,ke.waitForDebugger=e.waitForDebugger,Ue.maxParallelDownloads=e.maxParallelDownloads||Ue.maxParallelDownloads,Ue.enableDownloadRetry=void 0!==e.enableDownloadRetry?e.enableDownloadRetry:Ue.enableDownloadRetry}let Ee=!1;async function Re(e){var o;if(Ee)await Ue.afterConfigLoaded.promise;else try{if(Ee=!0,xe(),await we(null===(o=Ue.config.resources)||void 0===o?void 0:o.modulesAfterConfigLoaded),await ye("onRuntimeConfigLoaded",[Ue.config]),e.onConfigLoaded)try{await e.onConfigLoaded(Ue.config,Le),xe()}catch(e){throw y("onConfigLoaded() failed",e),e}xe(),Ue.afterConfigLoaded.promise_control.resolve(Ue.config)}catch(o){const t=`Failed to initialize config ${o} ${null==o?void 0:o.stack}`;throw Ue.config=e.config=Object.assign(Ue.config,{message:t,error:o,isError:!0}),eo(1,new Error(t)),o}}function je(){return!!globalThis.navigator&&(Ue.isChromium||Ue.isFirefox)}const Se="object"==typeof process&&"object"==typeof process.versions&&"string"==typeof process.versions.node,Me="function"==typeof importScripts,De=Me&&"undefined"!=typeof dotnetSidecar,Pe=Me&&!De,Oe="object"==typeof window||Me&&!Se,Ce=!Oe&&!Se,Ie="/";let ke={},Ue={},Ne={},Le={},$e={},ze=!1;const We={},Fe={config:We},Be={mono:{},binding:{},internal:$e,module:Fe,loaderHelpers:Ue,runtimeHelpers:ke,diagnosticHelpers:Ne,api:Le};function Ve(e,o){if(e)return;const t="Assert failed: "+("function"==typeof o?o():o),n=new Error(t);y(t,n),ke.nativeAbort(n)}function Je(){return void 0!==Ue.exitCode}function qe(){return ke.runtimeReady&&!Je()}function He(){Je()&&Ve(!1,`.NET runtime already exited with ${Ue.exitCode} ${Ue.exitReason}. You can use dotnet.runMain() which doesn't exit the runtime.`),Pe?ke.runtimeReady||Ve(!1,"The WebWorker is not attached to the runtime. See https://github.com/dotnet/runtime/blob/main/src/mono/wasm/threads.md#JS-interop-on-dedicated-threads"):ke.runtimeReady||Ve(!1,".NET runtime didn't start yet. Please call dotnet.create() first.")}function Qe(){Oe&&(globalThis.addEventListener("unhandledrejection",to),globalThis.addEventListener("error",no))}let Ze,Ge;function Ke(){Ze=Fe.onAbort,Ge=Fe.onExit,Fe.onAbort=Ye,Fe.onExit=Xe}function Xe(e){Ge&&Ge(e),eo(e,Ue.exitReason)}function Ye(e){var o;if(Ze&&Ze(e||Ue.exitReason),(null===(o=Ue.config)||void 0===o?void 0:o.dumpThreadsOnNonZeroExit)&&ke.mono_wasm_print_thread_dump&&void 0===Ue.exitCode)try{ke.mono_wasm_print_thread_dump()}catch(e){}eo(1,e||Ue.exitReason)}function eo(e,o){var t,n;const r=o&&"object"==typeof o;e=r&&"number"==typeof o.status?o.status:void 0===e?-1:e;const i=r&&"string"==typeof o.message?o.message:""+o;(o=r?o:ke.ExitStatus?function(e,o){const t=new ke.ExitStatus(e);return t.message=o,t.toString=()=>o,t}(e,i):new Error("Exit with code "+e+" "+i)).status=e,o.message||(o.message=i);const s=""+(o.stack||(new Error).stack);try{Object.defineProperty(o,"stack",{get:()=>s})}catch(e){}const a=!!o.silent;if(o.silent=!0,Je())Ue.diagnosticTracing&&p("mono_exit called after exit");else{try{Fe.onAbort==Ye&&(Fe.onAbort=Ze),Fe.onExit==Xe&&(Fe.onExit=Ge),Oe&&(globalThis.removeEventListener("unhandledrejection",to),globalThis.removeEventListener("error",no)),ke.runtimeReady?(ke.jiterpreter_dump_stats&&ke.jiterpreter_dump_stats(!1),0===e&&(null===(t=Ue.config)||void 0===t?void 0:t.interopCleanupOnExit)&&ke.forceDisposeProxies(!0,!0),0!==e&&(null===(n=Ue.config)||void 0===n?void 0:n.dumpThreadsOnNonZeroExit)&&ke.dumpThreads()):(Ue.diagnosticTracing&&p(`abort_startup, reason: ${o}`),function(e){Ue.allDownloadsQueued.promise_control.reject(e),Ue.allDownloadsFinished.promise_control.reject(e),Ue.afterConfigLoaded.promise_control.reject(e),Ue.wasmCompilePromise.promise_control.reject(e),Ue.runtimeModuleLoaded.promise_control.reject(e),ke.dotnetReady&&(ke.dotnetReady.promise_control.reject(e),ke.afterInstantiateWasm.promise_control.reject(e),ke.afterPreRun.promise_control.reject(e),ke.beforeOnRuntimeInitialized.promise_control.reject(e),ke.afterOnRuntimeInitialized.promise_control.reject(e),ke.afterPostRun.promise_control.reject(e))}(o))}catch(e){w("mono_exit A failed",e)}try{a||(function(e,o){if(0!==e&&o){const e=ke.ExitStatus&&o instanceof ke.ExitStatus?p:y;"string"==typeof o?e(o):(void 0===o.stack&&(o.stack=(new Error).stack+""),o.message?e(ke.stringify_as_error_with_stack?ke.stringify_as_error_with_stack(o.message+"\n"+o.stack):o.message+"\n"+o.stack):e(JSON.stringify(o)))}!Pe&&Ue.config&&(Ue.config.logExitCode?Ue.config.forwardConsole?R("WASM EXIT "+e):b("WASM EXIT "+e):Ue.config.forwardConsole&&R())}(e,o),function(e){if(Oe&&!Pe&&Ue.config&&Ue.config.appendElementOnExit&&document){const o=document.createElement("label");o.id="tests_done",0!==e&&(o.style.background="red"),o.innerHTML=""+e,document.body.appendChild(o)}}(e))}catch(e){w("mono_exit B failed",e)}Ue.exitCode=e,Ue.exitReason||(Ue.exitReason=o),!Pe&&ke.runtimeReady&&Fe.runtimeKeepalivePop()}if(Ue.config&&Ue.config.asyncFlushOnExit&&0===e)throw(async()=>{try{await async function(){if(Se)try{const e=await import(/*! webpackIgnore: true */"process"),o=e=>new Promise((o,t)=>{e.on("error",t),e.end("","utf8",o)}),t=o(e.stderr),n=o(e.stdout);let r;const i=new Promise(e=>{r=setTimeout(()=>e("timeout"),1e3)});await Promise.race([Promise.all([n,t]),i]),clearTimeout(r)}catch(e){y(`flushing std* streams failed: ${e}`)}}()}finally{oo(e,o)}})(),o;oo(e,o)}function oo(e,o){if(Pe&&ke.runtimeReady&&ke.nativeAbort)throw ke.nativeAbort(o),o;if(ke.runtimeReady&&ke.nativeExit)try{ke.nativeExit(e)}catch(e){!ke.ExitStatus||e instanceof ke.ExitStatus||w("set_exit_code_and_quit_now failed: "+e.toString())}if(0!==e||!Oe)throw Se?process.exit(e):ke.quit&&ke.quit(e,o),o}function to(e){ro(e,e.reason,"rejection")}function no(e){ro(e,e.error,"error")}function ro(e,o,t){e.preventDefault();try{o||(o=new Error("Unhandled "+t)),void 0===o.stack&&(o.stack=(new Error).stack),o.stack=o.stack+"",o.silent||(y("Unhandled error:",o),eo(1,o))}catch(e){}}!function(n){if(ze)throw new Error("Loader module already loaded");ze=!0,ke=n.runtimeHelpers,Ue=n.loaderHelpers,Ne=n.diagnosticHelpers,Le=n.api,$e=n.internal,Object.assign(Le,{INTERNAL:$e,invokeLibraryInitializers:ye}),Object.assign(n.module,{config:_e(We,{environmentVariables:{}})});const a={mono_wasm_bindings_is_ready:!1,config:n.module.config,diagnosticTracing:!1,nativeAbort:e=>{throw e||new Error("abort")},nativeExit:e=>{throw new Error("exit:"+e)}},l={gitHash:"aedfc7cec62a787a62043a19e07252daedd0a669",config:n.module.config,diagnosticTracing:!1,maxParallelDownloads:16,enableDownloadRetry:!0,_loaded_files:[],loadedFiles:[],loadedAssemblies:[],libraryInitializers:[],workerNextNumber:1,actual_downloaded_assets_count:0,actual_instantiated_assets_count:0,expected_downloaded_assets_count:0,expected_instantiated_assets_count:0,afterConfigLoaded:r(),allDownloadsQueued:r(),allDownloadsFinished:r(),wasmCompilePromise:r(),runtimeModuleLoaded:r(),loadingWorkers:r(),is_exited:Je,is_runtime_running:qe,assert_runtime_running:He,mono_exit:eo,createPromiseController:r,getPromiseController:i,assertIsControllablePromise:s,mono_download_assets:ne,resolve_single_asset_path:oe,setup_proxy_console:E,set_thread_prefix:g,installUnhandledErrorHandler:Qe,retrieve_asset_download:se,invokeLibraryInitializers:ye,isDebuggingSupported:je,exceptionsFinal:e,simd:t,relaxedSimd:o};Object.assign(ke,a),Object.assign(Ue,l)}(Be);let io,so,ao,lo=!1,co=!1;async function uo(e){if(!co){if(co=!0,Oe&&Ue.config.forwardConsole&&void 0!==globalThis.WebSocket&&E("main",globalThis.console,globalThis.location.origin),Fe||Ve(!1,"Null moduleConfig"),Ue.config||Ve(!1,"Null moduleConfig.config"),"function"==typeof e){const o=e(Be.api);if(o.ready)throw new Error("Module.ready couldn't be redefined.");Object.assign(Fe,o),Ae(Fe,o)}else{if("object"!=typeof e)throw new Error("Can't use moduleFactory callback of createDotnetRuntime function.");Ae(Fe,e)}await C(Fe)}}async function mo(e){return await uo(e),Ue.config.exitOnUnhandledError&&Qe(),Ke(),async function(){var e;await Re(Fe),ie();const o=fo();(async function(){try{const e=oe("dotnetwasm");await ae(e),e&&e.pendingDownloadInternal&&e.pendingDownloadInternal.response||Ve(!1,"Can't load dotnet.native.wasm");const o=await e.pendingDownloadInternal.response,t=o.headers&&o.headers.get?o.headers.get("Content-Type"):void 0;let n;if("function"==typeof WebAssembly.compileStreaming&&"application/wasm"===t)n=await WebAssembly.compileStreaming(o);else{Oe&&"application/wasm"!==t&&w('WebAssembly resource does not have the expected content type "application/wasm", so falling back to slower ArrayBuffer instantiation.');const e=await o.arrayBuffer();Ue.diagnosticTracing&&p("instantiate_wasm_module buffered"),n=Ce?await Promise.resolve(new WebAssembly.Module(e)):await WebAssembly.compile(e)}e.pendingDownloadInternal=null,e.pendingDownload=null,e.buffer=null,e.moduleExports=null,Ue.wasmCompilePromise.promise_control.resolve(n)}catch(e){Ue.wasmCompilePromise.promise_control.reject(e)}})(),setTimeout(async()=>{try{D(),function(){const e=[];for(let o=0;o<Ue.config.pthreadPoolInitialSize;o++){const o=Ue.workerNextNumber++,t=new Worker(Ue.scriptUrl,{name:"dotnet-worker-"+o.toString().padStart(3,"0"),type:"module"});t.info={workerNumber:o,pthreadId:0,reuseCount:0,updateCount:0,threadPrefix:"          -    ",threadName:"emscripten-pool"},t.queue=[],t.handler=e=>t.queue.push(e),t.addEventListener("message",t.handler),e.push(t)}Ue.loadingWorkers.promise_control.resolve(e)}(),await ne()}catch(e){eo(1,e)}},0);const t=await Promise.all(o);return await go(t),await ke.dotnetReady.promise,await we(null===(e=Ue.config.resources)||void 0===e?void 0:e.modulesAfterRuntimeReady),await ye("onRuntimeReady",[Be.api]),Le}()}function fo(){const e=oe("js-module-runtime"),o=oe("js-module-native");if(io&&so)return[io,so,ao];"object"==typeof e.moduleExports?io=e.moduleExports:(Ue.diagnosticTracing&&p(`Attempting to import '${e.resolvedUrl}' for ${e.name}`),io=import(/*! webpackIgnore: true */e.resolvedUrl)),"object"==typeof o.moduleExports?so=o.moduleExports:(Ue.diagnosticTracing&&p(`Attempting to import '${o.resolvedUrl}' for ${o.name}`),so=import(/*! webpackIgnore: true */o.resolvedUrl));const t=ee("js-module-diagnostics");return t&&("object"==typeof t.moduleExports?ao=t.moduleExports:(Ue.diagnosticTracing&&p(`Attempting to import '${t.resolvedUrl}' for ${t.name}`),ao=import(/*! webpackIgnore: true */t.resolvedUrl))),[io,so,ao]}async function go(e){const{initializeExports:o,initializeReplacements:t,configureRuntimeStartup:n,configureEmscriptenStartup:r,configureWorkerStartup:i,setRuntimeGlobals:s,passEmscriptenInternals:a}=e[0],{default:l}=e[1],c=e[2];s(Be),o(Be),c&&c.setRuntimeGlobals(Be),await n(Fe),Ue.runtimeModuleLoaded.promise_control.resolve(),l(()=>(Object.assign(Fe,{__dotnet_runtime:{initializeReplacements:t,configureEmscriptenStartup:r,configureWorkerStartup:i,passEmscriptenInternals:a}}),Fe)).catch(e=>{if(e.message&&e.message.toLowerCase().includes("out of memory"))throw new Error(".NET runtime has failed to start, because too much memory was requested. Please decrease the memory by adjusting EmccMaximumHeapSize.");throw e})}Pe&&async function(){(function(){const e=new MessageChannel,o=e.port1,t=e.port2;o.addEventListener("message",e=>{e.data.webcilModules&&(globalThis.__monoWebcilModules=e.data.webcilModules),function(e){const o=JSON.parse(e.config),t=JSON.parse(e.monoThreadInfo);Fe.config=o,Fe.wasmModule=e.wasmModule,Fe.wasmMemory=e.wasmMemory,Fe.handlers=e.handlers,lo?Ue.diagnosticTracing&&p("mono config already received"):(_e(Ue.config,o),ke.monoThreadInfo=t,xe(),Ue.diagnosticTracing&&p("mono config received"),lo=!0,Ue.afterConfigLoaded.promise_control.resolve(Ue.config),Oe&&o.forwardConsole&&void 0!==globalThis.WebSocket&&Ue.setup_proxy_console("worker-idle",console,globalThis.location.origin))}(e.data),o.close(),t.close()},{once:!0}),o.start(),self.postMessage({[a]:{monoCmd:"preload",port:t}},[t])})(),await Ue.afterConfigLoaded.promise,function(){const e=Ue.config;e.assets||Ve(!1,"config.assets must be defined");for(const o of e.assets)Y(o),G[o.behavior]&&W.push(o)}(),await C(Fe);const e=fo(),o=await Promise.all(e);return globalThis.name="em-pthread",await go(o),Ue.config.exitOnUnhandledError&&Qe(),Ke(),Oe&&Ue.config.forwardConsole&&void 0!==globalThis.WebSocket&&E("main",globalThis.console,globalThis.location.origin),await ne(),self.dispatchEvent(new MessageEvent("message",{data:{cmd:1,handlers:Fe.handlers,wasmMemory:Fe.wasmMemory,wasmModule:Fe.wasmModule}})),Fe}().catch(e=>eo(1,e));const po=new class{withModuleConfig(e){try{return Ae(Fe,e),this}catch(e){throw eo(1,e),e}}withInterpreterPgo(e,o){try{return _e(We,{interpreterPgo:e,interpreterPgoSaveDelay:o}),We.runtimeOptions?We.runtimeOptions.push("--interp-pgo-recording"):We.runtimeOptions=["--interp-pgo-recording"],this}catch(e){throw eo(1,e),e}}withConfig(e){try{return _e(We,e),this}catch(e){throw eo(1,e),e}}withConfigSrc(e){return this}withVirtualWorkingDirectory(e){try{return e&&"string"==typeof e||Ve(!1,"must be directory path"),_e(We,{virtualWorkingDirectory:e}),this}catch(e){throw eo(1,e),e}}withEnvironmentVariable(e,o){try{const t={};return t[e]=o,_e(We,{environmentVariables:t}),this}catch(e){throw eo(1,e),e}}withEnvironmentVariables(e){try{return e&&"object"==typeof e||Ve(!1,"must be dictionary object"),_e(We,{environmentVariables:e}),this}catch(e){throw eo(1,e),e}}withDiagnosticTracing(e){try{return"boolean"!=typeof e&&Ve(!1,"must be boolean"),_e(We,{diagnosticTracing:e}),this}catch(e){throw eo(1,e),e}}withDebugging(e){try{return null!=e&&"number"==typeof e||Ve(!1,"must be number"),_e(We,{debugLevel:e}),this}catch(e){throw eo(1,e),e}}withApplicationArguments(...e){try{return e&&Array.isArray(e)||Ve(!1,"must be array of strings"),_e(We,{applicationArguments:e}),this}catch(e){throw eo(1,e),e}}withRuntimeOptions(e){try{return e&&Array.isArray(e)||Ve(!1,"must be array of strings"),We.runtimeOptions?We.runtimeOptions.push(...e):We.runtimeOptions=e,this}catch(e){throw eo(1,e),e}}withMainAssembly(e){try{return _e(We,{mainAssemblyName:e}),this}catch(e){throw eo(1,e),e}}withApplicationArgumentsFromQuery(){try{if(!globalThis.window)throw new Error("Missing window to the query parameters from");if(void 0===globalThis.URLSearchParams)throw new Error("URLSearchParams is supported");const e=new URLSearchParams(globalThis.window.location.search).getAll("arg");return this.withApplicationArguments(...e)}catch(e){throw eo(1,e),e}}withApplicationEnvironment(e){try{return _e(We,{applicationEnvironment:e}),this}catch(e){throw eo(1,e),e}}withApplicationCulture(e){try{return _e(We,{applicationCulture:e}),this}catch(e){throw eo(1,e),e}}withResourceLoader(e){try{return Ue.loadBootResource=e,this}catch(e){throw eo(1,e),e}}async download(){try{await async function(){uo(Fe),await Re(Fe),ie(),D(),ne(),await Ue.allDownloadsFinished.promise}()}catch(e){throw eo(1,e),e}}async create(){try{return this.instance||(this.instance=await async function(){return await mo(Fe),Be.api}()),this.instance}catch(e){throw eo(1,e),e}}run(){return this.runMainAndExit()}async runMainAndExit(){try{return Fe.config||Ve(!1,"Null moduleConfig.config"),this.instance||await this.create(),this.instance.runMainAndExit()}catch(e){throw eo(1,e),e}}async runMain(){try{return Fe.config||Ve(!1,"Null moduleConfig.config"),this.instance||await this.create(),this.instance.runMain()}catch(e){throw eo(1,e),e}}},ho=eo,bo=mo;Ce||"function"==typeof globalThis.URL||Ve(!1,"This browser/engine doesn't support URL API. Please use a modern version."),"function"!=typeof globalThis.BigInt64Array&&Ve(!1,"This browser/engine doesn't support BigInt64Array API. Please use a modern version. See also https://learn.microsoft.com/aspnet/core/blazor/supported-platforms"),globalThis.performance&&"function"==typeof globalThis.performance.now||Ve(!1,"This browser/engine doesn't support performance.now. Please use a modern version."),Ce||globalThis.crypto&&"object"==typeof globalThis.crypto.subtle||Ve(!1,"This engine doesn't support crypto.subtle. Please use a modern version."),Ce||globalThis.crypto&&"function"==typeof globalThis.crypto.getRandomValues||Ve(!1,"This engine doesn't support crypto.getRandomValues. Please use a modern version."),Se&&"function"!=typeof process.exit&&Ve(!1,"This engine doesn't support process.exit. Please use a modern version."),(Ce||Se)&&Ve(!1,"This build of dotnet is multi-threaded, it doesn't support shell environments like V8 or NodeJS."),void 0===globalThis.SharedArrayBuffer&&Ve(!1,"SharedArrayBuffer is not enabled on this page. Please use a modern browser and set Cross-Origin-Opener-Policy and Cross-Origin-Embedder-Policy http headers."),"function"!=typeof globalThis.EventTarget&&Ve(!1,"This browser/engine doesn't support EventTarget API. Please use a modern version. See also https://learn.microsoft.com/aspnet/core/blazor/supported-platforms"),po.withConfig(/*json-start*/{
  "mainAssemblyName": "IkvmWasm",
  "resources": {
    "hash": "sha256-s7RE96w/FcPPkROM9kA83A5G24WvAgP19iIwQXsikEU=",
    "jsModuleNative": [
      {
        "name": "dotnet.native.jmh1fhwqxe.js"
      }
    ],
    "jsModuleRuntime": [
      {
        "name": "dotnet.runtime.ogjmpucz1v.js"
      }
    ],
    "wasmNative": [
      {
        "name": "dotnet.native.b1sdgp2z8t.wasm",
        "hash": "sha256-L8Paxs7go4d6GbFpznwVCSXUh0HPwH3CWnOZW2n0vGU=",
        "cache": "force-cache"
      }
    ],
    "icu": [
      {
        "virtualPath": "icudt_CJK.dat",
        "name": "icudt_CJK.5lgyv9xn0b.dat",
        "hash": "sha256-eZuX0pntrUwNrAmFCMwpxJjFA3/Myi/rW2x9mEZ+Mbg=",
        "cache": "force-cache"
      },
      {
        "virtualPath": "icudt_EFIGS.dat",
        "name": "icudt_EFIGS.xyuimhy3ww.dat",
        "hash": "sha256-SQcxb+bdx2UXUCU9tFdOWCr4Ctk64xghCnr0JGLWWKQ=",
        "cache": "force-cache"
      },
      {
        "virtualPath": "icudt_no_CJK.dat",
        "name": "icudt_no_CJK.h0en30vv0c.dat",
        "hash": "sha256-T8YllylpxyWp9Aq4AiF+BMAxKXqYyzWB9RA5RqY19vs=",
        "cache": "force-cache"
      }
    ],
    "coreAssembly": [
      {
        "payloadSize": 53328,
        "virtualPath": "System.Collections.Concurrent.wasm",
        "name": "System.Collections.Concurrent.m6zsg7awgr.wasm",
        "hash": "sha256-Hs2D2d5SSC46qnasrY5W/AZoxHrHmif9VTJWfKtZ66I=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 102480,
        "virtualPath": "System.Collections.wasm",
        "name": "System.Collections.xo5c53m9bd.wasm",
        "hash": "sha256-L6e8achGID6xZh0jpCpc8jXFNSSKCPJuusAkKrY167E=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5460560,
        "virtualPath": "System.Private.CoreLib.wasm",
        "name": "System.Private.CoreLib.zx2bp11m79.wasm",
        "hash": "sha256-p9DWIMTgwcxPh9KzHNEe4Sp6x0+ZNlyltsGpRxctg0M=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 98896,
        "virtualPath": "System.Runtime.InteropServices.JavaScript.wasm",
        "name": "System.Runtime.InteropServices.JavaScript.3re0wh5q78.wasm",
        "hash": "sha256-UeGR2aSE3XK4pHDSWg8sAX5UIcSlPoCRHkCzakgpT7g=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 55888,
        "virtualPath": "System.Threading.Channels.wasm",
        "name": "System.Threading.Channels.qjdaime8y6.wasm",
        "hash": "sha256-Fq0t3tl63mx6/vSDpuyO9yRZoD3QBRnqmz8P55SvbR4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Threading.ThreadPool.wasm",
        "name": "System.Threading.ThreadPool.0hi4bk7rk3.wasm",
        "hash": "sha256-hCGsJCuSCfRti4ULuJeV90vlEutROaY/WYbOF4gIewQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 34384,
        "virtualPath": "System.Threading.wasm",
        "name": "System.Threading.e9xh0e1t3d.wasm",
        "hash": "sha256-XvUa+tTormCk6nwTJWCo/Wm/cA0hygjtSb3ESil6Y9w=",
        "cache": "force-cache"
      }
    ],
    "assembly": [
      {
        "payloadSize": 899152,
        "virtualPath": "IKVM.ByteCode.wasm",
        "name": "IKVM.ByteCode.g3yyu6lc1u.wasm",
        "hash": "sha256-HOcpDtSMKhxC0vP9jtOWI1Whv+G2umhyHx4eSsf4NOs=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 781904,
        "virtualPath": "IKVM.CoreLib.wasm",
        "name": "IKVM.CoreLib.mz94a7drkf.wasm",
        "hash": "sha256-kmFikHXRmXhRUp8R3AT6mj8HeXIGPuQGej2K5VY/GnE=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 86272592,
        "virtualPath": "IKVM.Java.wasm",
        "name": "IKVM.Java.yei5372sqz.wasm",
        "hash": "sha256-hpQhkjNQXx7YbXFgC85aS2ebWOaVMPzQ0JY5iNNElFA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 1237056,
        "virtualPath": "IKVM.Runtime.wasm",
        "name": "IKVM.Runtime.9kj3hq0w3l.wasm",
        "hash": "sha256-NyF2XygiTwSqaK6xeGT0/fwgB2uW5jktD3Wt/UHwixc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 105040,
        "virtualPath": "IkvmWasm.wasm",
        "name": "IkvmWasm.vbk3rihqqs.wasm",
        "hash": "sha256-q5xCmPKXbHAfxOybUuHW2Y6ef1LwX+kLiYgH/ZwbWGw=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 300624,
        "virtualPath": "Microsoft.CSharp.wasm",
        "name": "Microsoft.CSharp.o6vrr37itc.wasm",
        "hash": "sha256-oK1uQLI4QpBLWkIT8qxbiPRHDzMOTdr7+B1rUiCpIfk=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 32848,
        "virtualPath": "Microsoft.Extensions.Caching.Abstractions.wasm",
        "name": "Microsoft.Extensions.Caching.Abstractions.f2o42wjm5n.wasm",
        "hash": "sha256-18SzoBgaE+xSua9YqqKckdJpj2avvAsjfGeBeCMAwio=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 16464,
        "virtualPath": "Microsoft.Extensions.Configuration.Abstractions.wasm",
        "name": "Microsoft.Extensions.Configuration.Abstractions.xhx3zwpc22.wasm",
        "hash": "sha256-Vd+l6Oet7bpktlu8UwU7ReghOCowVufjsw92u13+1wE=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 56912,
        "virtualPath": "Microsoft.Extensions.DependencyInjection.Abstractions.wasm",
        "name": "Microsoft.Extensions.DependencyInjection.Abstractions.zwu1st3r2j.wasm",
        "hash": "sha256-w3K/pqW2Bf4I/YMa/ZQb1w+B0rGuC49tMO2Y0WMtEak=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 17488,
        "virtualPath": "Microsoft.Extensions.Diagnostics.Abstractions.wasm",
        "name": "Microsoft.Extensions.Diagnostics.Abstractions.0o2tww7gvj.wasm",
        "hash": "sha256-QD1qG/pbMRnz1kfbPuWB4Bf+wdq+WHJuZ7VvPDo+L30=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 11344,
        "virtualPath": "Microsoft.Extensions.FileProviders.Abstractions.wasm",
        "name": "Microsoft.Extensions.FileProviders.Abstractions.00ddbs4vgt.wasm",
        "hash": "sha256-EF7HPwZCeAkVEG9z9a5+4FvmG6aKXP76kPv0cLneEoo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 22096,
        "virtualPath": "Microsoft.Extensions.Hosting.Abstractions.wasm",
        "name": "Microsoft.Extensions.Hosting.Abstractions.krswe6y6kd.wasm",
        "hash": "sha256-oJ/LIMCkBeBL+JYe9xlfzPQCrajsTnA+Z/ztOXcNrnc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 56400,
        "virtualPath": "Microsoft.Extensions.Logging.Abstractions.wasm",
        "name": "Microsoft.Extensions.Logging.Abstractions.q6aadupz78.wasm",
        "hash": "sha256-EgfW6xfjb44ArFKJpkocem+hO0a/KRFX1H9HAgnLJpw=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 97872,
        "virtualPath": "Microsoft.Extensions.Options.wasm",
        "name": "Microsoft.Extensions.Options.b2jtz8ehm2.wasm",
        "hash": "sha256-PbexVHp4bUfafoTV62J+EW5CJgXc4sW9vULU3vjBHrk=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 35408,
        "virtualPath": "Microsoft.Extensions.Primitives.wasm",
        "name": "Microsoft.Extensions.Primitives.5e93s7wcca.wasm",
        "hash": "sha256-TWoLQsU31n1LWFeB2+PvgDpXLnmfW9KRSBjGNjhcOrE=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 418384,
        "virtualPath": "Microsoft.VisualBasic.Core.wasm",
        "name": "Microsoft.VisualBasic.Core.z7e33bp8lt.wasm",
        "hash": "sha256-QRaIqVsT+hWuJpPyZNE/L3QrK3zDBDAySb7p7DR1PbA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6736,
        "virtualPath": "Microsoft.VisualBasic.wasm",
        "name": "Microsoft.VisualBasic.58hb6zo7g3.wasm",
        "hash": "sha256-9Z2PSMfcNgVBXi67MyvG/FCaxCJAuaM3TAVOof05I3Q=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "Microsoft.Win32.Primitives.wasm",
        "name": "Microsoft.Win32.Primitives.f9gwq2ib1o.wasm",
        "hash": "sha256-rWPslYluJJ6ObVUECaX5z7cAT8ihTBvAekqnl4UunAw=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 22608,
        "virtualPath": "Microsoft.Win32.Registry.wasm",
        "name": "Microsoft.Win32.Registry.6sl7f9jpp3.wasm",
        "hash": "sha256-Bg1NF3GNvIwB4QDXfvUlKZ6SZlbsRRN9oCMiBWl+9Hs=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.AppContext.wasm",
        "name": "System.AppContext.zzpe1wnifs.wasm",
        "hash": "sha256-4XO9dtbossmKLjFeI7W1wVN6O7/wTZmn1KHNOmPAsMM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Buffers.wasm",
        "name": "System.Buffers.berjpi3dcs.wasm",
        "hash": "sha256-jT0PSaxBPeWI1ip8p/tEL8XyVFgKT3kkrAJO/0LBf7w=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 242256,
        "virtualPath": "System.Collections.Immutable.wasm",
        "name": "System.Collections.Immutable.typ8g4dsd1.wasm",
        "hash": "sha256-daVuwXWq0UNy71f054c6IKgSudOJUBq5EN/eBWagLdI=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 37456,
        "virtualPath": "System.Collections.NonGeneric.wasm",
        "name": "System.Collections.NonGeneric.ulj5ommjf1.wasm",
        "hash": "sha256-gkIyHEQQxsl3HPXbbifFwPZhtbnX7Gc+GfOoGc1H/+s=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 37456,
        "virtualPath": "System.Collections.Specialized.wasm",
        "name": "System.Collections.Specialized.4vbkimi2br.wasm",
        "hash": "sha256-EIMoHgiEtLw1W/HdjYJidbO94lo8FOb/PqMQLRPMvFQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 109136,
        "virtualPath": "System.ComponentModel.Annotations.wasm",
        "name": "System.ComponentModel.Annotations.p4glft4xgm.wasm",
        "hash": "sha256-6cd+07h2NRpslzU0UDZ536wo94G8Q+r/yn7Zl1K9/gc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6224,
        "virtualPath": "System.ComponentModel.DataAnnotations.wasm",
        "name": "System.ComponentModel.DataAnnotations.q1mae0bihm.wasm",
        "hash": "sha256-Hoy9v/fChCpwEg043XK/XDHr/ciYOOxXDWRN8Nvr2ZY=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 15952,
        "virtualPath": "System.ComponentModel.EventBasedAsync.wasm",
        "name": "System.ComponentModel.EventBasedAsync.ep9mt200oc.wasm",
        "hash": "sha256-ol/Eb3g6L+4fYfXSyuw3PnZVtwYy4mKn/5BZMaG/S/o=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 31824,
        "virtualPath": "System.ComponentModel.Primitives.wasm",
        "name": "System.ComponentModel.Primitives.fplo30j0xn.wasm",
        "hash": "sha256-45YJKGtrKwg1H/JqHMvYF6GWKQoBDF+ooKR4wZvmxSo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 307280,
        "virtualPath": "System.ComponentModel.TypeConverter.wasm",
        "name": "System.ComponentModel.TypeConverter.bfkb4cyt0d.wasm",
        "hash": "sha256-J9AP/ydp9n04XMjh81siq0Emi4Gsd06Vad9X2pVE2PQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.ComponentModel.wasm",
        "name": "System.ComponentModel.vrq1sw55ma.wasm",
        "hash": "sha256-y+kzWJBwTmAQ3b1nAaCxJRoCqwq0pY+I9SYz/qLsvxI=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 8784,
        "virtualPath": "System.Configuration.wasm",
        "name": "System.Configuration.j9js8phv1y.wasm",
        "hash": "sha256-edMBl1nNKkKz283AD9rAtHVFL04hyl/H13xiq7sLYqg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 43088,
        "virtualPath": "System.Console.wasm",
        "name": "System.Console.i3kcp6imbx.wasm",
        "hash": "sha256-viHhCXk5IPpqheCdh9GNgeRngk09WGovfYNQjvBWXKE=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 12368,
        "virtualPath": "System.Core.wasm",
        "name": "System.Core.9ujlujo1os.wasm",
        "hash": "sha256-sSHKUyUJ5+lpNCfAgJPf7ECoQ2d2A/uMP8htA9jprck=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 1007184,
        "virtualPath": "System.Data.Common.wasm",
        "name": "System.Data.Common.ltxygqf3di.wasm",
        "hash": "sha256-uUfJ1g3dyHhfDXM/UVMPCVFXe7XAyxFuglkzeka/3TU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Data.DataSetExtensions.wasm",
        "name": "System.Data.DataSetExtensions.oh474oz1zi.wasm",
        "hash": "sha256-fGYD6U8AFSkhpt7maluIC4n2HD7ffqiH9IWMYUGCofo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 14416,
        "virtualPath": "System.Data.wasm",
        "name": "System.Data.p7knby1p6j.wasm",
        "hash": "sha256-Fcl5Wfpwmqpi1c7SEcPHYe4vSQTMyBnKgdBiDHSXlqY=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Diagnostics.Contracts.wasm",
        "name": "System.Diagnostics.Contracts.i6gjenvhvs.wasm",
        "hash": "sha256-qpKN0hQA3L0FuAZV2N6iuG2L4pzQw//xVQXtu4nptSQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Diagnostics.Debug.wasm",
        "name": "System.Diagnostics.Debug.hxzw3fjulr.wasm",
        "hash": "sha256-5azusLRRxw8Ue8W7RPWBoR7CZazuTsBbO5G5NP64Yms=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 198224,
        "virtualPath": "System.Diagnostics.DiagnosticSource.wasm",
        "name": "System.Diagnostics.DiagnosticSource.s1utlx763s.wasm",
        "hash": "sha256-YIbAzqPVJ5BZNiWPLiMea9K6xQ3r232FVrqwvByyT4M=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 11856,
        "virtualPath": "System.Diagnostics.FileVersionInfo.wasm",
        "name": "System.Diagnostics.FileVersionInfo.xoypm4x5e8.wasm",
        "hash": "sha256-H86YuzEVZmy0i63p1uHYopk1YGN74FfwbRK1ueb4o68=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 58448,
        "virtualPath": "System.Diagnostics.Process.wasm",
        "name": "System.Diagnostics.Process.jixry5j05v.wasm",
        "hash": "sha256-a6h/oVnuyDJkeLCKYojp/urPfYd4oDeTU4fiL60Gh08=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 15440,
        "virtualPath": "System.Diagnostics.StackTrace.wasm",
        "name": "System.Diagnostics.StackTrace.c148zuxteu.wasm",
        "hash": "sha256-cFGqZibvp8AzQ72UhIm9cb7AYWOwn9MRrZEQOe+z4LU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 21072,
        "virtualPath": "System.Diagnostics.TextWriterTraceListener.wasm",
        "name": "System.Diagnostics.TextWriterTraceListener.qprbt0qwl3.wasm",
        "hash": "sha256-8sE/i6m0m9Tjqh9vGQFKiTO8b7O7GZ58MLI+wn4THlQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Diagnostics.Tools.wasm",
        "name": "System.Diagnostics.Tools.g03tu0s1u1.wasm",
        "hash": "sha256-gG0krnyhqJisBdZcZ24AYIjKSozKk3W3EG+2HmoFF9s=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 48208,
        "virtualPath": "System.Diagnostics.TraceSource.wasm",
        "name": "System.Diagnostics.TraceSource.3grwbyh83a.wasm",
        "hash": "sha256-DerH2steFQ7x/9Bn6ARi6Kp2l1PgM22HbyHiZyXPf+I=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Diagnostics.Tracing.wasm",
        "name": "System.Diagnostics.Tracing.vq9l1eiceh.wasm",
        "hash": "sha256-aSImyVeXzVmJ6KPjTzHTb2k05aadaXJdU2ZzI6+1ESY=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 54352,
        "virtualPath": "System.Drawing.Primitives.wasm",
        "name": "System.Drawing.Primitives.93o0wceu2u.wasm",
        "hash": "sha256-C1ZTZe9MFpTbhZleA5QC2y/5op0qQQ8OXgXnK1B70RM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 9808,
        "virtualPath": "System.Drawing.wasm",
        "name": "System.Drawing.9qet3dw4ki.wasm",
        "hash": "sha256-L9lshRPjw/yH8gyn2n98OGm/Ed0BiKkyNnaVZNsWpCU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Dynamic.Runtime.wasm",
        "name": "System.Dynamic.Runtime.pgfqrvpo0o.wasm",
        "hash": "sha256-N8jQ70VM6lvrBscORPfEkOgBdOR/tcKKDxTybVeJxeI=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 96848,
        "virtualPath": "System.Formats.Asn1.wasm",
        "name": "System.Formats.Asn1.jphe0sl4dm.wasm",
        "hash": "sha256-J5E+WAU/z2tcAX0iJGTDUQqs16g4ONKOQ4VBNx1cvNA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 30288,
        "virtualPath": "System.Formats.Tar.wasm",
        "name": "System.Formats.Tar.5hvs7ip6t3.wasm",
        "hash": "sha256-WY3Ob9JVovogGHLLAGgtJwkAx5zT7ONL4/4f11kuoEM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Globalization.Calendars.wasm",
        "name": "System.Globalization.Calendars.6z4an6azq4.wasm",
        "hash": "sha256-ThkY9evi3HS/Wdym4ut5GTlE8hwhzh4ruFNo+9rYHaw=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Globalization.Extensions.wasm",
        "name": "System.Globalization.Extensions.fsrmbpzi98.wasm",
        "hash": "sha256-0SoD8xdX22uFflHJ99klBy4EQ6KFgXlXC3lg2ejsN4U=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Globalization.wasm",
        "name": "System.Globalization.wcxbydql2y.wasm",
        "hash": "sha256-YOx4ZlG/S9TFuu4CUhYrsLhjZWofc0SY/+zso1TvvKY=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 17488,
        "virtualPath": "System.IO.Compression.Brotli.wasm",
        "name": "System.IO.Compression.Brotli.e6u00i4fhs.wasm",
        "hash": "sha256-Ot/cdG0hXSyZPgoKqGmT4vVtF4EFKghJngqMTOqDsEQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.IO.Compression.FileSystem.wasm",
        "name": "System.IO.Compression.FileSystem.sp9mfwdoga.wasm",
        "hash": "sha256-UGbJMvsT73futOYvJBP7a9Wozc9aiIkfXY6NJLddhmQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 56400,
        "virtualPath": "System.IO.Compression.ZipFile.wasm",
        "name": "System.IO.Compression.ZipFile.3n47xrmajr.wasm",
        "hash": "sha256-PwD7+Z/UD7wGDBe049bOj3Hw3HTPwRIzliLcLIbcjPM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 210512,
        "virtualPath": "System.IO.Compression.wasm",
        "name": "System.IO.Compression.21nqfa1rrq.wasm",
        "hash": "sha256-6mGfhIn+cJzXM33QKBFytoUtVcBVckg2B/mcxaIRpuI=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 21584,
        "virtualPath": "System.IO.FileSystem.AccessControl.wasm",
        "name": "System.IO.FileSystem.AccessControl.abgurqzgto.wasm",
        "hash": "sha256-FoF+h5GXklsurSImS/OBiAdiytDMNdMvZgrW+/Q91uo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 13392,
        "virtualPath": "System.IO.FileSystem.DriveInfo.wasm",
        "name": "System.IO.FileSystem.DriveInfo.8bvxsyr5p0.wasm",
        "hash": "sha256-PI/Z7Kyngga/zFrRIyjXebnn/xcUXfJDbHSZ2VtLQ5c=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.IO.FileSystem.Primitives.wasm",
        "name": "System.IO.FileSystem.Primitives.5w9uq4fm83.wasm",
        "hash": "sha256-leepLyGEU0hwIrIJxtJFyr/cj2w6xCtESyTy81jQY7w=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 22608,
        "virtualPath": "System.IO.FileSystem.Watcher.wasm",
        "name": "System.IO.FileSystem.Watcher.5rba341x9f.wasm",
        "hash": "sha256-AR251sTmNe4jtmdJ7L8uUZzCoteshHlL6wrtNm2hO5c=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.IO.FileSystem.wasm",
        "name": "System.IO.FileSystem.l6ntp06zc7.wasm",
        "hash": "sha256-YwzVTYcfpH741GVnaYo0WJK5xBC3TMXcw0zBfz31F9w=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 62544,
        "virtualPath": "System.IO.Hashing.wasm",
        "name": "System.IO.Hashing.bw4iwnem01.wasm",
        "hash": "sha256-tdpZA0hgO7mnZPpHMJp1Pelr6uXA38DXNBnbsB/7mUk=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 24144,
        "virtualPath": "System.IO.IsolatedStorage.wasm",
        "name": "System.IO.IsolatedStorage.dk002mbyt7.wasm",
        "hash": "sha256-I3NfDWV1GdbanNHh6Bd73P7aAnHtCsQIHCg5qZwuxjo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 38480,
        "virtualPath": "System.IO.MemoryMappedFiles.wasm",
        "name": "System.IO.MemoryMappedFiles.7mylc2hfk9.wasm",
        "hash": "sha256-f0Ymng/rRcwGj9lxG3XZ1bPq8SV8sUCEnvHKNnAzXNo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 73296,
        "virtualPath": "System.IO.Pipelines.wasm",
        "name": "System.IO.Pipelines.hl9xp80fye.wasm",
        "hash": "sha256-K7jCNWMgtzfO2bSDEAPR87S7DV+g9chCVKRDelmRi18=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 12880,
        "virtualPath": "System.IO.Pipes.AccessControl.wasm",
        "name": "System.IO.Pipes.AccessControl.ik62lgl2ul.wasm",
        "hash": "sha256-Pi2fcuCw+521Rpclp1rr/8qfa4pCltjaLKNo4u7iLVg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 32336,
        "virtualPath": "System.IO.Pipes.wasm",
        "name": "System.IO.Pipes.f5iu8xpppm.wasm",
        "hash": "sha256-Y7O/N9JeBlFmi4wsbgf2crjYdPi2D2FdSKys3WJg+h8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.IO.UnmanagedMemoryStream.wasm",
        "name": "System.IO.UnmanagedMemoryStream.6lu8pf8njy.wasm",
        "hash": "sha256-2uGhsbD8HUdT/4sBUCr/HKHAhtAWV65VS8yovSVsVwA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.IO.wasm",
        "name": "System.IO.2j82jhjeeg.wasm",
        "hash": "sha256-rh5h98ldcHBJrERjnmzy65csZ/iYE83ydzkMaStCqK0=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 503888,
        "virtualPath": "System.Linq.AsyncEnumerable.wasm",
        "name": "System.Linq.AsyncEnumerable.635v7fnte5.wasm",
        "hash": "sha256-fiGd0uy5mS6dLn/kUNIbl9zMcEf5NmVd4Nmf78bMWG4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 565328,
        "virtualPath": "System.Linq.Expressions.wasm",
        "name": "System.Linq.Expressions.ff64h1wbba.wasm",
        "hash": "sha256-dfGs3WG6vLDl00EuWJ8v2IDswdJvlE+7uOcmJPbimW8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 214608,
        "virtualPath": "System.Linq.Parallel.wasm",
        "name": "System.Linq.Parallel.mric6dup5b.wasm",
        "hash": "sha256-AiT2zhgO+mFBAZgB2TRzEkFzheTFSVZe5VcRnVJIK20=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 71248,
        "virtualPath": "System.Linq.Queryable.wasm",
        "name": "System.Linq.Queryable.8rra1yz0tg.wasm",
        "hash": "sha256-BERnwICgFhUPs+A4aeCFjVeRxt6jy26LtqXgkToRx/4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 202320,
        "virtualPath": "System.Linq.wasm",
        "name": "System.Linq.t0d9cae1pc.wasm",
        "hash": "sha256-00EhgEtDDOn/jEmM3/AytCMpcOubyZCs4ELME5l41vQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 49232,
        "virtualPath": "System.Memory.wasm",
        "name": "System.Memory.f753ffvofw.wasm",
        "hash": "sha256-5cfFL9a2jeCYmVEeQjvkRVL824e6+3GQx7v5dROK+gA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 45648,
        "virtualPath": "System.Net.Http.Json.wasm",
        "name": "System.Net.Http.Json.khhbrobivf.wasm",
        "hash": "sha256-uEcTs7MtqoSmztkhZ+V49+uZYNyxRaVDZK/ZPJ1QK3M=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 293456,
        "virtualPath": "System.Net.Http.wasm",
        "name": "System.Net.Http.ezzogdi2qa.wasm",
        "hash": "sha256-KtDTbc3uiDQcau8srKyDcYfthn45pf9YQyYPaqXy3tc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 45648,
        "virtualPath": "System.Net.HttpListener.wasm",
        "name": "System.Net.HttpListener.q8f3h2fpnp.wasm",
        "hash": "sha256-6pjMJQN4PJcNMrmM+ZkO7a9guvjK1JejC+z2gygtmeM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 126032,
        "virtualPath": "System.Net.Mail.wasm",
        "name": "System.Net.Mail.j9v92vaxol.wasm",
        "hash": "sha256-hwQt1hDLh3owPHFjB1fvPpqevY2EgDEeAYoAFPtv40U=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 21072,
        "virtualPath": "System.Net.NameResolution.wasm",
        "name": "System.Net.NameResolution.1b2hh7rmdq.wasm",
        "hash": "sha256-7YIvsmHjWoh37o2ytKBQ0RSTZnY109oc4R9n0UlYlkg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 31824,
        "virtualPath": "System.Net.NetworkInformation.wasm",
        "name": "System.Net.NetworkInformation.h80rk3qg8t.wasm",
        "hash": "sha256-8VmbHMY9FtlT7iMZdnRm5CUI8fTlaoqSdgCgTvv1TDg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 17488,
        "virtualPath": "System.Net.Ping.wasm",
        "name": "System.Net.Ping.ilsi1ptsup.wasm",
        "hash": "sha256-RtbWVH0nrewD2nPi9w4imB9Ti9ugtnu6EmUG9oMQIc0=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 97872,
        "virtualPath": "System.Net.Primitives.wasm",
        "name": "System.Net.Primitives.w9pd2lwlfr.wasm",
        "hash": "sha256-zEhLQFF8znSkbUTJcCQjxMt3YA+PPALiml5clrXDSjk=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 28752,
        "virtualPath": "System.Net.Quic.wasm",
        "name": "System.Net.Quic.p4ymualpf5.wasm",
        "hash": "sha256-SSzfn7SGYURbVQCx9tRtSFbGaOEUY7yBgpr6QqDHZhM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 55376,
        "virtualPath": "System.Net.Requests.wasm",
        "name": "System.Net.Requests.7g6t1dmw8i.wasm",
        "hash": "sha256-GeWjx9X27Sj9mJpDQRWmX+1gl6Mo7qRdUc58Ub9MSHA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 113744,
        "virtualPath": "System.Net.Security.wasm",
        "name": "System.Net.Security.pypkk7yzyz.wasm",
        "hash": "sha256-cbBKbuzofKAS3kfTO1Cv+HSVIfnsk42SRfW4wHotw58=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 31312,
        "virtualPath": "System.Net.ServerSentEvents.wasm",
        "name": "System.Net.ServerSentEvents.kcb06gk0bp.wasm",
        "hash": "sha256-dH8wHBVo4swH5a0R6jygrdYYhgC8jrKoLPgUasyVyuk=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Net.ServicePoint.wasm",
        "name": "System.Net.ServicePoint.0moks1iby0.wasm",
        "hash": "sha256-aCY7dzFd7OusekwaK/BC4vtQtLZz7AJwW3xjE4uFg2E=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 64080,
        "virtualPath": "System.Net.Sockets.wasm",
        "name": "System.Net.Sockets.plm0ufgh3z.wasm",
        "hash": "sha256-bSwzeUoy2tVvBkfvl3Q1fE7sXArqDdOmaT10V46913g=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 46672,
        "virtualPath": "System.Net.WebClient.wasm",
        "name": "System.Net.WebClient.gph29nubqd.wasm",
        "hash": "sha256-3DRkFSCewVq430JLAZ1g+0vPNvfMinUTPNtJpfyY/8c=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 22608,
        "virtualPath": "System.Net.WebHeaderCollection.wasm",
        "name": "System.Net.WebHeaderCollection.86gtbnb2ew.wasm",
        "hash": "sha256-4DGsXb5Yc3PMY5q1uRvl+RLXesCo0/SMd7CeFMi5Czc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 11856,
        "virtualPath": "System.Net.WebProxy.wasm",
        "name": "System.Net.WebProxy.et3p57h816.wasm",
        "hash": "sha256-kpCXRjYjK6MYuwpo7uXLmJf+eQH0ukT62AVNJL4LmS8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 41552,
        "virtualPath": "System.Net.WebSockets.Client.wasm",
        "name": "System.Net.WebSockets.Client.firsmsnf0f.wasm",
        "hash": "sha256-uY8BRKgigEzmnbBpK+60GPUxgYkElLvVI1zO7Rhhot4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 100432,
        "virtualPath": "System.Net.WebSockets.wasm",
        "name": "System.Net.WebSockets.l58l7yiaic.wasm",
        "hash": "sha256-dxRkRJcKWveoWGE2LMkCmsxnWV84sVYwO1JMmqnoc3o=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6224,
        "virtualPath": "System.Net.wasm",
        "name": "System.Net.qtvusdnu46.wasm",
        "hash": "sha256-nty/PmVYxt464QzF7kGigPuCaKzXajtGOxK73LD5UpE=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Numerics.Vectors.wasm",
        "name": "System.Numerics.Vectors.ftku3gvxio.wasm",
        "hash": "sha256-Heh3oHizynCQnaji2GvGkSHuycXc/ra7MK7khialUuA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Numerics.wasm",
        "name": "System.Numerics.g07go7hilm.wasm",
        "hash": "sha256-gFT1hqodWXLMliM9RwDOAOzlZkpRGjtAzaBqf7Uqxds=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 30800,
        "virtualPath": "System.ObjectModel.wasm",
        "name": "System.ObjectModel.91gunb3kjw.wasm",
        "hash": "sha256-rV91YM0wNUtHOUa7LAR8/f/iAU3B4XeTqW8c5OWZRVA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 848976,
        "virtualPath": "System.Private.DataContractSerialization.wasm",
        "name": "System.Private.DataContractSerialization.fylukp7rs1.wasm",
        "hash": "sha256-WW3V01EPgKumlk73A+Ojx/tBAdC/ZBZ2OxKKiY9sPcU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 92240,
        "virtualPath": "System.Private.Uri.wasm",
        "name": "System.Private.Uri.20r53y1120.wasm",
        "hash": "sha256-Du1FR+TtHCCpzk9i7P7QY/oZ6djEw+St9WZNPVzz/us=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 144464,
        "virtualPath": "System.Private.Xml.Linq.wasm",
        "name": "System.Private.Xml.Linq.ccqtjd0p5n.wasm",
        "hash": "sha256-ZE4E7WevsoDPQspmvOpn7VXS/X1BtT4qQiVzgnfNoU4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 3108944,
        "virtualPath": "System.Private.Xml.wasm",
        "name": "System.Private.Xml.a6hi8h68yu.wasm",
        "hash": "sha256-cnPlAKqqf6FSCnC24zXQKTgYy2+j3p6UEyGXtD25B9Y=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 27728,
        "virtualPath": "System.Reflection.DispatchProxy.wasm",
        "name": "System.Reflection.DispatchProxy.cv0ra3kt4e.wasm",
        "hash": "sha256-2AwGIf48EK6FxAbz1l5bHPVQY9Aq0lYC3sjsweFSwQU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Reflection.Emit.ILGeneration.wasm",
        "name": "System.Reflection.Emit.ILGeneration.i8vl3794gf.wasm",
        "hash": "sha256-nn/M8DQoH4LAlFO4CeWK9shSv/fRAudujuZ33KxBXBc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Reflection.Emit.Lightweight.wasm",
        "name": "System.Reflection.Emit.Lightweight.5qbvxfw7kb.wasm",
        "hash": "sha256-HWpJTj19RZBAmILLfb7L/rh6ZWm7xogI3JXmahBlw30=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 123984,
        "virtualPath": "System.Reflection.Emit.wasm",
        "name": "System.Reflection.Emit.6v9rcfhhlc.wasm",
        "hash": "sha256-suI94bTT5jJ5ylOB0V9AOL+x3z4EoPgl3Sfu5SDrtPY=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Reflection.Extensions.wasm",
        "name": "System.Reflection.Extensions.ar0a5cv0p4.wasm",
        "hash": "sha256-qhhtm0mk8m3KGjk5kbTvSB1xaw9sKhcmlKybrJQS534=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 493648,
        "virtualPath": "System.Reflection.Metadata.wasm",
        "name": "System.Reflection.Metadata.xxc6qwvkwm.wasm",
        "hash": "sha256-+67kfbKfH0DbBDWt5C7hiMRBIYsPFpbmCrBnKwaK/k8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Reflection.Primitives.wasm",
        "name": "System.Reflection.Primitives.sam0275fzo.wasm",
        "hash": "sha256-5D7iWLsLaed74QyMdimISAH/SVkGV3mUhJTg7eOjiwA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 13904,
        "virtualPath": "System.Reflection.TypeExtensions.wasm",
        "name": "System.Reflection.TypeExtensions.0tzp4eke49.wasm",
        "hash": "sha256-fELVzNPpGASzhe2K4N+E35hvySBZIlsBI7vGL4lvo2Y=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Reflection.wasm",
        "name": "System.Reflection.n5v2a944ro.wasm",
        "hash": "sha256-xacNDHeSuBiprrDgk6rajDL1TBUV/PRrMj0TGxgiwyo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Resources.Reader.wasm",
        "name": "System.Resources.Reader.8q4nmzfmpg.wasm",
        "hash": "sha256-UNZCTSqGaRu+IdRk6/7qhopl8Hsof2e1KF8PCkl8304=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Resources.ResourceManager.wasm",
        "name": "System.Resources.ResourceManager.dv56ov2bc1.wasm",
        "hash": "sha256-x8hPiSlmbLjVbzkqs31WKIip/AaKLPh/oHOiv9BPha4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 16464,
        "virtualPath": "System.Resources.Writer.wasm",
        "name": "System.Resources.Writer.gfv68jbp35.wasm",
        "hash": "sha256-nAiNJ2CR/OJRcJVrq1Yuo/sIFPU0B08dnlC1d98vMlc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Runtime.CompilerServices.Unsafe.wasm",
        "name": "System.Runtime.CompilerServices.Unsafe.6g3mwgu6kp.wasm",
        "hash": "sha256-9np/B6+Agewb/1QgN5gLJmcvJIQfk4XU8BSK1cFKTYA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6736,
        "virtualPath": "System.Runtime.CompilerServices.VisualC.wasm",
        "name": "System.Runtime.CompilerServices.VisualC.qej6uk7xqi.wasm",
        "hash": "sha256-PvqzuKcTThqu0WrzuFisHTkFjU+AWX7yHap/cDM/hzk=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 7248,
        "virtualPath": "System.Runtime.Extensions.wasm",
        "name": "System.Runtime.Extensions.eegkksz3fn.wasm",
        "hash": "sha256-+vtxKp6m0FebjCUj+T0w/NL4+CbYRT41TZN08q+elIU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Runtime.Handles.wasm",
        "name": "System.Runtime.Handles.5zgt8c99xg.wasm",
        "hash": "sha256-MYOacYad9Tsr2kueznijdVejIrrkwbihKZtnxPG39zQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Runtime.InteropServices.RuntimeInformation.wasm",
        "name": "System.Runtime.InteropServices.RuntimeInformation.goe26f5qyf.wasm",
        "hash": "sha256-MBeJxYtQb62LMfL861+rK/omypwyzF6jwCDWeJyhyFw=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 53840,
        "virtualPath": "System.Runtime.InteropServices.wasm",
        "name": "System.Runtime.InteropServices.t9tp79i6i6.wasm",
        "hash": "sha256-j9S7X5guiMSGGu5gMtBmRiNs2A6IAVGwQfYpVstjLBg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 8272,
        "virtualPath": "System.Runtime.Intrinsics.wasm",
        "name": "System.Runtime.Intrinsics.1bt6d0kok4.wasm",
        "hash": "sha256-3UYZnp0VobtLfFl4xEuKW3e+B9GyIgxH4tBhVrPWSjg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Runtime.Loader.wasm",
        "name": "System.Runtime.Loader.fl16r9rwmz.wasm",
        "hash": "sha256-k7xoCY+dAlw6NUjHBwCD0l4wk39dILDpXmkORkVQ2OU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 180304,
        "virtualPath": "System.Runtime.Numerics.wasm",
        "name": "System.Runtime.Numerics.fur2c3vk1t.wasm",
        "hash": "sha256-iZ4VqOxq4ULSzRao6U2BzddPxRBFokNg/tyPt5HbBAo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 126032,
        "virtualPath": "System.Runtime.Serialization.Formatters.wasm",
        "name": "System.Runtime.Serialization.Formatters.9hkx52nshp.wasm",
        "hash": "sha256-Ez2k+UhkvgiPJUFo5tS1BBW1LdoLRtU3XCVhacBZzp0=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Runtime.Serialization.Json.wasm",
        "name": "System.Runtime.Serialization.Json.3l6s1fsc5j.wasm",
        "hash": "sha256-qfIwlAY+bMG07cPSDR01CxoQPoMlOsZ9hFgaLzD//1o=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 12880,
        "virtualPath": "System.Runtime.Serialization.Primitives.wasm",
        "name": "System.Runtime.Serialization.Primitives.weh5mqyj8g.wasm",
        "hash": "sha256-aEUjHN5z6SpCQiXmQcqy81exQRAJAt7LezKDcnucFMM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6224,
        "virtualPath": "System.Runtime.Serialization.Xml.wasm",
        "name": "System.Runtime.Serialization.Xml.hsod7ujjpv.wasm",
        "hash": "sha256-P7Ih6NPkAVO2fDU7FoJmiRJfnPP/6z1VHJQD5xwPyWo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6736,
        "virtualPath": "System.Runtime.Serialization.wasm",
        "name": "System.Runtime.Serialization.909c2wuldw.wasm",
        "hash": "sha256-mZqs+XeniDk76zlJCD9GLUJzMqpMWjk058hvri0On4E=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 35408,
        "virtualPath": "System.Runtime.wasm",
        "name": "System.Runtime.ubfmp0c4po.wasm",
        "hash": "sha256-5o8YGXfRveLJVNlKezJ//AB6buj6ewsp3KCch9lSZrg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 47184,
        "virtualPath": "System.Security.AccessControl.wasm",
        "name": "System.Security.AccessControl.2mntufjmn3.wasm",
        "hash": "sha256-ykZQk3ZhzWoVba2jJ+gSl53EoPe5MjtC7ldD3nX6wAk=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 44112,
        "virtualPath": "System.Security.Claims.wasm",
        "name": "System.Security.Claims.o7h59ghuxn.wasm",
        "hash": "sha256-ZF+9w6vXeRM4aaYHNiihyT8dQ2N+aAPS6ihytGeBGeg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6736,
        "virtualPath": "System.Security.Cryptography.Algorithms.wasm",
        "name": "System.Security.Cryptography.Algorithms.gszi2u2eu6.wasm",
        "hash": "sha256-sJ+rQFxgV8dbhwTBCscPVeoVENk/TCc6TF8I71xN0TY=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Security.Cryptography.Cng.wasm",
        "name": "System.Security.Cryptography.Cng.lglgivgfwv.wasm",
        "hash": "sha256-pb5VjQwH4LMmI+7hHRsl9GvFza6/jDT136a1TmMF6tA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Security.Cryptography.Csp.wasm",
        "name": "System.Security.Cryptography.Csp.lqjm8l51oy.wasm",
        "hash": "sha256-k+b5gp3QVrvUbm6jPzNFNvu+RvqgqIUqtHKIrvuG1WA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Security.Cryptography.Encoding.wasm",
        "name": "System.Security.Cryptography.Encoding.q3zib5uomh.wasm",
        "hash": "sha256-yn7vOZRRmHLFtyRjQuje7wHkVYojXdjFiimMa3zjBZM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Security.Cryptography.OpenSsl.wasm",
        "name": "System.Security.Cryptography.OpenSsl.p27q6xming.wasm",
        "hash": "sha256-r4/BFWLYlROlTLcuVP7jSfGMkxTdTkA7CfoYoX2PBz8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Security.Cryptography.Primitives.wasm",
        "name": "System.Security.Cryptography.Primitives.a69278k5mz.wasm",
        "hash": "sha256-8qGgRCJCs01ezEAgrh1MAZf03CqSDrmOt6fHYx9DfqE=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6736,
        "virtualPath": "System.Security.Cryptography.X509Certificates.wasm",
        "name": "System.Security.Cryptography.X509Certificates.wiobne3jq1.wasm",
        "hash": "sha256-6K9EU6D+BYEVMqoTbeeRSOAZwlj1RuNehGERo+oLCnM=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 714320,
        "virtualPath": "System.Security.Cryptography.wasm",
        "name": "System.Security.Cryptography.2plvdplse4.wasm",
        "hash": "sha256-av8oolWsK1D9ajEz+lN79DsaQoXJnuJbwz+/RMiY46w=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 27216,
        "virtualPath": "System.Security.Principal.Windows.wasm",
        "name": "System.Security.Principal.Windows.7zvgb81emg.wasm",
        "hash": "sha256-HV+466mKEkX+wzdpRgJ2aPuIo/u3Ed/++i3t6R/qOuE=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Security.Principal.wasm",
        "name": "System.Security.Principal.scge37c0md.wasm",
        "hash": "sha256-TGnQ5zwbyI5lmiHTmpHjSlBMtttOu67S2x/cl/n7ESU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Security.SecureString.wasm",
        "name": "System.Security.SecureString.iwg8xknzlm.wasm",
        "hash": "sha256-kshyJx1QRcsO6t5SPzwNQ9b36RPfeAosMC33+qMBQmU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 7760,
        "virtualPath": "System.Security.wasm",
        "name": "System.Security.m4jdenpicg.wasm",
        "hash": "sha256-Fjz68KzPh0h2S6IAL/jk5FxHdp2dmYwS1iPtBbsau44=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6224,
        "virtualPath": "System.ServiceModel.Web.wasm",
        "name": "System.ServiceModel.Web.2j0llw02o6.wasm",
        "hash": "sha256-EtXFmlzj9gq6AzTt4ovDGTU0U91PBhth+eeFLTfKWA8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.ServiceProcess.wasm",
        "name": "System.ServiceProcess.e0z7hm9k83.wasm",
        "hash": "sha256-/gV8MEH7u1Mm+UCmjuiekXmRS56Nisb8KvLNO4xYdL4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 731728,
        "virtualPath": "System.Text.Encoding.CodePages.wasm",
        "name": "System.Text.Encoding.CodePages.ti6yrs00e3.wasm",
        "hash": "sha256-hUBwoD4A+5o17UA8+wxCEuP7ojk3H3LWJ1BPgMoHIOc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Text.Encoding.Extensions.wasm",
        "name": "System.Text.Encoding.Extensions.3gzkayzhj5.wasm",
        "hash": "sha256-c3LheA/7QnsP2uFfgRcb0z0evuMOqsHKEePPOJnNFis=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Text.Encoding.wasm",
        "name": "System.Text.Encoding.uk4kfnuh7u.wasm",
        "hash": "sha256-Lp84544Rh1ArPBSqObPjbV2PThVP0LVOG9gt7FITD5Y=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 55888,
        "virtualPath": "System.Text.Encodings.Web.wasm",
        "name": "System.Text.Encodings.Web.ulyggsa9nt.wasm",
        "hash": "sha256-zgxOoaQGaleim+4xGnnYJ81+dyE2rnxTngam5XCA9rs=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 726096,
        "virtualPath": "System.Text.Json.wasm",
        "name": "System.Text.Json.6inpodgjsy.wasm",
        "hash": "sha256-Pm9HbMOTwYYI5LQ7rimpj/y5gRkgzzywGrFfNK76G/Y=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 383568,
        "virtualPath": "System.Text.RegularExpressions.wasm",
        "name": "System.Text.RegularExpressions.93tege78ii.wasm",
        "hash": "sha256-O/2g8I9wFXLAyv+EPQy0LrQl4RpA6xg2ns/DWnpngSA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 22608,
        "virtualPath": "System.Threading.AccessControl.wasm",
        "name": "System.Threading.AccessControl.vl6pgvevho.wasm",
        "hash": "sha256-s3kT0jMzfIBybgd0y7LfFm58cgwsFUyrlpTFBL7GP6I=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Threading.Overlapped.wasm",
        "name": "System.Threading.Overlapped.ymoswku3i0.wasm",
        "hash": "sha256-RgTSZ7TRiQvbKVmmkrFqhR00L1P/1nSWvbh+fqvHkQ8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 175696,
        "virtualPath": "System.Threading.Tasks.Dataflow.wasm",
        "name": "System.Threading.Tasks.Dataflow.gk0hkpfo8y.wasm",
        "hash": "sha256-IKXOXswwpRAK+/cKzLbC8aqeeJl0F1YRwb0AjI/jpKw=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Threading.Tasks.Extensions.wasm",
        "name": "System.Threading.Tasks.Extensions.d8x2hunuit.wasm",
        "hash": "sha256-QxLP7qEt6ojHkLyJbw2LrusQGqAEr6+nxgwwBD+Cv0g=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 51280,
        "virtualPath": "System.Threading.Tasks.Parallel.wasm",
        "name": "System.Threading.Tasks.Parallel.rj8oztzr7t.wasm",
        "hash": "sha256-uTe+VEIREvPECdRNmkffOX4RFcGOK+dHgTd3JIwUTDo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6224,
        "virtualPath": "System.Threading.Tasks.wasm",
        "name": "System.Threading.Tasks.9whst2jdqu.wasm",
        "hash": "sha256-mT4aFscj399HoVTN231hRnpEa5aTTjhTHEv5mJU8J5k=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Threading.Thread.wasm",
        "name": "System.Threading.Thread.mk9br7l3mn.wasm",
        "hash": "sha256-NoyvW2nfPhRwfI++/h8S3f7Qu5x3P1MjxSjgzT6gsd4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4688,
        "virtualPath": "System.Threading.Timer.wasm",
        "name": "System.Threading.Timer.65k96ud70t.wasm",
        "hash": "sha256-xqPUFoyDtkbyrLMxExofRWTMz1WXmr2MDDEyRNndGDU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 164432,
        "virtualPath": "System.Transactions.Local.wasm",
        "name": "System.Transactions.Local.6vogczvw1q.wasm",
        "hash": "sha256-HjboMoAp7UC/h4wVvwnIkxROkOkPI+MgMQLwFQPKWyA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6224,
        "virtualPath": "System.Transactions.wasm",
        "name": "System.Transactions.3nlt59woiq.wasm",
        "hash": "sha256-MQTpXMM++ZeX4KvC8BtX3ZiPllBsGkOcUWyXLnR3TZY=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.ValueTuple.wasm",
        "name": "System.ValueTuple.k5dzjzpa6l.wasm",
        "hash": "sha256-WJyF3Ge+LoMDAnRELtxi/1E2hL0YKRESrw5ACOTPV2E=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 19536,
        "virtualPath": "System.Web.HttpUtility.wasm",
        "name": "System.Web.HttpUtility.4z4jyb5ugq.wasm",
        "hash": "sha256-8N0YeX1xpdRPys9HvhnsRGAOs76Q7sPqZ+SU5GLiGxU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 4176,
        "virtualPath": "System.Web.wasm",
        "name": "System.Web.eg4ns3tzec.wasm",
        "hash": "sha256-snF8BE4/VgjLvOTMRcDmxIndArg5eYgW2C59WpxcsLU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Windows.wasm",
        "name": "System.Windows.rc6lsncacq.wasm",
        "hash": "sha256-a6vIYp2BPmkbDeyh7gLWDv4hT7GAW89FM3ETJ52yKVQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Xml.Linq.wasm",
        "name": "System.Xml.Linq.5c20sdbg19.wasm",
        "hash": "sha256-1auWmEp0tO8S1xgpGUFslibvONG7pjIEFEv1YNfef34=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 11344,
        "virtualPath": "System.Xml.ReaderWriter.wasm",
        "name": "System.Xml.ReaderWriter.z0xprdvf4c.wasm",
        "hash": "sha256-jY0iwFp2a3uIS/p2s++quPNUczwk2YYYe2Xv5Hevhpg=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Xml.Serialization.wasm",
        "name": "System.Xml.Serialization.tk7p9vjzrt.wasm",
        "hash": "sha256-Y5j9NIGDhBiPx+HDCwWHPwPzTllg7eSMF1sdNrj65Ec=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Xml.XDocument.wasm",
        "name": "System.Xml.XDocument.zb4ps6qg0y.wasm",
        "hash": "sha256-0Qk9cYysfimaf6Jztz9qJ91OwULJLfJZ7u3WJchbdBw=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5712,
        "virtualPath": "System.Xml.XPath.XDocument.wasm",
        "name": "System.Xml.XPath.XDocument.tk9rhaqmnb.wasm",
        "hash": "sha256-w1169DJ0aKPfK9xWLnfcHW7DUlj97Q6srayrvphliGQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Xml.XPath.wasm",
        "name": "System.Xml.XPath.973gzrj7tp.wasm",
        "hash": "sha256-NbOukMkAO01MKbiWxeTjYgdIXcAcgH9TiFrPRlz33/A=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "System.Xml.XmlDocument.wasm",
        "name": "System.Xml.XmlDocument.58x904x6z8.wasm",
        "hash": "sha256-i8+kruQD10mYgd0VxJg229XBNW4xhgDTPRQ+eMGFILc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 7248,
        "virtualPath": "System.Xml.XmlSerializer.wasm",
        "name": "System.Xml.XmlSerializer.eg2c8aeg7e.wasm",
        "hash": "sha256-buc1lOJK4WsQEos3jkDMVPVXScLyXjRp2fRkSn9BQCo=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 12368,
        "virtualPath": "System.Xml.wasm",
        "name": "System.Xml.lfaq2q7268.wasm",
        "hash": "sha256-r24pJecvY4i1Rn1nBfmQ9t9iQTkT/1kZmieBcZ8wcwU=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 38992,
        "virtualPath": "System.wasm",
        "name": "System.cccl43umh2.wasm",
        "hash": "sha256-RP5zRELKBQjrxmDdYmp9u1cv6ct3K1wUUircBnPZ3jA=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5200,
        "virtualPath": "WindowsBase.wasm",
        "name": "WindowsBase.vyu6rz3r2b.wasm",
        "hash": "sha256-RzlZxlnUTxdumYkYarmqF663f7XaTTLiyyCDNiAald4=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 944720,
        "virtualPath": "ikvmc_asm-9.9.wasm",
        "name": "ikvmc_asm-9.9.2qovbyx8hv.wasm",
        "hash": "sha256-6lF6LJttQSRBKt3xhzIgbVW4+6iH3h9ouUWsIEowlB0=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 55053392,
        "virtualPath": "ikvmc_fastutil-8.2.1.wasm",
        "name": "ikvmc_fastutil-8.2.1.mpkzq7940x.wasm",
        "hash": "sha256-mrkCZ/IaysAvhxZEw5ip/o1tyG/mRSElxdkxGsJavWc=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 532560,
        "virtualPath": "ikvmc_gson-2.8.0.wasm",
        "name": "ikvmc_gson-2.8.0.nwg5vunob4.wasm",
        "hash": "sha256-1wvZfEio4+EDJjI1USWS5Tz9OoHC6V/1AtCDEgm0qwQ=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 6860368,
        "virtualPath": "ikvmc_guava-21.0.wasm",
        "name": "ikvmc_guava-21.0.cpd5lldphq.wasm",
        "hash": "sha256-oI1upxd/g5ZBZMKJ0ESq2U9ioOOEeWrg1RQvwd18CK8=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 5973072,
        "virtualPath": "ikvmc_log4j-2.17.1.wasm",
        "name": "ikvmc_log4j-2.17.1.wi639bgcqa.wasm",
        "hash": "sha256-yPg7IXf9GGFwJklo72r+wDbnf0fJBJ9BG4WqCXj2W/A=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 97129552,
        "virtualPath": "ikvmc_lwjgl3.wasm",
        "name": "ikvmc_lwjgl3.d9jkr15ptd.wasm",
        "hash": "sha256-gc3Nj/az/+oKqCjNiik8Uv79pLsqvDsAbkKsspZBK/s=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 10223696,
        "virtualPath": "ikvmc_netty-4.1.25.wasm",
        "name": "ikvmc_netty-4.1.25.vd0rhtedk5.wasm",
        "hash": "sha256-s58vjkLvB15AzTXTJOX4p3ZzdVF4xbIYInEJytgFgzs=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 48720,
        "virtualPath": "mscorlib.wasm",
        "name": "mscorlib.me7mpv2nuz.wasm",
        "hash": "sha256-/kN68yWxSrJVj1Q6D4cC9mxKvOpdBuYYqCctI18L1ws=",
        "cache": "force-cache"
      },
      {
        "payloadSize": 90192,
        "virtualPath": "netstandard.wasm",
        "name": "netstandard.k2hu4uq66a.wasm",
        "hash": "sha256-FHKJfJN0BozXmOsSF/vQ4zNTe8D1ErXX//0GKGUe7BA=",
        "cache": "force-cache"
      }
    ]
  },
  "debugLevel": 0,
  "globalizationMode": "sharded",
  "runtimeConfig": {
    "runtimeOptions": {
      "configProperties": {
        "System.Diagnostics.Debugger.IsSupported": false,
        "System.Diagnostics.Metrics.Meter.IsSupported": false,
        "System.Diagnostics.Tracing.EventSource.IsSupported": false,
        "System.Globalization.Invariant": false,
        "System.TimeZoneInfo.Invariant": false,
        "System.Linq.Enumerable.IsSizeOptimized": true,
        "System.Net.Http.EnableActivityPropagation": false,
        "System.Net.Http.WasmEnableStreamingResponse": true,
        "System.Net.SocketsHttpHandler.Http3Support": false,
        "System.Reflection.Metadata.MetadataUpdater.IsSupported": false,
        "System.Resources.UseSystemResourceKeys": true,
        "System.Runtime.Serialization.EnableUnsafeBinaryFormatterSerialization": true,
        "System.Text.Encoding.EnableUnsafeUTF7Encoding": false,
        "System.Diagnostics.StackTrace.IsLineNumberSupported": false,
        "System.Runtime.CompilerServices.RuntimeFeature.IsMultithreadingSupported": true
      }
    }
  }
}/*json-end*/);export{bo as default,po as dotnet,ho as exit};
