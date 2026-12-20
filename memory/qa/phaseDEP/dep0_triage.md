# DEP0 — dependency advisory triage (12.2.4, main 6dba39df) · read-only

Scans on 12.2.4: **pip-audit** 2.10.1 `-r backend/requirements.txt --no-deps` → 65 entries in 10 packages (57 unique advisories; pip-audit lists 8 twice, PYSEC + GHSA text). **yarn audit** (frontend/yarn.lock) → summary 8 critical / 45 high / 69 moderate / 8 low *paths* = **43 unique advisories** (2 critical, 23 high, 15 moderate, 3 low). Raw output: `evidence/`. Severity: OSV (GHSA database severity); orjson has no GHSA record (n/a).

Reachability: **R1** loaded by the live backend · **R2** shipped in the browser bundle · **R3** build/dev-time only · **R4** test/lab/unused only.
"Loaded" = present in `sys.modules` after `import server` or imported by app code (grep); "called" = the vulnerable function on a path an outsider can feed.

## Backend, per package
| Package (installed) | Advisories | R | Vulnerable code called? | Smallest fix | Risk | Covering tests |
|---|---|---|---|---|---|---|
| starlette 0.37.2 (via fastapi 0.110.1) | 7 unique (3 high, 3 moderate, 1 low) | R1 | **Yes for 3**: multipart parts without filename buffered unbounded (GHSA-f96h, HIGH, fix 0.40.0) and large-file spool (GHSA-2c2j, MOD, fix 0.47.2): every UploadFile route (uploads, imports, KYC, portal) — partly bounded by our early Content-Length cap (5 MB parts / MAX_BODY) but not for chunked bodies; form max_fields/max_part_size (GHSA-82w8, HIGH, fix 1.3.1). Host / path reconstruction of `request.url` (GHSA-86qp MOD 1.0.1, GHSA-jp82 LOW 1.3.0): we read `request.url.path` in middleware; behind the ingress; no absolute URL is built from Host. **No**: StaticFiles on Windows (GHSA-wqp7) and HTTPEndpoint method lookup (GHSA-x746): Linux, neither class used. | 0.40–0.48 needs **FastAPI 0.115.3–0.116.2** (minor); all 7 need **Starlette ≥ 1.3.1 = a Starlette major** with FastAPI 0.133–0.163 | FastAPI minor: low–medium (middleware, lifespan, `BaseHTTPMiddleware` ×3, openapi snapshot may shift). Starlette 1.x: major, needs your written OK | the whole suite (every route), openapi snapshot, upload tests, SEC2 |
| orjson 3.13.0 | 4 (n/a severity) | R1 | **Yes**: `orjson.dumps` compact on lists (owner-app pages, demand register, sales); `loads` of memoryview / hash-collision keys: we only `loads` our own data | **none: 3.13.0 is the latest release** | — | owner-app + demand register tests, FIN twins |
| pypdf 6.21.2 | 7 HIGH | R1 | **No outsider input**: `PdfReader` / `PdfWriter` only on our own reportlab PDFs (watermark, merge of generated parts) | 6.21.4 (patch) | low; PDF byte/visual checks | PDF tests, golden, pdf_nowrap |
| pymongo 4.18.2 | 1 HIGH | R1 | Decoder of server replies (our own mongod/Atlas) | 4.18.3 (patch; motor 3.7.1 ok) | low | everything |
| dnspython 2.9.0 | 1 HIGH | R1 (pymongo SRV, email-validator) | **No**: zone-file WKS parsing never used | 2.9.2 (patch) | low | sign-up / email validation tests |
| pyasn1 0.6.4 | 4 HIGH | R4 (not loaded; rsa / google-auth deps) | No | 0.6.5 (patch) | low | — |
| python-jose 3.5.0 + ecdsa 0.19.2 | 1 CRITICAL + 1 HIGH | R4 (**not imported anywhere**; nothing requires them) | No | no fixed release; **remove both** (unused) | low (clean-venv import check) | full suite |
| oauthlib 4.0.0 | 1 HIGH | R4 (requests-oauthlib; not loaded) | No | 4.0.1 (patch) | low | — |
| filelock 4.2.4 | 30 (25 LOW, 5 MOD) | R4 (huggingface_hub; not loaded) | No | 4.3.0 (minor) | low | — |

### Every backend advisory
| Package | ID | Severity | Fixed in | Summary |
|---|---|---|---|---|
| dnspython 2.9.0 | CVE-2026-128089 / GHSA-vvf4-9x63-8xvv | HIGH | 2.9.2 | ### Summary  A maliciously crafted zone file could use a WKS record to consume excessive m |
| ecdsa 0.19.2 | PYSEC-2026-1325 / GHSA-wj6h-64fc-37mp | HIGH | none | python-ecdsa has been found to be subject to a Minerva timing attack on the P-256 curve. U |
| filelock 4.2.4 | CVE-2026-144352 / GHSA-v72p-9mx4-gh3c | LOW | 4.3.0 | ## Impact  Two `ReadWriteLock` callers can both acquire a write lock if the shared SQLite  |
| filelock 4.2.4 | CVE-2026-144336 / GHSA-qg3h-xpfc-449f | LOW | 4.3.0 | ## Impact  If another local account can create or modify a SQLite lock database, loading i |
| filelock 4.2.4 | CVE-2026-144404 / GHSA-qhq2-c99f-cqjv | LOW | 4.3.0 | ## Impact  On Windows, a process with read access to strict-lock claims can cause `StrictS |
| filelock 4.2.4 | CVE-2026-144391 / GHSA-q5j8-xrw5-8mhf | LOW | 4.3.0 | ## Impact  On POSIX, a new `StrictSoftFileLock` sentinel can inherit group or other write  |
| filelock 4.2.4 | CVE-2026-144393 / GHSA-jw9g-h6rh-jp8v | LOW | 4.3.0 | ## Impact  On POSIX, `SoftReadWriteLock` can accept a protocol directory whose owner it tr |
| filelock 4.2.4 | CVE-2026-144386 / GHSA-x3f4-g3q6-f985 | LOW | 4.3.0 | ## Impact  A `SoftReadWriteLock` heartbeat can overwrite the beginning of an unrelated fil |
| filelock 4.2.4 | CVE-2026-144385 / GHSA-vggp-mrgc-7g8j | LOW | 4.3.0 | ## Impact  Two `ReadWriteLock` callers can both enter write critical sections if another a |
| filelock 4.2.4 | CVE-2026-144333 / GHSA-f65c-c2qh-wf3m | LOW | 4.3.0 | ## Impact  If another local account can write to a `StrictSoftFileLock` claims directory,  |
| filelock 4.2.4 | CVE-2026-144382 / GHSA-7mx6-8qvh-pvc4 | LOW | 4.3.0 | ## Impact  A Linux user namespace can report the same overflow UID for unrelated host acco |
| filelock 4.2.4 | CVE-2026-144335 / GHSA-cx2x-xp53-fq3w | MODERATE | 4.3.0 | ## Impact  On POSIX, an `AsyncReadWriteLock` constructor failure could prevent a forked ch |
| filelock 4.2.4 | CVE-2026-144342 / GHSA-jcqr-c9r9-vgjh | LOW | 4.3.0 | ## Impact  On Windows, a local account with read access to a shared strict-lock claims dir |
| filelock 4.2.4 | CVE-2026-144350 / GHSA-gvhc-qmqx-22pq | LOW | 4.3.0 | ## Impact  On POSIX filesystems with atomic name exchange, `SoftFileLock` can misidentify  |
| filelock 4.2.4 | CVE-2026-144395 / GHSA-22wc-j8c9-7gxg | MODERATE | 4.3.0 | ## Impact  On POSIX, another account with rename access in a shared, non-sticky lock direc |
| filelock 4.2.4 | CVE-2026-144403 / GHSA-6w8w-m5rc-xhvp | LOW | 4.3.0 | ## Impact  On POSIX, a `StrictSoftFileLock` holder and a soft-lock client using the same p |
| filelock 4.2.4 | CVE-2026-144353 / GHSA-hjx8-83j4-9x3q | LOW | 4.3.0 | ## Impact  A `ReadWriteLock` database can retain an untrusted SQLite journal after its dir |
| filelock 4.2.4 | CVE-2026-144340 / GHSA-c7vg-7rqj-fjhq | MODERATE | 4.3.0 | ## Impact  Concurrent `AsyncSoftReadWriteLock` waits could occupy every worker in the defa |
| filelock 4.2.4 | CVE-2026-144394 / GHSA-fff3-xpx8-wvvv | LOW | 4.3.0 | ## Impact  On Linux, two processes can both hold a `SoftReadWriteLock` write lock after it |
| filelock 4.2.4 | CVE-2026-144349 / GHSA-jcf5-mpj4-xfg8 | MODERATE | 4.3.0 | ## Impact  On POSIX, `ReadWriteLock` can remove empty directories from an unrelated direct |
| filelock 4.2.4 | CVE-2026-144387 / GHSA-j77v-qg7h-37qr | LOW | 4.3.0 | ## Impact  An account with write access to a `SoftReadWriteLock` generation directory can  |
| filelock 4.2.4 | CVE-2026-144405 / GHSA-386w-3w6q-9c53 | LOW | 4.2.12 | ## Summary  On Unix, `FileLock` locks a regular file that already exists at the lock path, |
| filelock 4.2.4 | CVE-2026-144383 / GHSA-8gxc-gmm5-cjc4 | LOW | 4.3.0 | ## Impact  An async lock can lose mutual exclusion after executor submission raises during |
| filelock 4.2.4 | CVE-2026-144384 / GHSA-h4mc-mqxc-5vrm | LOW | 4.3.0 | ## Impact  On Linux, a soft lock can mistake a live holder for a stale one when the lockin |
| filelock 4.2.4 | CVE-2026-144389 / GHSA-6hxh-7x44-pwfg | LOW | 4.3.0 | ## Impact  On Windows, a local account with read access to a stale soft-lock marker can de |
| filelock 4.2.4 | CVE-2026-144392 / GHSA-f37p-fqrx-f498 | LOW | 4.3.0 | ## Impact  On Windows, a local account with read access to an idle `StrictSoftFileLock` se |
| filelock 4.2.4 | CVE-2026-144351 / GHSA-69rv-9gxw-r2jh | LOW | 4.3.0 | ## Impact  During stale-marker recovery, `SoftFileLock` can admit two holders if another a |
| filelock 4.2.4 | CVE-2026-144339 / GHSA-57mc-wxv7-332q | LOW | 4.3.0 | ## Impact  On Windows, a local account with read access to a native lock file can delay a  |
| filelock 4.2.4 | CVE-2026-144334 / GHSA-fmp2-7mgr-gp5h | MODERATE | 4.3.0 | ## Impact  On Windows, a local account allowed to create drive-root directories can influe |
| filelock 4.2.4 | CVE-2026-144338 / GHSA-5qxg-3g64-7g62 | LOW | 4.3.0 | ## Impact  On POSIX, another account with write access to the parent directory of a SQLite |
| filelock 4.2.4 | CVE-2026-144381 / GHSA-gqj6-5294-r46r | LOW | 4.3.0 | ## Impact  In a group-writable directory without the sticky bit, `StrictSoftFileLock` can  |
| filelock 4.2.4 | CVE-2026-144388 / GHSA-8f2v-28m2-26xx | LOW | 4.3.0 | ## Impact  On Unix, temporary-directory exhaustion during filelock import can disable a sa |
| oauthlib 4.0.0 | CVE-2026-49272 / GHSA-3jp2-3mrg-2vxc | HIGH | 4.0.1 | ### Summary A call to the token endpoint with a grant type of `"urn:ietf:params:oauth:gran |
| orjson 3.13.0 | PYSEC-2026-4404 / GHSA-gxwc-9pfr-x84p | ? | none | When `orjson.dumps()` serializes a list or tuple in its default compact format, strings ca |
| orjson 3.13.0 | PYSEC-2026-4405 / GHSA-xx49-6mph-j9xm | ? | none | `orjson.loads()` reads the buffer address and length of a C-contiguous `memoryview` withou |
| orjson 3.13.0 | PYSEC-2026-4403 / GHSA-8w9h-qcf8-jg86 | ? | none | `orjson.loads()` caches JSON object keys by a 64-bit hash. When two keys have the same has |
| orjson 3.13.0 | PYSEC-2026-4406 / GHSA-x24x-6cph-g679 | ? | none | When `orjson.dumps()` serializes nested arrays in its default compact format, the array co |
| pyasn1 0.6.4 | CVE-2026-119196 / GHSA-2qm8-x737-gmw5 | HIGH | 0.6.5 | ## Summary  In pyasn1 through 0.6.4, decoding a constructed BIT STRING with many fragments |
| pyasn1 0.6.4 | CVE-2026-119194 / GHSA-fm9c-5rcf-2q5p | HIGH | 0.6.5 | ### Summary  When an application decodes attacker-controlled BER, CER, or DER data without |
| pyasn1 0.6.4 | CVE-2026-119197 / GHSA-mm57-4v3p-rchx | HIGH | 0.6.5 | ## Summary  In pyasn1 0.6.4 and earlier, decoding a binary-encoded ASN.1 REAL with a large |
| pyasn1 0.6.4 | CVE-2026-119195 / GHSA-9m75-vc3g-4x39 | HIGH | 0.6.5 | ## Summary  In pyasn1 0.6.4 and earlier, decoding a constructed OCTET STRING or character  |
| pymongo 4.18.2 | CVE-2026-106435 / GHSA-98qm-wvgf-w4cf | HIGH | 4.18.3 | ### Impact The C extension's BSON decoder scans a Regex element's pattern and flags string |
| pypdf 6.21.2 | CVE-2026-119208 / GHSA-62m5-6wh8-28x7 | HIGH | 6.21.3 | ### Impact  An attacker who uses this vulnerability can craft a PDF which leads to large r |
| pypdf 6.21.2 | CVE-2026-119206 / GHSA-42gh-23hr-vphw | HIGH | 6.21.3 | ### Impact  An attacker who uses this vulnerability can craft a PDF which leads to large r |
| pypdf 6.21.2 | CVE-2026-119209 / GHSA-x3rh-gjgm-fmqc | HIGH | 6.21.3 | ### Impact  An attacker who uses this vulnerability can craft a PDF which leads to large m |
| pypdf 6.21.2 | CVE-2026-119207 / GHSA-4vqv-7265-gm2w | HIGH | 6.21.3 | ### Impact  An attacker who uses this vulnerability can craft a PDF which leads to large m |
| pypdf 6.21.2 | CVE-2026-119203 / GHSA-5849-834g-hvw5 | HIGH | 6.21.4 | ### Impact  An attacker who uses this vulnerability can craft a PDF which leads to an infi |
| pypdf 6.21.2 | CVE-2026-119205 / GHSA-mfr5-77xh-9j7h | HIGH | 6.21.4 | ### Impact  An attacker who uses this vulnerability can craft a PDF which leads to an infi |
| pypdf 6.21.2 | CVE-2026-119204 / GHSA-cggf-277g-3q54 | HIGH | 6.21.4 | ### Impact  An attacker who uses this vulnerability can craft a PDF which leads to large m |
| python-jose 3.5.0 | PYSEC-2026-4298 / GHSA-3qf3-8w2g-rqmx | CRITICAL | none | python-jose through 3.5.0 fails to properly validate asymmetric keys in HMAC initializatio |
| starlette 0.37.2 | PYSEC-2026-1943 / GHSA-f96h-pmfr-66vw | HIGH | 0.40.0 | ### Summary Starlette treats `multipart/form-data` parts without a `filename` as text form |
| starlette 0.37.2 | PYSEC-2026-1941 / GHSA-2c2j-9gv5-cj73 | MODERATE | 0.47.2 | ### Summary When parsing a multi-part form with large files (greater than the [default max |
| starlette 0.37.2 | PYSEC-2026-161 / GHSA-86qp-5c8j-p5mr | MODERATE | 1.0.1 | Starlette reconstructs the requested URL based on the HTTP Host request header and request |
| starlette 0.37.2 | PYSEC-2026-2281 / GHSA-wqp7-x3pw-xc5r | HIGH | 1.1.0 | ### Summary  When serving static files on Windows, `StaticFiles` resolves the requested pa |
| starlette 0.37.2 | PYSEC-2026-2280 / GHSA-x746-7m8f-x49c | MODERATE | 1.1.0 | ### Summary  When dispatching a request, `HTTPEndpoint` selects the handler by lowercasing |
| starlette 0.37.2 | PYSEC-2026-249 / GHSA-82w8-qh3p-5jfq | HIGH | 1.3.1 | ### Summary `request.form()` accepts `max_fields` and `max_part_size` to bound resource co |
| starlette 0.37.2 | PYSEC-2026-248 / GHSA-jp82-jpqv-5vv3 | LOW | 1.3.0 | ### Summary  In affected versions, the HTTP request path is not validated before being use |

## Frontend, per group
- **R2 (bundle)**: `react-router` 7.18.4 (via react-router-dom) 2 HIGH: route-matching DoS + turbo-stream prototype pollution (data-router / RSC paths; we use the declarative BrowserRouter). Fix **7.18.5 patch**.
- **Listed but not bundled**: `zod` 3.25.76 HIGH (fix ≥ 4.6.6 = major): **no `import "zod"` anywhere in src/** → not in the bundle (R4). `follow-redirects` (via axios, 3 HIGH): Node-only adapter, the browser build uses XHR/fetch → R3 (also via webpack-dev-server proxy).
- **R3 (build/dev, inside react-scripts / craco)**: cross-spawn (1 crit + 2 high; Windows-only), websocket-driver (1 crit + 7 high; dev-server websocket), body-parser, http-proxy-middleware, launch-editor, webpack-dev-middleware, ws ×2, svgo ×2 (+1 mod), and moderate/low fast-uri, postcss-selector-parser, qs, terser, semver ×2, serialize-javascript, glob, css-what ×3. Several are **pinned to the vulnerable version by our own `resolutions`** (websocket-driver 0.7.5, http-proxy-middleware 2.0.10, launch-editor 2.14.1, qs 6.16.0, serialize-javascript 7.0.5).

### Every frontend advisory
| Package (found) | GHSA | Severity | Patched | Via | Title |
|---|---|---|---|---|---|
| cross-spawn 7.0.6 | GHSA-ghv9-86vm-4v8m | critical | >=7.1.0 | @craco/craco, react-scripts | cross-spawn: Command injection on Windows when spawning batch files |
| websocket-driver 0.7.5 | GHSA-v36f-rjg3-3v46 | critical | >=0.8.0 | react-scripts | websocket-driver: Message corruption and denial of service triggered b |
| body-parser 1.20.8 | GHSA-27r3-jxmh-p828 | high | >=1.20.9 | react-scripts | body-parser vulnerable to Denial of Service via trailing bytes after a |
| cross-spawn 7.0.6 | GHSA-m6qr-m48x-3xhh | high | >=7.1.0 | @craco/craco, react-scripts | cross-spawn: Argument injection on Windows via backslashes before a do |
| cross-spawn 7.0.6 | GHSA-w3gc-668g-rf8f | high | >=7.1.1 | @craco/craco, react-scripts | cross-spawn: Command injection on Windows when the command is not a pl |
| follow-redirects 1.16.0 | GHSA-q3jh-wrc6-jgq8 | high | >=1.16.1 | axios, react-scripts | follow-redirects array-form headers bypass cross-origin credential str |
| follow-redirects 1.16.0 | GHSA-8r9p-f939-6h3c | high | >=1.16.1 | axios, react-scripts | follow-redirects sensitiveHeaders regex escaping can expose credential |
| follow-redirects 1.16.0 | GHSA-mrwp-f3q8-3g9p | high | >=1.16.2 | axios, react-scripts | follow-redirects: Cross-realm sensitiveHeaders arrays are discarded an |
| http-proxy-middleware 2.0.10 | GHSA-hvp5-3mrg-q5hg | high | >=2.0.12 | react-scripts | http-proxy-middleware: Unauthenticated remote gateway crash via an `Up |
| launch-editor 2.14.1 | GHSA-587h-7wmj-h5pm | high | >=2.14.2 | react-scripts | launch-editor: `fs.existsSync()` existence check can be bypassed on Wi |
| react-router 7.18.4 | GHSA-2rq8-3rm6-2w8f | high | >=7.18.5 | react-router-dom | React Router: Unauthenticated denial of service via unbounded route-ma |
| react-router 7.18.4 | GHSA-qhgm-jj2j-75wj | high | >=7.18.5 | react-router-dom | React Router: Prototype Pollution via Vendored turbo-stream Deserializ |
| svgo 1.3.2 | GHSA-2p49-hgcm-8545 | high | >=2.8.3 | react-scripts | SVGO removeScripts plugin leaves some executable scripts intact |
| svgo 1.3.2 | GHSA-w27v-7q3p-w38r | high | >=2.8.4 | react-scripts | SVGO: removeScripts allows executable links through namespace and cont |
| webpack-dev-middleware 7.4.5 | GHSA-g84c-rxfj-3j2c | high | >=7.4.6 | react-scripts | webpack-dev-middleware vulnerable to Path Traversal via non-slash-term |
| websocket-driver 0.7.5 | GHSA-c4gv-fww2-jp3r | high | >=0.8.0 | react-scripts | websocket-driver: Denial of service triggered by malformed Sec-WebSock |
| websocket-driver 0.7.5 | GHSA-9g4r-f5gq-qjrr | high | >=0.8.0 | react-scripts | websocket-driver: Denial of service triggered by client sending a sing |
| websocket-driver 0.7.5 | GHSA-7487-9gcw-9w8w | high | >=0.8.1 | react-scripts | websocket-driver: Memory exhaustion triggered by buffering of zero-len |
| websocket-driver 0.7.5 | GHSA-v674-7268-hvqh | high | >=0.8.1 | react-scripts | websocket-driver: Memory exhaustion triggered by buffering of data rec |
| websocket-driver 0.7.5 | GHSA-j7r2-xppq-m353 | high | >=0.8.2 | react-scripts | websocket-driver: Memory exhaustion triggered by small fragment frames |
| websocket-driver 0.7.5 | GHSA-mxfr-rg9v-vp3c | high | >=0.8.3 | react-scripts | websocket-driver: Server crash triggered by client sending message dat |
| websocket-driver 0.7.5 | GHSA-pgmr-8h6h-x8vv | high | >=0.8.3 | react-scripts | websocket-driver: Memory exhaustion triggered by client continuing to  |
| ws 8.21.1 | GHSA-37g9-w4hg-h9qr | high | >=8.23.0 | react-scripts | ws: Memory exhaustion DoS via unbounded automatic pong responses |
| ws 7.5.11 | GHSA-37g9-w4hg-h9qr | high | >=7.5.14 | react-scripts | ws: Memory exhaustion DoS via unbounded automatic pong responses |
| zod 3.25.76 | GHSA-mrhx-c7xc-m3w5 | high | >=4.6.6 | zod | Zod can exhaust memory while validating oversized constrained collecti |
| css-what 3.4.2/6.2.2 | GHSA-4x64-245j-54h4 | moderate | >=8.1.0 | react-scripts | css-what accepts and re-emits raw CSS structural delimiters in selecto |
| css-what 3.4.2/6.2.2 | GHSA-2xp8-p559-r942 | moderate | >=8.1.0 | react-scripts | css-what: Deeply nested selectors overflow the parser call stack |
| css-what 3.4.2/6.2.2 | GHSA-9j36-46c5-8qff | moderate | >=8.1.0 | react-scripts | css-what: Serializing deeply nested selector ASTs exhausts the call st |
| fast-uri 3.1.8 | GHSA-w74x-v6f9-j3xg | moderate | >=3.1.9 | react-scripts | fast-uri vulnerable to URI scheme spoofing via percent-encoded scheme  |
| fast-uri 3.1.8 | GHSA-wjr9-j795-jxcr | moderate | >=3.1.9 | react-scripts | fast-uri vulnerable to host confusion via unchecked WHATWG host canoni |
| glob 7.2.3 | GHSA-c6wh-w8c3-cv3g | moderate | >=14.0.6 | react-scripts | Glob: Absolute `ignore` pattern silently bypassed when `root`/`cwd` pa |
| http-proxy-middleware 2.0.10 | GHSA-vp89-2qrg-8fwc | moderate | >=2.0.11 | react-scripts | http-proxy-middleware smuggles a second request when fixRequestBody ru |
| launch-editor 2.14.1 | GHSA-698v-4r3x-3vcv | moderate | >=2.14.2 | react-scripts | launch-editor: escapeCmdArgs() omits % escaping on Windows |
| launch-editor 2.14.1 | GHSA-r825-w8mm-5pxw | moderate | >=2.14.2 | react-scripts | launch-editor: Editor CLI flag misinterpretation causing arbitrary com |
| postcss-selector-parser 6.1.4 | GHSA-rj75-hqrm-r3gf | moderate | >=6.1.5 | react-scripts, tailwindcss | PostCSS: Quadratic complexity in flat selector parsing allows CPU exha |
| qs 6.16.0 | GHSA-6pq8-jhm2-2vcw | moderate | >=6.16.1 | react-scripts | qs : qs.stringify with arrayFormat 'comma' throws an uncaught TypeErro |
| semver 7.8.1 | GHSA-rfgr-cjwv-66j6 | moderate | >=7.8.6 | @craco/craco, react-scripts | node-semver has Regular Expression Denial of Service (ReDoS) in range  |
| semver 6.3.1 | GHSA-rfgr-cjwv-66j6 | moderate | >=6.3.2 | @babel/plugin-proposal-private-property-in-object, react-scripts | node-semver has Regular Expression Denial of Service (ReDoS) in range  |
| svgo 1.3.2 | GHSA-4vpr-x523-8j87 | moderate | >=2.8.4 | react-scripts | SVGO: removeScripts incompletely sanitizes executable HTML in SVG fore |
| terser 5.48.0 | GHSA-6jpm-p5cq-9q44 | moderate | >=5.51.3 | react-scripts | Terser: Input sourcemap sourcesContent leaks, revealing input source c |
| fast-uri 3.1.8 | GHSA-xhq7-xmqj-769h | low | >=3.1.9 | react-scripts | fast-uri vulnerable to improper path equivalence in relative reference |
| fast-uri 3.1.8 | GHSA-333x-w4r6-6crp | low | >=3.1.9 | react-scripts | fast-uri vulnerable to scheme injection via an unescaped first-segment |
| serialize-javascript 7.0.5 | GHSA-m5mm-p8h7-m29v | low | >=7.1.3 | react-scripts | Serialize JavaScript: Cross-site scripting (XSS) via unescaped </scrip |

## Proposed group order
- **B1 (R1 patches, no framework):** pymongo 4.18.3, dnspython 2.9.2, pypdf 6.21.4 (+ PDF byte/visual checks).
- **B2 (R4 cleanup):** remove python-jose + ecdsa (unused); pyasn1 0.6.5, oauthlib 4.0.1, filelock 4.3.0.
- **B3 (HTTP stack, needs a decision):** (a) FastAPI 0.110.1 → 0.116.2 + Starlette 0.48.x (minor; fixes GHSA-f96h HIGH + GHSA-2c2j) — I propose this; or (b) Starlette 1.x (≥ 1.3.1) + FastAPI ≥ 0.133 to clear all 7 (a Starlette major: needs your written OK). Sign-in burst + SEC2 + openapi diff on top of the usual gate.
- **orjson:** no fix exists → written reason (Q-1719 "no fix"); optionally a later pocket to move the 5 compact `dumps` call sites to an indent-free stdlib path only if you want it (output bytes would need proof).
- **F1 (R2):** react-router-dom/react-router 7.18.5 (patch) + zod → 4.x (unused; or drop it, your call).
- **F2 (R3 via resolutions):** bump our own vulnerable pins (websocket-driver 0.8.3, http-proxy-middleware 2.0.12, launch-editor 2.14.2, qs 6.16.1, serialize-javascript 7.1.3) + add cross-spawn 7.1.1, body-parser 1.20.9, follow-redirects 1.16.2, webpack-dev-middleware 7.4.6, ws 8.23.0 / 7.5.14, fast-uri 3.1.9, postcss-selector-parser 6.1.5, terser 5.51.3, semver 7.8.6 / 6.3.2 — only those that keep `yarn build` + the UI build test green.
- **Left with a note (majors inside react-scripts):** svgo 1 → 2.8.4, glob 7 → 14, css-what 3/6 → 8 — tried in F2 only if the build passes; otherwise documented R3, not shipped to browsers.
