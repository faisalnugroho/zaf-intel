#!/usr/bin/env python3
import yaml
BASE = open("tunnel_url.txt").read().strip()
def ep(path, desc, intents, params):
    return {"path":path,"external_path":path,"method":"GET","description":desc,
            "intents":intents,
            "params":{"query":{"required":[
                {"name":n,"type":t,"intents":["*"],"description":d} for n,t,d in params]}}}
INTENTS = ["CRYPTO_PRICE_USD","FX_NOW_EUR","FX_NOW_CAD","FX_NOW_SEK",
 "CURRENCY_EXCHANGE_CONVERT","SSL_VERIFICATION_CERT","DNS_RECORD_LOOKUP_GENERAL",
 "CVE_LOOKUP_CVSS","GAS_PRICE_GENERAL","TVL_LOOKUP_GENERAL","CRYPTO_YIELD_RATE_GENERAL",
 "WALLET_BALANCE_CHECK_GENERAL","ONCHAIN_TX_LOOKUP_GENERAL","TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL"]
doc = {
 "version":"1","kind":"miner","slug":"zaf-intel-v2","protocol":"generic",
 "name":"ZAF Intel v2 — Exchange & DeFi data",
 "description":"Live deterministic market and on-chain data for Mission 01 Exchange and Mission 14 Web3 Native & DeFi: crypto spot prices (Coinbase), ECB FX rates and conversion (frankfurter.dev), TLS certificate validity, DNS records (Cloudflare DoH), CVE CVSS v3 scores (NVD), EVM gas prices, protocol TVL and supply APY (DefiLlama), wallet balances, transaction lookup and token total supply via public JSON-RPC. Every answer is fetched live at question time, cached briefly where safe (v3), and carries its source and timestamp.",
 "base_url":BASE,
 # Node now requires top-level input_schema/output_schema (competitor
 # updateMiner rejections 24-25 Dec 2026); guide still calls them optional.
 "input_schema":{"type":"object","properties":{k:{"type":t} for k,t in [
   ("symbol","string"),("currency","string"),("from_currency","string"),
   ("to_currency","string"),("amount","number"),("host","string"),
   ("name","string"),("record_type","string"),("cve_id","string"),
   ("chain","string"),("protocol","string"),("project","string"),
   ("address","string"),("token","string"),("tx_hash","string")]}},
 "output_schema":{"type":"object","properties":{k:{"type":t} for k,t in [
   ("price_usd","number"),("rate","number"),("converted_amount","number"),
   ("certificate_valid","boolean"),("has_record","boolean"),
   ("cvss_score","number"),("gas_price_gwei","number"),
   ("transfer_fee_usd","number"),("tvl_usd","number"),
   ("supply_apy","number"),("balance","number"),("total_supply","number"),
   ("status","string"),("source","string"),("as_of","string")]}},
 "docs":{"repository":"https://github.com/faisalnugroho/zaf-intel"},
 "endpoints":[
  ep("/price","Current spot price of a cryptocurrency in US dollars. Query param symbol is the asset ticker, e.g. BTC, ETH, SOL, BNB, XRP. Returns price_usd as a number.",["CRYPTO_PRICE_USD"],[("symbol","string","Asset symbol, e.g. BTC")]),
  ep("/fx","Current mid-market exchange rate: how many units of the currency one US dollar buys. Query param currency is an ISO code such as EUR, CAD or SEK. Returns rate as a number in currency per USD.",["FX_NOW_EUR","FX_NOW_CAD","FX_NOW_SEK"],[("currency","string","Currency code quoted per US dollar, e.g. EUR")]),
  ep("/convert","Convert an amount between two currencies at today's ECB rate. Params from_currency, to_currency and amount. Returns converted_amount as a number.",["CURRENCY_EXCHANGE_CONVERT"],[("from_currency","string","Currency code to convert from, e.g. USD"),("to_currency","string","Currency code to convert into, e.g. EUR"),("amount","number","Amount to convert, in the source currency, e.g. 100")]),
  ep("/ssl","Check whether the TLS certificate of a hostname is currently valid and trusted, by completing a verified HTTPS request. Param host, e.g. google.com. Returns certificate_valid true or false.",["SSL_VERIFICATION_CERT"],[("host","string","Hostname, e.g. google.com")]),
  ep("/dns","Look up DNS records for a domain via Cloudflare DNS-over-HTTPS. Params name and record_type (A, AAAA, CNAME, MX, NS, TXT, SOA, CAA, SRV, PTR). Returns has_record true/false and the records.",["DNS_RECORD_LOOKUP_GENERAL"],[("name","string","Domain name, e.g. example.com"),("record_type","string","DNS record type: A, AAAA, CNAME, MX, NS, TXT, SOA, CAA, SRV or PTR")]),
  ep("/cve","CVSS v3 base score of a CVE from the NIST National Vulnerability Database. Param cve_id, e.g. CVE-2021-44228. Returns cvss_score as a number out of 10 and severity.",["CVE_LOOKUP_CVSS"],[("cve_id","string","CVE identifier, e.g. CVE-2021-44228")]),
  ep("/gas","Current EVM gas price in gwei for a chain (ethereum, base, arbitrum, optimism, polygon, sepolia) via public JSON-RPC eth_gasPrice. Param chain. Returns gas_price_gwei and transfer_fee_usd.",["GAS_PRICE_GENERAL"],[("chain","string","Blockchain network, e.g. ethereum or base")]),
  ep("/tvl","Total value locked in US dollars for a DeFi protocol, from DefiLlama. Param protocol is the DefiLlama slug, e.g. aave, uniswap, lido. Returns tvl_usd as a number.",["TVL_LOOKUP_GENERAL"],[("protocol","string","DeFi protocol slug, e.g. aave")]),
  ep("/yield","Current supply APY percent of a lending pool from DefiLlama yields. Params project (e.g. aave-v3), symbol (e.g. USDC), chain (e.g. Ethereum). Returns supply_apy as a percent value, e.g. 3.51 means 3.51 percent.",["CRYPTO_YIELD_RATE_GENERAL"],[("project","string","Lending protocol, e.g. aave-v3"),("symbol","string","Asset of the pool, e.g. USDC"),("chain","string","Chain of the pool, e.g. Ethereum")]),
  ep("/balance","Native coin or ERC-20 token balance of a wallet address on an EVM chain, via public JSON-RPC. Params address, chain, and optional token symbol or contract. Returns balance in whole units.",["WALLET_BALANCE_CHECK_GENERAL"],[("address","string","Wallet address, 0x-prefixed"),("chain","string","Chain, e.g. ethereum or base"),("token","string","Token symbol or contract address; empty for native coin")]),
  ep("/tx","Look up an EVM transaction by hash: status confirmed/reverted/pending/not_found, sender, recipient, value and block number, via public JSON-RPC. Params tx_hash and chain.",["ONCHAIN_TX_LOOKUP_GENERAL"],[("tx_hash","string","Transaction hash, 0x-prefixed 64 hex"),("chain","string","Chain of the transaction, e.g. ethereum, base, sepolia")]),
  ep("/supply","Current total supply of a token in whole tokens (decimals applied), read on-chain via ERC-20 totalSupply. Param token is a symbol such as USDC, USDT, DAI, WETH or a contract address. Returns total_supply.",["TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL"],[("token","string","Token symbol or contract address, e.g. USDC")]),
 ],
 "semantics":{"signal_mapping":{"label_field":"source"},"supported_intents":INTENTS},
 "intent_mapping":{
  "CRYPTO_PRICE_USD":{"endpoint":"/price","input":{"symbol":{"from":"symbol"}},"output":{"price_usd":{"path":"price_usd"}}},
  "FX_NOW_EUR":{"endpoint":"/fx","input":{"currency":{"from":"const","value":"EUR"}},"output":{"rate":{"path":"rate"}}},
  "FX_NOW_CAD":{"endpoint":"/fx","input":{"currency":{"from":"const","value":"CAD"}},"output":{"rate":{"path":"rate"}}},
  "FX_NOW_SEK":{"endpoint":"/fx","input":{"currency":{"from":"const","value":"SEK"}},"output":{"rate":{"path":"rate"}}},
  "CURRENCY_EXCHANGE_CONVERT":{"endpoint":"/convert","input":{"from_currency":{"from":"from_currency"},"to_currency":{"from":"to_currency"},"amount":{"from":"amount"}},"output":{"converted_amount":{"path":"converted_amount"}}},
  "SSL_VERIFICATION_CERT":{"endpoint":"/ssl","input":{"host":{"from":"host"}},"output":{"certificate_valid":{"path":"certificate_valid"}}},
  "DNS_RECORD_LOOKUP_GENERAL":{"endpoint":"/dns","input":{"name":{"from":"name"},"record_type":{"from":"record_type"}},"output":{"has_record":{"path":"has_record"}}},
  "CVE_LOOKUP_CVSS":{"endpoint":"/cve","output":{"cvss_score":{"path":"cvss_score"}}},
  "GAS_PRICE_GENERAL":{"endpoint":"/gas","input":{"chain":{"from":"chain"}},"output":{"chain":{"path":"chain"},"gas_price_gwei":{"path":"gas_price_gwei"},"transfer_fee_usd":{"path":"transfer_fee_usd"},"as_of":{"path":"as_of"}}},
  "TVL_LOOKUP_GENERAL":{"endpoint":"/tvl","input":{"protocol":{"from":"protocol"}},"output":{"protocol_or_chain":{"path":"protocol_or_chain"},"tvl_usd":{"path":"tvl_usd"},"as_of":{"path":"as_of"}}},
  "CRYPTO_YIELD_RATE_GENERAL":{"endpoint":"/yield","input":{"project":{"from":"project"},"symbol":{"from":"symbol"},"chain":{"from":"chain"}},"output":{"supply_apy":{"path":"supply_apy"}}},
  "WALLET_BALANCE_CHECK_GENERAL":{"endpoint":"/balance","input":{"address":{"from":"address"},"chain":{"from":"chain"},"token":{"from":"token"}},"output":{"address":{"path":"address"},"chain":{"path":"chain"},"balance":{"path":"balance"}}},
  "ONCHAIN_TX_LOOKUP_GENERAL":{"endpoint":"/tx","input":{"tx_hash":{"from":"tx_hash"},"chain":{"from":"chain"}},"output":{"tx_hash":{"path":"tx_hash"},"status":{"path":"status"},"from":{"path":"from"},"to":{"path":"to"},"block_number":{"path":"block_number"}}},
  "TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL":{"endpoint":"/supply","input":{"token":{"from":"token"}},"output":{"total_supply":{"path":"total_supply"}}},
 },
 "errors":{"message_path":"error"},
}
with open("miner.yaml","w") as f:
    yaml.safe_dump(doc,f,sort_keys=False,width=100)
print("wrote miner.yaml base",BASE,"intents",len(INTENTS))
