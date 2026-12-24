# Submission / reproduction guide — zaf-intel

Telegraph Hackathon Season II, Part 2 · Miners / Providers track ·
Mission 01 (Exchange) and Mission 14 (Web3 Native & DeFi).

Everything below is testnet (Ethereum Sepolia). No real funds are involved.

## 1. Verify the on-chain registration

- Network: **Ethereum Sepolia**
- registrationId: **6497**, slug `zaf-intel`
- Registration transaction:
  `0x4c5da3a3287427950154ebc8c119d29f77655ac8566fd0f4450a92ecb85f38e8`
  (block 12367926, `MinerRegistered` log; bond 2.78 test USDC for the
  original 23 Intents, confirmed via `minerBondOf`)
- `updateMiner` for the current 21-Intent YAML was sent at block 12368047.
- Node index check: `GET /api/miners/6497` on the Telegraph devnode returned
  slug `zaf-intel`, `activation_status: pending`, 23 Intents,
  `registered_at: 2026-12-19T06:57:37Z` before the update.
- [MENUNGGU HERMES: activation_status dan daftar Intent approved terbaru
  sesudah re-validasi 21 Intent]

## 2. Verify the Miner YAML and its hash

```bash
curl -s https://aberdeen-told-edwards-wireless.trycloudflare.com/miner.yaml | sha256sum
# expected (21-Intent YAML recorded by updateMiner):
# e2112eb31d9382aa81c47a915d4f2d462caee8604673cc5912f3b6b3a48c6f69
```

Notes:

- The original 23-Intent YAML hashed to
  `0x5e93badaf923ace8059699115216b6398d8347d28bd949325e0237a6d6c43908`;
  the hash above supersedes it after `updateMiner` removed
  `DNS_RECORD_LOOKUP_GENERAL` and `URL_SAFE_GENERAL`.
- The endpoint sits behind a Cloudflare quick tunnel. From some networks
  the tunnel answers 403 before reaching the origin; the Telegraph devnode
  fetched the YAML and called the endpoints successfully during validation.
- [MENUNGGU HERMES: konfirmasi URL tunnel masih aktif / URL stabil, dan hash
  YAML terkini bila ada updateMiner berikutnya]

## 3. Call the endpoints directly

Base URL: `https://aberdeen-told-edwards-wireless.trycloudflare.com`

```bash
curl "$BASE/health"
curl "$BASE/price?symbol=BTC"          # CRYPTO_PRICE_USD
curl "$BASE/tvl?protocol=aave"         # TVL_LOOKUP_GENERAL
curl "$BASE/gas?chain=base"            # GAS_PRICE_GENERAL
curl "$BASE/fx?currency=EUR"           # FX_NOW_EUR
curl "$BASE/yield?project=aave-v3&symbol=USDC&chain=Ethereum"
```

Local test results recorded 19 Dec 2026 (against the service directly):
`/price?symbol=BTC` → 46930.46; `/fx?currency=EUR` → 0.93423;
`/gas?chain=ethereum` → 0.0797 gwei; `/tvl?protocol=aave` → Aave V3
$12,819,192,483; `/yield` (aave-v3 USDC Ethereum) → supply_apy 323.34 bps;
`/ssl?host=example.com` → true; `/cve?cve_id=CVE-2024-3094` → 10.0 CRITICAL.
Full Intent → endpoint → data-source mapping is in the README.

## 4. Reproduce the Telegraph MCP evidence

Client: Telegraph MCP **v2.4.3** over stdio, separate testnet wallet funded
with 0.5 test USDC + 0.0005 Sepolia ETH, escrow 0.3 test USDC.

1. `telegraph_ask` with intent `CRYPTO_PRICE_USD`, params `{symbol: BTC}`
   → `{"price_usd": 47021.66}` served by miner `Agbe Crypto Price (Coinbase)`
   (id 6406), cost $0.01 test USDC, receipt_hash `0x9fbf45af…4fe8c8f`,
   epoch 224.
2. `telegraph_ask` natural language: "What is the total value locked in Aave
   right now?" → routed to `TVL_LOOKUP_GENERAL`, served by miner
   `PREFLIGHT Infrastructure Signals` (id 6255), TVL $14.08B.

See [MCP-EVIDENCE.md](MCP-EVIDENCE.md) for the summary record.
[MENUNGGU HERMES: file bukti MCP lengkap yang bisa dipublikasikan
(tools list, account sebelum/sesudah, receipt penuh, signal_hash) dan
konfirmasi tidak ada secret di dalamnya]

Both asks were self-funded testnet usage by the team. No independent-user
consumption is claimed.

## 5. What is still pending before final submission

- [MENUNGGU HERMES: hasil re-validasi per Intent + skor node terbaru]
- [MENUNGGU HERMES: status hidup miner / reliability endpoint sejak updateMiner]
- [MENUNGGU HERMES: apakah DNS + URL_SAFE sudah ditambahkan kembali]
- Demo video 2–5 minutes (script prepared, recording pending stable Intents).
- Final entry via Anjoman before 1 Jan 2027 23:59 UTC — not yet submitted.
