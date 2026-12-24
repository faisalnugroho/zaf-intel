# Telegraph MCP evidence — summary

Recorded 19 Dec 2026. Testnet only (Ethereum Sepolia, test USDC).
Both asks were self-funded by the team; no independent users are claimed.

## Setup

- Client: Telegraph MCP **v2.4.3**, stdio transport
- Wallet: separate testnet wallet, funded with 0.5 test USDC +
  0.0005 Sepolia ETH; escrow 0.3 test USDC
- Network: Ethereum Sepolia

## Ask 1 — structured Intent

- Tool: `telegraph_ask`
- Intent: `CRYPTO_PRICE_USD`, params `{symbol: BTC}`
- Result: `{"price_usd": 47021.66}`
- Served by: miner `Agbe Crypto Price (Coinbase)`, id 6406
- Cost: $0.01 test USDC
- receipt_hash: `0x9fbf45af…4fe8c8f` (truncated in our notes)
- Epoch: 224

## Ask 2 — natural language routing

- Tool: `telegraph_ask`
- Prompt: "What is the total value locked in Aave right now?"
- Routed intent: `TVL_LOOKUP_GENERAL`
- Result: TVL $14.08B
- Served by: miner `PREFLIGHT Infrastructure Signals`, id 6255

## Pending

- [MENUNGGU HERMES: receipt_hash penuh Ask 1, biaya/receipt Ask 2,
  signal_hash, dan snapshot account sebelum/sesudah dari file bukti
  lengkap, setelah dipastikan bebas secret]
- [MENUNGGU HERMES: ask tambahan yang dirutekan ke zaf-intel sendiri
  (registrationId 6497) setelah re-validasi, bila ada]
