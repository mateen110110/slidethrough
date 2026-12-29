# Dependency review

[MIT](LICENSE) covers the original SlideThrough code and documentation. This source archive contains dependency references, not installed packages, media, service credentials, or third-party executables. No license to external services or trademarks is granted.

## External programs

- [mautrix-meta v0.2612.0](https://github.com/mautrix/meta/tree/v0.2612.0) supplies the Instagram executable. It is a separate AGPL-licensed process. SlideThrough uses the provisioning API and reads its local database.
- [Synapse](https://github.com/element-hq/synapse) runs as a separate homeserver. Its package offers the AGPL or an Element commercial license. SlideThrough uses the Matrix client API and reads the local database.
- The separate Photon CLI 2.3.0 package declares MIT. The installer pins it locally in the Photon adapter. Photon and Instagram account terms apply separately.

This review assumes source-only distribution and independent programs. If packaging dependencies, preserve their licenses, attributions and applicable notices. Before distributing binaries or hosting modifications, review corresponding source obligations, including the AGPL network provision for modified programs. See the [AGPL text](https://www.gnu.org/licenses/agpl-3.0.html) and [GNU guidance on aggregation](https://www.gnu.org/licenses/gpl-faq.html#MereAggregation).

## Inventory

Python declarations come from installed distribution metadata and license files. BSD here means the metadata does not specify a variant. npm declarations come from the lockfile, including optional and development packages. Review these again after updates.

### Python

| Package | Version | Declared license |
|---|---|---|
| annotated-types | 0.8.0 | MIT |
| attrs | 26.1.0 | MIT |
| Automat | 25.4.16 | MIT (license text) |
| bcrypt | 5.1.0 | Apache-2.0 |
| bleach | 6.4.0 | Apache Software License |
| canonicaljson | 2.0.0 | Apache License, Version 2.0 |
| certifi | 2026.11.20 | MPL-2.0 |
| cffi | 2.1.1 | MIT-0 |
| charset-normalizer | 3.5.3 | MIT |
| constantly | 23.10.4 | MIT |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause |
| hyperlink | 21.0.0 | MIT |
| idna | 3.22 | BSD-3-Clause |
| ijson | 3.6.0 | BSD-3-Clause AND ISC |
| immutabledict | 4.3.1 | MIT |
| Incremental | 24.11.0 | MIT License |
| Jinja2 | 3.1.6 | BSD License |
| jsonschema | 4.26.0 | MIT |
| jsonschema-specifications | 2025.9.1 | MIT |
| MarkupSafe | 3.0.4 | BSD-3-Clause |
| matrix-common | 1.3.0 | Apache Software License |
| matrix-synapse | 1.143.0 | AGPL-3.0-or-later OR LicenseRef-Element-Commercial |
| msgpack | 1.2.4 | Apache-2.0 |
| multipart | 2.0.2 | MIT License |
| netaddr | 1.3.0 | BSD License |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause |
| phonenumbers | 9.0.45 | Apache-2.0 |
| pillow | 13.0.0 | MIT-CMU |
| prometheus_client | 0.21.1 | Apache Software License 2.0 |
| pyasn1 | 0.6.5 | BSD-2-Clause |
| pyasn1_modules | 0.4.2 | BSD |
| pycparser | 3.12 | BSD-3-Clause |
| pydantic | 2.14.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| pymacaroons | 0.13.0 | MIT |
| PyNaCl | 1.6.2 | Apache-2.0 |
| pyOpenSSL | 26.5.1 | Apache-2.0 |
| python-multipart | 0.0.37 | Apache-2.0 |
| PyYAML | 6.0.5 | MIT |
| referencing | 0.37.0 | MIT |
| requests | 2.34.2 | Apache-2.0 |
| rpds-py | 2026.9.1 | MIT |
| semantic-version | 2.10.0 | BSD |
| service-identity | 26.1.0 | MIT |
| setuptools | 84.2.1 | MIT |
| setuptools-rust | 1.14.0 | MIT License |
| signedjson | 1.1.4 | Apache-2.0 (license file) |
| six | 1.17.0 | MIT |
| sortedcontainers | 2.4.0 | Apache 2.0 |
| treq | 26.7.0 | MIT |
| Twisted | 26.10.0 | MIT |
| typing-inspection | 0.4.5 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |
| unpaddedbase64 | 2.1.0 | Apache-2.0 |
| urllib3 | 2.8.1 | MIT |
| webencodings | 0.6.1 | BSD License |
| zope.interface | 8.7 | ZPL-2.1 |

### npm

| Package | Version | Declared license |
|---|---|---|
| @better-auth/core | 1.4.18 | Unspecified |
| @better-auth/telemetry | 1.4.18 | Unspecified |
| @better-auth/utils | 0.3.0 | MIT |
| @better-fetch/fetch | 1.1.21 | Unspecified |
| @borewit/text-codec | 1.0.0 | MIT |
| @bufbuild/protobuf | 2.17.0 | (Apache-2.0 AND BSD-3-Clause) |
| @clack/core | 1.6.1 | MIT |
| @clack/prompts | 1.9.1 | MIT |
| @colors/colors | 1.5.0 | MIT |
| @commander-js/extra-typings | 14.0.0 | MIT |
| @elysiajs/eden | 1.4.9 | MIT |
| @esbuild/aix-ppc64 | 0.28.2 | MIT |
| @esbuild/android-arm | 0.28.2 | MIT |
| @esbuild/android-arm64 | 0.28.2 | MIT |
| @esbuild/android-x64 | 0.28.2 | MIT |
| @esbuild/darwin-arm64 | 0.28.2 | MIT |
| @esbuild/darwin-x64 | 0.28.2 | MIT |
| @esbuild/freebsd-arm64 | 0.28.2 | MIT |
| @esbuild/freebsd-x64 | 0.28.2 | MIT |
| @esbuild/linux-arm | 0.28.2 | MIT |
| @esbuild/linux-arm64 | 0.28.2 | MIT |
| @esbuild/linux-ia32 | 0.28.2 | MIT |
| @esbuild/linux-loong64 | 0.28.2 | MIT |
| @esbuild/linux-mips64el | 0.28.2 | MIT |
| @esbuild/linux-ppc64 | 0.28.2 | MIT |
| @esbuild/linux-riscv64 | 0.28.2 | MIT |
| @esbuild/linux-s390x | 0.28.2 | MIT |
| @esbuild/linux-x64 | 0.28.2 | MIT |
| @esbuild/netbsd-arm64 | 0.28.2 | MIT |
| @esbuild/netbsd-x64 | 0.28.2 | MIT |
| @esbuild/openbsd-arm64 | 0.28.2 | MIT |
| @esbuild/openbsd-x64 | 0.28.2 | MIT |
| @esbuild/openharmony-arm64 | 0.28.2 | MIT |
| @esbuild/sunos-x64 | 0.28.2 | MIT |
| @esbuild/win32-arm64 | 0.28.2 | MIT |
| @esbuild/win32-ia32 | 0.28.2 | MIT |
| @esbuild/win32-x64 | 0.28.2 | MIT |
| @grpc/grpc-js | 1.14.7 | Apache-2.0 |
| @grpc/proto-loader | 0.8.1 | Apache-2.0 |
| @js-sdsl/ordered-map | 4.4.2 | MIT |
| @noble/ciphers | 2.5.0 | MIT |
| @noble/hashes | 2.5.1 | MIT |
| @opentelemetry/api | 1.9.1 | Apache-2.0 |
| @opentelemetry/api-logs | 0.218.0 | Apache-2.0 |
| @opentelemetry/context-async-hooks | 2.12.2 | Apache-2.0 |
| @opentelemetry/core | 2.12.2 | Apache-2.0 |
| @opentelemetry/exporter-logs-otlp-http | 0.218.0 | Apache-2.0 |
| @opentelemetry/core | 2.7.1 | Apache-2.0 |
| @opentelemetry/exporter-metrics-otlp-http | 0.218.0 | Apache-2.0 |
| @opentelemetry/core | 2.7.1 | Apache-2.0 |
| @opentelemetry/resources | 2.7.1 | Apache-2.0 |
| @opentelemetry/sdk-metrics | 2.7.1 | Apache-2.0 |
| @opentelemetry/exporter-trace-otlp-http | 0.218.0 | Apache-2.0 |
| @opentelemetry/core | 2.7.1 | Apache-2.0 |
| @opentelemetry/resources | 2.7.1 | Apache-2.0 |
| @opentelemetry/sdk-trace-base | 2.7.1 | Apache-2.0 |
| @opentelemetry/instrumentation | 0.219.0 | Apache-2.0 |
| @opentelemetry/instrumentation-undici | 0.29.0 | Apache-2.0 |
| @opentelemetry/api-logs | 0.219.0 | Apache-2.0 |
| @opentelemetry/otlp-exporter-base | 0.218.0 | Apache-2.0 |
| @opentelemetry/core | 2.7.1 | Apache-2.0 |
| @opentelemetry/otlp-transformer | 0.218.0 | Apache-2.0 |
| @opentelemetry/core | 2.7.1 | Apache-2.0 |
| @opentelemetry/resources | 2.7.1 | Apache-2.0 |
| @opentelemetry/sdk-metrics | 2.7.1 | Apache-2.0 |
| @opentelemetry/sdk-trace-base | 2.7.1 | Apache-2.0 |
| @opentelemetry/resources | 2.12.2 | Apache-2.0 |
| @opentelemetry/sdk-logs | 0.218.0 | Apache-2.0 |
| @opentelemetry/core | 2.7.1 | Apache-2.0 |
| @opentelemetry/resources | 2.7.1 | Apache-2.0 |
| @opentelemetry/sdk-metrics | 2.12.2 | Apache-2.0 |
| @opentelemetry/sdk-trace | 2.12.2 | Apache-2.0 |
| @opentelemetry/sdk-trace-base | 2.12.2 | Apache-2.0 |
| @opentelemetry/semantic-conventions | 1.45.0 | Apache-2.0 |
| @photon-ai/advanced-imessage | 2.5.0 | MIT |
| @photon-ai/cli | 2.3.0 | MIT |
| @photon-ai/otel | 3.10.0 | Apache-2.0 |
| @photon-ai/proto | 0.2.4 | MIT |
| @pnpm/config.env-replace | 1.1.0 | MIT |
| @pnpm/network.ca-file | 1.0.2 | MIT |
| graceful-fs | 4.2.10 | ISC |
| @pnpm/npm-conf | 3.0.3 | MIT |
| @protobufjs/aspromise | 1.1.2 | BSD-3-Clause |
| @protobufjs/base64 | 1.1.2 | BSD-3-Clause |
| @protobufjs/codegen | 2.0.5 | BSD-3-Clause |
| @protobufjs/eventemitter | 1.1.1 | BSD-3-Clause |
| @protobufjs/fetch | 1.1.1 | BSD-3-Clause |
| @protobufjs/float | 1.0.2 | BSD-3-Clause |
| @protobufjs/path | 1.1.2 | BSD-3-Clause |
| @protobufjs/pool | 1.1.0 | BSD-3-Clause |
| @protobufjs/utf8 | 1.1.2 | BSD-3-Clause |
| @repeaterjs/repeater | 3.1.0 | MIT |
| @sinclair/typebox | 0.34.52 | MIT |
| @spectrum-ts/core | 12.18.0 | Apache-2.0 |
| @spectrum-ts/imessage | 12.18.0 | Apache-2.0 |
| @standard-schema/spec | 1.1.0 | MIT |
| @tokenizer/inflate | 0.6.1 | MIT |
| @tokenizer/token | 1.0.0 | MIT |
| @types/node | 22.20.8 | MIT |
| abort-controller-x | 0.5.0 | MIT |
| ansi-align | 3.0.1 | ISC |
| ansi-regex | 5.0.1 | MIT |
| ansi-styles | 4.3.0 | MIT |
| atomically | 2.1.1 | MIT |
| better-auth | 1.4.18 | MIT |
| better-call | 1.1.8 | MIT |
| boolbase | 1.0.0 | ISC |
| boxen | 8.0.1 | MIT |
| ansi-regex | 6.6.0 | MIT |
| ansi-styles | 6.2.3 | MIT |
| camelcase | 8.0.0 | MIT |
| emoji-regex | 10.6.0 | MIT |
| string-width | 7.2.0 | MIT |
| strip-ansi | 7.2.0 | MIT |
| wrap-ansi | 9.0.2 | MIT |
| bundle-name | 4.1.1 | MIT |
| camelcase | 5.3.1 | MIT |
| chalk | 5.6.2 | MIT |
| chardet | 2.2.0 | MIT |
| cheerio | 1.2.0 | MIT |
| cheerio-select | 2.1.0 | BSD-2-Clause |
| undici | 7.30.5 | MIT |
| cjs-module-lexer | 2.3.0 | MIT |
| cli-boxes | 3.0.0 | MIT |
| cli-table3 | 0.6.5 | MIT |
| cliui | 8.0.1 | ISC |
| color-convert | 2.0.1 | MIT |
| color-name | 1.1.4 | MIT |
| commander | 14.0.3 | MIT |
| config-chain | 1.1.13 | MIT |
| ini | 1.3.8 | ISC |
| configstore | 7.1.0 | BSD-2-Clause |
| cookie | 1.1.1 | MIT |
| css-select | 5.2.2 | BSD-2-Clause |
| css-what | 6.2.2 | BSD-2-Clause |
| debug | 4.4.3 | MIT |
| deep-extend | 0.6.0 | MIT |
| default-browser | 5.5.1 | MIT |
| default-browser-id | 5.0.1 | MIT |
| define-lazy-prop | 3.0.0 | MIT |
| defu | 6.1.7 | MIT |
| dom-serializer | 2.0.0 | MIT |
| domelementtype | 2.3.0 | BSD-2-Clause |
| domhandler | 5.0.3 | BSD-2-Clause |
| domutils | 3.2.2 | BSD-2-Clause |
| dot-prop | 9.0.0 | MIT |
| elysia | 1.4.34 | MIT |
| emoji-regex | 8.0.0 | MIT |
| encoding-sniffer | 0.2.1 | MIT |
| iconv-lite | 0.6.3 | MIT |
| entities | 4.5.0 | BSD-2-Clause |
| es-module-lexer | 3.0.6 | MIT |
| esbuild | 0.28.2 | MIT |
| escalade | 3.2.0 | MIT |
| escape-goat | 4.0.0 | MIT |
| exact-mirror | 0.2.9 | MIT |
| fast-decode-uri-component | 1.0.1 | MIT |
| fast-string-truncated-width | 3.0.3 | MIT |
| fast-string-width | 3.0.2 | MIT |
| fast-wrap-ansi | 0.2.4 | MIT |
| file-type | 22.4.0 | MIT |
| foldline | 1.1.0 | MIT |
| fsevents | 2.3.3 | MIT |
| get-caller-file | 2.0.5 | ISC |
| get-east-asian-width | 1.7.0 | MIT |
| global-directory | 4.0.1 | MIT |
| graceful-fs | 4.2.12 | BlueOak-1.0.0 |
| htmlparser2 | 10.1.0 | MIT |
| entities | 7.0.1 | BSD-2-Clause |
| iconv-lite | 0.7.3 | MIT |
| ieee754 | 1.2.1 | BSD-3-Clause |
| import-in-the-middle | 3.7.2 | Apache-2.0 |
| ini | 4.1.1 | ISC |
| is-docker | 3.0.0 | MIT |
| is-fullwidth-code-point | 3.0.0 | MIT |
| is-in-ci | 1.0.0 | MIT |
| is-in-ssh | 1.0.0 | MIT |
| is-inside-container | 1.0.0 | MIT |
| is-installed-globally | 1.0.1 | MIT |
| is-npm | 6.1.0 | MIT |
| is-path-inside | 4.0.0 | MIT |
| is-wsl | 3.1.1 | MIT |
| jose | 6.3.1 | MIT |
| ky | 1.14.3 | MIT |
| kysely | 0.28.21 | MIT |
| latest-version | 9.0.0 | MIT |
| lodash.camelcase | 4.3.0 | MIT |
| long | 5.3.2 | Apache-2.0 |
| lru-cache | 11.6.3 | BlueOak-1.0.0 |
| marked | 18.4.2 | MIT |
| memoirist | 0.4.0 | MIT |
| mime-db | 1.54.0 | MIT |
| mime-types | 3.0.2 | MIT |
| minimist | 1.2.8 | MIT |
| module-details-from-path | 1.0.4 | MIT |
| ms | 2.1.3 | MIT |
| nanostores | 1.5.5 | MIT |
| nice-grpc | 2.2.0 | MIT |
| nice-grpc-common | 2.0.4 | MIT |
| nth-check | 2.1.1 | BSD-2-Clause |
| open | 11.0.4 | MIT |
| open-graph-scraper | 6.14.1 | MIT |
| openapi-types | 13.1.1 | MIT |
| package-json | 10.0.1 | MIT |
| parse5 | 7.3.0 | MIT |
| parse5-htmlparser2-tree-adapter | 7.1.0 | MIT |
| parse5-parser-stream | 7.1.2 | MIT |
| entities | 6.0.1 | BSD-2-Clause |
| picocolors | 1.1.1 | ISC |
| powershell-utils | 0.2.1 | MIT |
| proto-list | 1.2.4 | ISC |
| protobufjs | 7.6.6 | BSD-3-Clause |
| pupa | 3.3.1 | MIT |
| rc | 1.2.8 | (BSD-2-Clause OR MIT OR Apache-2.0) |
| ini | 1.3.8 | ISC |
| registry-auth-token | 5.1.1 | MIT |
| registry-url | 6.0.1 | MIT |
| require-directory | 2.1.1 | MIT |
| require-in-the-middle | 8.0.1 | MIT |
| rou3 | 0.7.12 | MIT |
| run-applescript | 7.1.0 | MIT |
| safer-buffer | 2.1.2 | MIT |
| semver | 7.8.6 | ISC |
| set-cookie-parser | 2.7.3 | MIT |
| sisteransi | 2.0.1 | MIT |
| string-width | 4.2.3 | MIT |
| strip-ansi | 6.0.1 | MIT |
| strip-json-comments | 2.0.1 | MIT |
| strtok3 | 10.11.0 | MIT |
| stubborn-fs | 2.0.0 | MIT |
| stubborn-utils | 1.0.2 | MIT |
| token-types | 6.2.2 | MIT |
| ts-error | 1.0.6 | MIT |
| tsx | 4.23.16 | MIT |
| type-fest | 4.41.0 | (MIT OR CC0-1.0) |
| typescript | 5.9.3 | Apache-2.0 |
| uint8array-extras | 1.6.0 | MIT |
| uncrypto | 0.1.3 | MIT |
| undici | 8.14.1 | MIT |
| undici-types | 6.21.0 | MIT |
| update-notifier | 7.3.1 | BSD-2-Clause |
| vcf | 2.1.2 | MIT |
| whatwg-encoding | 3.1.1 | MIT |
| iconv-lite | 0.6.3 | MIT |
| whatwg-mimetype | 4.0.0 | MIT |
| when-exit | 2.1.5 | MIT |
| widest-line | 5.0.0 | MIT |
| ansi-regex | 6.6.0 | MIT |
| emoji-regex | 10.6.0 | MIT |
| string-width | 7.2.0 | MIT |
| strip-ansi | 7.2.0 | MIT |
| wrap-ansi | 7.0.0 | MIT |
| wsl-utils | 1.0.1 | MIT |
| xdg-basedir | 5.1.0 | MIT |
| y18n | 5.0.8 | ISC |
| yargs | 17.7.3 | MIT |
| yargs-parser | 21.1.1 | ISC |
| zod | 4.6.7 | MIT |
