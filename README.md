# zaf-intel

A Telegraph Miner built for **Telegraph Hackathon Season II, Part 2**
(Miners / Providers track), serving canonical Intents for two missions:

- **Mission 01 — Exchange**
- **Mission 14 — Web3 Native & DeFi**

## Registration

| Field | Value |
|---|---|
| Miner slug | `zaf-intel` |
| Network | Ethereum Sepolia (testnet) |
| registrationId | **6497** |
| Registration tx | `0x4c5da3a3287427950154ebc8c119d29f77655ac8566fd0f4450a92ecb85f38e8` (block 12367926, `MinerRegistered`) |
| Bond | 2.78 test USDC (23 Intents at registration) |
| Miner YAML | https://aberdeen-told-edwards-wireless.trycloudflare.com/miner.yaml |
| Current YAML SHA-256 (21 Intents, after `updateMiner`) | `0xe2112eb31d9382aa81c47a915d4f2d462caee8604673cc5912f3b6b3a48c6f69` |

The miner is a FastAPI service behind an HTTPS tunnel. The tunnel hostname
can change when the tunnel restarts; the YAML URL above is the one recorded
on-chain at the last `updateMiner`. [MENUNGGU HERMES: konfirmasi URL tunnel
masih sama / URL stabil pengganti]

## Intents served (21, after `updateMiner`)

| Intent | Endpoint | Data source |
|---|---|---|
| CRYPTO_PRICE_USD | `/price` | Binance spot → Coinbase → CoinGecko |
| FX_NOW_EUR / FX_NOW_CAD / FX_NOW_SEK | `/fx` | frankfurter.dev (ECB) |
| CURRENCY_EXCHANGE_CONVERT | `/convert` | frankfurter.dev |
| SSL_VERIFICATION_CERT | `/ssl` | Direct TLS handshake |
| GAS_PRICE_GENERAL | `/gas` | Public JSON-RPC (`eth_gasPrice`) + native price |
| TVL_LOOKUP_GENERAL | `/tvl` | DefiLlama |
| WALLET_BALANCE_CHECK_GENERAL | `/balance` | JSON-RPC (native + ERC-20, ENS) |
| ONCHAIN_TX_LOOKUP_GENERAL | `/tx` | JSON-RPC (tx + receipt) |
| TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL | `/supply` | ERC-20 `totalSupply()` on-chain |
| FINANCIAL_DATA_GENERAL | `/financial` | CoinGecko |
| CRYPTO_YIELD_RATE_GENERAL | `/yield` | DefiLlama yields (supply APY in bps) |
| ONCHAIN_METRIC_VERIFY_GENERAL | `/metric` | Archive RPC at a specific block |
| LIQUIDITY_DEPTH_VERIFY_GENERAL | `/liquidity` | DexScreener |
| CVE_LOOKUP_CVSS | `/cve` | NVD → CIRCL |
| SENTIMENT_ANALYSIS_GENERAL | `/sentiment` | LLM |
| AI_TEXT_DETECTION_GENERAL | `/ai-text` | Stylometry + LLM |
| TEXT_AUTHENTICITY_CHECK_GENERAL | `/authenticity` | Stylometry + LLM |
| TELEGRAPH_KNOWLEDGE_GENERAL | `/knowledge` | Telegraph docs KB + LLM |
| CONTENT_EXTRACTION_GENERAL | `/extract` | Headless-browser fetch + LLM |

Most relevant to **Mission 01 (Exchange)**: CRYPTO_PRICE_USD, FX_NOW_*,
CURRENCY_EXCHANGE_CONVERT, FINANCIAL_DATA_GENERAL, LIQUIDITY_DEPTH_VERIFY_GENERAL,
TVL_LOOKUP_GENERAL, CRYPTO_YIELD_RATE_GENERAL.

Most relevant to **Mission 14 (Web3 Native & DeFi)**: TVL_LOOKUP_GENERAL,
CRYPTO_YIELD_RATE_GENERAL, GAS_PRICE_GENERAL, WALLET_BALANCE_CHECK_GENERAL,
ONCHAIN_TX_LOOKUP_GENERAL, TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL,
ONCHAIN_METRIC_VERIFY_GENERAL, LIQUIDITY_DEPTH_VERIFY_GENERAL, CRYPTO_PRICE_USD.

`DNS_RECORD_LOOKUP_GENERAL` and `URL_SAFE_GENERAL` were registered initially
and temporarily removed (see validation status below).

## Validation status (honest, as of 24 Dec 2026)

- First validation round (enforce mode): **rejected**. Six Intents were
  already approved — CRYPTO_PRICE_USD (2/2), FX_NOW_CAD (1/1), FX_NOW_SEK
  (1/1), CURRENCY_EXCHANGE_CONVERT (1/1), SSL_VERIFICATION_CERT (1/1),
  TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL — but `DNS_RECORD_LOOKUP_GENERAL` passed
  only 2 of 5 checks (needs ≥3), which rejected the whole registration.
- Root cause found: duplicate DoH headers (`Accept` + `accept`) made the
  Cloudflare DoH endpoint answer 400, silently falling back to Google DoH.
  Fixed (case-insensitive headers, dual-resolver fallback), and DNS +
  URL_SAFE were temporarily removed so one failing Intent cannot reject the
  whole registration.
- `updateMiner` for registrationId 6497 was sent on-chain (block 12368047)
  with the 21-Intent YAML above. Re-validation of the 21 Intents was pending
  at last report.
- [MENUNGGU HERMES: hasil re-validasi devnode terbaru per Intent
  (approved/rejected + skor), activation_status sekarang, dan apakah DNS +
  URL_SAFE sudah ditambahkan kembali]

## Telegraph MCP evidence

Two paid `telegraph_ask` calls were made through the Telegraph MCP client
(v2.4.3, stdio) with a separate testnet wallet and 0.3 test USDC escrow.
Details in [MCP-EVIDENCE.md](MCP-EVIDENCE.md). Both asks were self-funded
testnet usage; there are no independent users yet, and we do not claim any.

## Honest limits

- **Testnet only.** Miner earnings and bonds are test USDC, not real revenue.
- The endpoint runs behind a quick tunnel; external reachability from some
  networks has hit Cloudflare 403 responses, while the Telegraph devnode
  successfully fetched the YAML and called endpoints during validation.
- LLM-backed Intents depend on a free-tier model with a local fallback;
  answer quality varies with model availability.
- No mainnet deployment yet.

## Reproduction

See [SUBMISSION-GUIDE.md](SUBMISSION-GUIDE.md) for how to verify the
on-chain registration, the YAML hash, the endpoints, and the MCP evidence.
