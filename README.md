# zaf-intel

Telegraph Hackathon Season II, Part 2 · Miners / Providers track ·
Mission 01 (Exchange) and Mission 14 (Web3 Native & DeFi).

## Current miner: zaf-intel-v2 (rebuilt 25 Dec 2026)

The first miner (`zaf-intel`, registrationId 6497) was **rejected** in
enforce-mode validation: 5 Intents approved (CRYPTO_PRICE_USD 3/3,
FX_NOW_CAD, FX_NOW_SEK, CURRENCY_EXCHANGE_CONVERT, SSL_VERIFICATION_CERT),
but CVE_LOOKUP_CVSS graded 0/1 and the rest were cancelled. Its endpoint
also lived on an unreachable tunnel. We rebuilt from scratch instead of
waiting on it.

**zaf-intel-v2** is a stdlib-only Python service (`miner-v2/miner.py`)
serving 14 canonical Intents, each fetched live from a named free source:

| Intent | Endpoint | Source |
|---|---|---|
| CRYPTO_PRICE_USD | `/price?symbol=BTC` | Coinbase spot |
| FX_NOW_EUR / CAD / SEK | `/fx?currency=EUR` | frankfurter.dev (ECB) |
| CURRENCY_EXCHANGE_CONVERT | `/convert?from_currency=USD&to_currency=EUR&amount=100` | frankfurter.dev |
| SSL_VERIFICATION_CERT | `/ssl?host=google.com` | verified HTTPS request |
| DNS_RECORD_LOOKUP_GENERAL | `/dns?name=example.com&record_type=A` | Cloudflare DoH |
| CVE_LOOKUP_CVSS | `/cve?cve_id=CVE-2021-44228` | NIST NVD (CVSS v3 primary) |
| GAS_PRICE_GENERAL | `/gas?chain=ethereum` | public JSON-RPC |
| TVL_LOOKUP_GENERAL | `/tvl?protocol=aave` | DefiLlama |
| CRYPTO_YIELD_RATE_GENERAL | `/yield?project=aave-v3&symbol=USDC&chain=Ethereum` | DefiLlama yields (bps) |
| WALLET_BALANCE_CHECK_GENERAL | `/balance?address=0x…&chain=ethereum` | public JSON-RPC |
| ONCHAIN_TX_LOOKUP_GENERAL | `/tx?tx_hash=0x…&chain=sepolia` | public JSON-RPC |
| TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL | `/supply?token=USDC` | ERC-20 `totalSupply()` |

- Live base URL: https://vqlivuq2gpmjhjiywd3vhp32y4.srv.us
  (SSH reverse tunnel; the subdomain is derived from our tunnel key, so it
  is stable across reconnects, and a watchdog restarts miner + tunnel)
- Miner YAML: `miner-v2/miner.yaml` in this repo, SHA-256
  `4a5d4e341a0eb517c03347aec95ecb34e4e598cb76eced04bc634427f431a509`,
  with per-Intent `intent_mapping` so the node reads fields by path.
- Registration: Ethereum Sepolia Diamond
  `0x72a70e949362670Bf8bceAd24eFC5b8f950aa08b`, bond 2.15 test USDC for
  14 Intents, min price 0.01 test USDC. Script: `miner-v2/register.mjs`.
- Status at last update (25 Dec 2026): miner live and externally tested
  on every endpoint; on-chain registration pending Sepolia gas for the
  new testnet wallet. No validation result is claimed yet.

Local test evidence (25 Dec 2026): BTC $49,676 (Coinbase), USD/EUR 0.93502,
100 USD = 93.502 EUR, google.com certificate valid, expired/self-signed
badssl invalid, CVE-2021-44228 CVSS 10.0, CVE-2014-0160 CVSS 7.5,
Aave TVL $14.32B, aave-v3 USDC supply APY 351 bps, USDC total supply
46.74B, Sepolia tx lookup confirmed.

## Telegraph MCP evidence

See [MCP-EVIDENCE.md](MCP-EVIDENCE.md): two paid `telegraph_ask` calls in
test USDC, self-funded, no independent users claimed. Fresh MCP evidence
from the rebuilt setup will be added after registration.

## Honest limits

- Testnet only; bonds and earnings are test USDC, not real revenue.
- The endpoint runs behind an SSH reverse tunnel from a single VM;
  uptime depends on that VM and tunnel, mitigated by a watchdog.
- Free upstream APIs have rate limits; answers carry source + timestamp.

## Reproduction

See [SUBMISSION-GUIDE.md](SUBMISSION-GUIDE.md), and run the miner yourself:
`PORT=8921 python3 miner-v2/miner.py`, then call the endpoints above.
