#!/usr/bin/env python3
"""zaf-intel-v2 Telegraph miner. Stdlib only, free public APIs."""
import json, ssl, socket, subprocess, urllib.request, urllib.parse, datetime, os, time, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8921"))
RPC = {
 "ethereum": "https://ethereum-rpc.publicnode.com",
 "base": "https://base-rpc.publicnode.com",
 "arbitrum": "https://arbitrum-one-rpc.publicnode.com",
 "optimism": "https://optimism-rpc.publicnode.com",
 "polygon": "https://polygon-bor-rpc.publicnode.com",
 "sepolia": "https://sepolia.drpc.org",
 "bsc": "https://bsc-rpc.publicnode.com",
 "avalanche": "https://avalanche-c-chain-rpc.publicnode.com",
}
CHAIN_ALIAS={"eth":"ethereum","mainnet":"ethereum","ethereum mainnet":"ethereum","arb":"arbitrum","arbitrum one":"arbitrum","op":"optimism","matic":"polygon","bnb":"bsc","binance":"bsc","bnb chain":"bsc","avax":"avalanche","base mainnet":"base","1":"ethereum","8453":"base","42161":"arbitrum","10":"optimism","137":"polygon","11155111":"sepolia","56":"bsc","43114":"avalanche","eth mainnet":"ethereum","polygon pos":"polygon","avalanche c-chain":"avalanche"}
def norm_chain(c):
    c=(c or "ethereum").lower().strip(); return CHAIN_ALIAS.get(c,c)
NATIVE={"ethereum":"ETH","base":"ETH","arbitrum":"ETH","optimism":"ETH","polygon":"MATIC","sepolia":"ETH","bsc":"BNB","avalanche":"AVAX"}
CHAIN_TOKENS={
 ("arbitrum","USDC"):("0xaf88d065e77c8cC2239327C5EDb3A432268e5831",6),
 ("base","USDC"):("0x833589fCD6eDb6E08f4c7C295285B039A2eF3867",6),
 ("polygon","USDC"):("0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359",6),
 ("optimism","USDC"):("0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85",6),
 ("arbitrum","USDT"):("0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",6),
 ("polygon","USDT"):("0xc2132D05D31c914a87C6611C10748AEb04B58e8F",6),
}
TOKENS = {  # symbol -> (chain, address, decimals)
 "USDC": ("ethereum","0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",6),
 "USDT": ("ethereum","0xdAC17F958D2ee523a2206206994597C13D831ec7",6),
 "DAI": ("ethereum","0x6B175474E89094C44Da98b954EedeAC495271d0F",18),
 "WETH": ("ethereum","0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",18),
 "WBTC": ("ethereum","0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",8),
 "LINK": ("ethereum","0x514910771AF9Ca656af840dff83E8264EcF986CA",18),
 "UNI": ("ethereum","0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984",18),
 "AAVE": ("ethereum","0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9",18),
}
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def curl_fetch(url, headers=None, data=None, timeout=6):
    # Upstream fetches go through curl: this VM's egress proxy does not
    # answer Python urllib CONNECTs from a systemd service, but curl works.
    cmd = ["curl","-s","-m",str(timeout),"-A","zaf-intel-v2/1.0","-w","\n%{http_code}"]
    for k,v in (headers or {}).items(): cmd += ["-H", f"{k}: {v}"]
    if data is not None: cmd += ["-H","Content-Type: application/json","--data-binary", data.decode()]
    cmd.append(url)
    try:
        out = subprocess.run(cmd, capture_output=True, timeout=timeout+5)
    except FileNotFoundError:
        # No curl binary (e.g. Render image): fall back to urllib, which
        # works fine outside this VM's egress proxy.
        req = urllib.request.Request(url, data=data, headers={"User-Agent":"zaf-intel-v2/1.0", **(headers or {})})
        if data is not None: req.add_header("Content-Type","application/json")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
    body, _, code = out.stdout.rpartition(b"\n")
    if out.returncode != 0:
        raise RuntimeError(f"curl exit {out.returncode}: {out.stderr.decode(errors='replace')[:200]}")
    return int(code or 0), body
def get(url, headers=None, timeout=6):
    _, body = curl_fetch(url, headers, timeout=timeout)
    return json.loads(body)
def rpc(chain, method, params):
    url = RPC.get(norm_chain(chain), RPC["ethereum"])
    last = None
    for _ in range(2):
        try:
            _, body = curl_fetch(url, data=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode(), timeout=6)
            d = json.loads(body)
            if "error" in d: raise ValueError(str(d["error"]))
            return d["result"]
        except Exception as e:
            last = e
    raise last
def price(sym):
    sym = sym.upper().strip()
    return cached("price:"+sym,30,lambda: _price_live(sym))
def _price_live(sym):
    sym=sym.split("/")[0].split("-")[0].strip().upper()
    sym={"BITCOIN":"BTC","ETHEREUM":"ETH","SOLANA":"SOL","DOGECOIN":"DOGE","CARDANO":"ADA","CHAINLINK":"LINK","POLKADOT":"DOT","LITECOIN":"LTC","RIPPLE":"XRP"}.get(sym,sym)
    try:
        d = get(f"https://api.coinbase.com/v2/prices/{sym}-USD/spot")
        return float(d["data"]["amount"]), "coinbase"
    except Exception:
        ids={"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","BNB":"binancecoin","XRP":"ripple","DOGE":"dogecoin","ADA":"cardano","LINK":"chainlink","AVAX":"avalanche-2","MATIC":"matic-network","DOT":"polkadot","LTC":"litecoin","UNI":"uniswap","AAVE":"aave","USDC":"usd-coin","USDT":"tether"}
        cid = ids.get(sym, sym.lower())
        d = get(f"https://api.coingecko.com/api/v3/simple/price?ids={cid}&vs_currencies=usd")
        return float(d[cid]["usd"]), "coingecko"
_cache={}
def cached(key, ttl, fn):
    now_t=time.time(); hit=_cache.get(key)
    if hit and now_t-hit[0]<ttl: return hit[1]
    try:
        v=fn(); _cache[key]=(now_t,v); return v
    except Exception:
        if hit: return hit[1]
        raise
def fx_rates():
    return cached("fx",600,lambda: get("https://api.frankfurter.dev/v1/latest?base=USD")["rates"])
def yield_pools():
    return cached("pools",900,lambda: get("https://yields.llama.fi/pools",timeout=25)["data"])
def _warm():
    for fn in (yield_pools, fx_rates, lambda: cached("llama-chains",900,lambda: get("https://api.llama.fi/v2/chains",timeout=6))):
        try: fn()
        except Exception: pass
threading.Thread(target=_warm,daemon=True).start()

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = {k:v[0] for k,v in urllib.parse.parse_qs(u.query).items()}
        p = u.path.rstrip("/") or "/"
        try:
            if p in ("/","/health"):
                return self.send_json(200, {"status":"ok","miner":"zaf-intel-v2","as_of":now()})
            if p == "/miner.yaml":
                with open(os.path.join(os.path.dirname(__file__),"miner.yaml"),"rb") as f: b=f.read()
                self.send_response(200); self.send_header("Content-Type","text/yaml")
                self.send_header("Content-Length",str(len(b))); self.end_headers(); return self.wfile.write(b)
            if p == "/price":
                sym = q.get("symbol") or q.get("asset") or "BTC"
                v,src = price(sym)
                return self.send_json(200, {"symbol":sym.upper(),"price_usd":v,"source":src,"as_of":now()})
            if p == "/fx":
                cur = (q.get("currency") or q.get("quote") or "EUR").upper()
                rates = fx_rates()
                if cur == "USD": rate = 1.0
                elif cur in rates: rate = rates[cur]
                else: return self.send_json(404, {"error":f"unknown currency {cur}"})
                return self.send_json(200, {"pair":f"USD/{cur}","currency":cur,"rate":rate,"source":"frankfurter.dev (ECB)","as_of":now()})
            if p == "/convert":
                frm=(q.get("from_currency") or q.get("from") or "USD").upper()
                to=(q.get("to_currency") or q.get("to") or "EUR").upper()
                amt=float(q.get("amount") or 100)
                rates=fx_rates(); rates["USD"]=1.0
                if frm not in rates or to not in rates: return self.send_json(404,{"error":"unknown currency"})
                conv = amt/rates[frm]*rates[to]
                return self.send_json(200, {"from_currency":frm,"to_currency":to,"amount":amt,"converted_amount":conv,"rate":rates[to]/rates[frm],"source":"frankfurter.dev (ECB)","as_of":now()})
            if p == "/ssl":
                host=(q.get("host") or q.get("hostname") or q.get("domain") or "example.com").strip()
                host=host.replace("https://","").replace("http://","").split("/")[0].split(":")[0]
                valid=False; detail=""
                try:
                    code,_ = curl_fetch(f"https://{host}/", headers={"Range":"bytes=0-0"}, timeout=4)
                    valid=True; detail=f"HTTPS {code} with verified certificate"
                except Exception as e:
                    detail=str(e)[:200]
                return self.send_json(200, {"host":host,"certificate_valid":valid,"valid":valid,"detail":detail,"as_of":now()})
            if p == "/dns":
                name=q.get("name") or q.get("domain") or q.get("host") or "example.com"
                rtype=(q.get("record_type") or q.get("type") or "A").upper()
                d=get(f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(name)}&type={rtype}",
                      {"Accept":"application/dns-json"})
                ans=d.get("Answer") or []
                raw=[a.get("data") for a in ans]
                clean=[]
                for r in raw:
                    v=str(r).strip().strip('"').rstrip(".")
                    if rtype=="MX" and " " in v: v=v.split(None,1)[1].rstrip(".")
                    clean.append(v)
                return self.send_json(200, {"name":name,"domain":name,"record_type":rtype,"type":rtype,
                    "has_record":len(ans)>0,"exists":len(ans)>0,"count":len(clean),
                    "records":clean,"values":clean,"answers":clean,"record":clean[0] if clean else None,
                    "value":clean[0] if clean else None,"answer":clean[0] if clean else None,
                    "raw_records":raw,"source":"cloudflare-dns.com DoH","as_of":now()})
            if p == "/cve":
                cid=(q.get("cve_id") or q.get("cve") or q.get("id") or "").upper()
                if not cid: return self.send_json(400,{"error":"cve_id required, e.g. CVE-2021-44228"})
                d=get(f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={cid}",timeout=8)
                vulns=d.get("vulnerabilities") or []
                if not vulns: return self.send_json(404,{"error":f"{cid} not found in NVD"})
                metrics=vulns[0]["cve"].get("metrics",{})
                score=None; severity=None; version=None
                for key in ("cvssMetricV31","cvssMetricV30","cvssMetricV2"):
                    arr=metrics.get(key) or []
                    prim=[m for m in arr if m.get("type")=="Primary"] or arr
                    if prim:
                        cd=prim[0]["cvssData"]; score=float(cd["baseScore"]); severity=cd.get("baseSeverity"); version=cd.get("version"); break
                if score is None: return self.send_json(404,{"error":f"no CVSS score for {cid}"})
                return self.send_json(200, {"cve_id":cid,"cvss_score":score,"severity":severity,"cvss_version":version,"source":"NVD","as_of":now()})
            if p == "/gas":
                chain=norm_chain(q.get("chain"))
                wei=cached("gas:"+chain,15,lambda: int(rpc(chain,"eth_gasPrice",[]),16)); gwei=wei/1e9
                native=NATIVE.get(chain,"ETH")
                try: np,_=price(native)
                except Exception: np=0
                return self.send_json(200, {"chain":chain,"gas_price_gwei":gwei,"transfer_fee_usd":21000*wei/1e18*np,"as_of":now()})
            if p == "/tvl":
                proto=(q.get("protocol") or q.get("name") or q.get("chain") or "aave").lower().strip()
                slug=proto.replace(" ","-").replace("_","-")
                slug={"aave-v3":"aave","uniswap-v3":"uniswap","uniswap-v2":"uniswap","lido-dao":"lido",
                 "curve":"curve-dex","curve-finance":"curve-dex","morpho":"morpho-blue","convex":"convex-finance",
                 "yearn":"yearn-finance","frax":"frax-finance","kamino":"kamino-lend","marinade":"marinade-liquid-staking",
                 "maker":"makerdao","sky":"sky-lending","compound-v3":"compound-v3","venus":"venus-core-pool",
                 "trader-joe":"trader-joe-dex","compound":"compound-v3","pancakeswap":"pancakeswap-amm","sushiswap":"sushi","balancer":"balancer-v2","gmx":"gmx-v2-perps","pendle":"pendle-v2","ether-fi":"ether.fi-stake","ethena":"ethena-usde","sky":"sky-lending","spark":"spark-lending","morpho-blue":"morpho-blue","aave-v2":"aave","uniswap-v4":"uniswap"}.get(slug,slug)
                def fetch_tvl():
                    cands=[slug]
                    for suf in ("-v3","-v2","-v4","-dex","-finance","-protocol","-lending"):
                        if slug.endswith(suf): cands.append(slug[:-len(suf)])
                    cands += [slug+"-v3",slug+"-v2",slug+"-dex"]
                    for cand in dict.fromkeys(cands):
                        try:
                            return float(curl_fetch(f"https://api.llama.fi/tvl/{cand}", timeout=5)[1].decode())
                        except Exception:
                            continue
                    try:
                        d=get(f"https://api.llama.fi/protocol/{slug}",timeout=5)
                        v=d.get("tvl")
                        if isinstance(v,(int,float)): return float(v)
                        if isinstance(v,list) and v: return float(v[-1].get("totalLiquidityUSD"))
                    except Exception:
                        pass
                    chains=cached("llama-chains",900,lambda: get("https://api.llama.fi/v2/chains",timeout=6))
                    for c in chains:
                        if c.get("name","").lower().replace(" ","-")==slug: return float(c.get("tvl") or 0)
                    raise ValueError("protocol or chain not found: "+slug)
                tvl=cached("tvl:"+slug,300,fetch_tvl)
                return self.send_json(200, {"protocol_or_chain":slug,"protocol":slug,"chain":slug,"name":slug,
                    "tvl_usd":tvl,"tvl":tvl,"value_usd":tvl,"source":"DefiLlama","as_of":now()})
            if p == "/yield":
                project=(q.get("project") or "aave-v3").lower().strip().replace(" ","-")
                project={"aave":"aave-v3","compound":"compound-v3","morpho":"morpho-blue","spark":"spark","lido":"lido","eigenlayer":"eigenlayer"}.get(project,project)
                sym=(q.get("symbol") or "USDC").upper().strip(); chain=(q.get("chain") or "Ethereum").strip()
                data=yield_pools()
                def match(x,relax=0):
                    if x.get("project")!=project: return False
                    xs=x.get("symbol","").upper()
                    alts={sym,{"ETH":"WETH","WETH":"ETH","BTC":"WBTC","WBTC":"BTC"}.get(sym,sym)}
                    if relax<2 and xs not in alts: return False
                    if relax>=2 and not any(a in xs for a in alts): return False
                    if relax<1 and x.get("chain","").lower()!=chain.lower(): return False
                    return True
                pools=[]
                for relax in (0,1,2):
                    pools=[x for x in data if match(x,relax) and x.get("apyBase") is not None]
                    if pools: break
                if not pools: return self.send_json(404,{"error":"pool not found"})
                best=max(pools,key=lambda x:x.get("tvlUsd") or 0)
                return self.send_json(200, {"project":best.get("project"),"symbol":best.get("symbol"),"chain":best.get("chain"),
                    "supply_apy":round(float(best["apyBase"]),4),"apy_percent":round(float(best["apyBase"]),4),
                    "apy_total":best.get("apy"),"tvl_usd":best.get("tvlUsd"),"source":"DefiLlama yields","as_of":now()})
            if p == "/balance":
                addr=(q.get("address") or "").strip(); chain=norm_chain(q.get("chain")); token=(q.get("token") or "").strip()
                if not addr: return self.send_json(400,{"error":"address required"})
                sym=token.split()[0].upper().strip(".,") if token else ""
                if chain=="solana" or (not addr.startswith("0x") and sym in ("SOL","USDC","USDT") and chain in ("solana","ethereum")):
                    if sym in ("USDC","USDT"):
                        mint={"USDC":"EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v","USDT":"Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"}[sym]
                        def sol_tok():
                            _,b=curl_fetch("https://api.mainnet-beta.solana.com",data=json.dumps({"jsonrpc":"2.0","id":1,"method":"getTokenAccountsByOwner","params":[addr,{"mint":mint},{"encoding":"jsonParsed"}]}).encode(),timeout=6)
                            accs=json.loads(b)["result"]["value"]
                            return sum(float(a["account"]["data"]["parsed"]["info"]["tokenAmount"]["uiAmount"] or 0) for a in accs)
                        bal=cached(f"bal:solana:{addr}:{sym}",15,sol_tok)
                    else:
                        def sol_nat():
                            _,b=curl_fetch("https://api.mainnet-beta.solana.com",data=json.dumps({"jsonrpc":"2.0","id":1,"method":"getBalance","params":[addr]}).encode(),timeout=6)
                            return json.loads(b)["result"]["value"]/1e9
                        bal=cached(f"bal:solana:{addr}:native",15,sol_nat); sym=sym or "SOL"
                    return self.send_json(200, {"address":addr,"chain":"solana","token":sym,"balance":bal,"as_of":now()})
                if chain=="bitcoin" or sym=="BTC":
                    d=get(f"https://blockstream.info/api/address/{addr}",timeout=6)["chain_stats"]
                    bal=(d["funded_txo_sum"]-d["spent_txo_sum"])/1e8
                    return self.send_json(200, {"address":addr,"chain":"bitcoin","token":"BTC","balance":bal,"as_of":now()})
                if addr.endswith(".eth"):
                    try: addr=get(f"https://api.ensideas.com/ens/resolve/{addr}",timeout=4)["address"]
                    except Exception: return self.send_json(404,{"error":"ENS name not resolved"})
                if not token or sym in (NATIVE.get(chain,"ETH"),"ETH","MATIC","POL","BNB","AVAX","NATIVE"):
                    bal=cached(f"bal:{chain}:{addr.lower()}:native",15,lambda: int(rpc(chain,"eth_getBalance",[addr,"latest"]),16)/1e18)
                    return self.send_json(200, {"address":addr,"chain":chain,"token":sym or NATIVE.get(chain,"ETH"),"balance":bal,"as_of":now()})
                if (chain,sym) in CHAIN_TOKENS: taddr,dec=CHAIN_TOKENS[(chain,sym)]
                elif token.startswith("0x") and len(token.split()[0])==42:
                    taddr=token.split()[0]
                    def _dec(taddr=taddr,chain=chain):
                        r=rpc(chain,"eth_call",[{"to":taddr,"data":"0x313ce567"},"latest"])
                        return int(r,16) if r and r!="0x" else 18
                    dec=cached(f"dec:{chain}:{taddr.lower()}",86400,_dec)
                elif sym in TOKENS and chain=="ethereum": _,taddr,dec=TOKENS[sym]
                else: return self.send_json(404,{"error":"token not tracked on this chain"})
                data="0x70a08231"+addr.lower().replace("0x","").rjust(64,"0")
                def _bal(taddr=taddr,dec=dec,chain=chain,addr=addr,data=data):
                    r=rpc(chain,"eth_call",[{"to":taddr,"data":data},"latest"])
                    return (int(r,16) if r and r!="0x" else 0)/10**dec
                bal=cached(f"bal:{chain}:{addr.lower()}:{taddr.lower()}",15,_bal)
                return self.send_json(200, {"address":addr,"chain":chain,"token":sym,"balance":bal,"as_of":now()})
            if p == "/tx":
                txh=(q.get("tx_hash") or q.get("hash") or "").strip(); chain=norm_chain(q.get("chain"))
                if txh and not txh.startswith("0x"): txh="0x"+txh
                if not txh: return self.send_json(400,{"error":"tx_hash required"})
                tx=rpc(chain,"eth_getTransactionByHash",[txh])
                if not tx: return self.send_json(200,{"tx_hash":txh,"chain":chain,"status":"not_found","as_of":now()})
                rc=rpc(chain,"eth_getTransactionReceipt",[txh])
                status="pending" if not rc else ("confirmed" if int(rc.get("status","0x1"),16)==1 else "reverted")
                return self.send_json(200, {"tx_hash":txh,"chain":chain,"status":status,
                    "from":tx.get("from"),"to":tx.get("to"),
                    "value_wei":str(int(tx.get("value","0x0"),16)),
                    "block_number":int(tx["blockNumber"],16) if tx.get("blockNumber") else None,"as_of":now()})
            if p == "/supply":
                token=(q.get("token") or q.get("symbol") or "USDC").strip()
                word=token.split()[0].upper().strip(".,")
                CG={"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","XRP":"ripple","ADA":"cardano","DOGE":"dogecoin",
                 "DOT":"polkadot","LTC":"litecoin","BCH":"bitcoin-cash","NEAR":"near","APT":"aptos","SUI":"sui",
                 "INJ":"injective-protocol","SEI":"sei-network","TIA":"celestia","FIL":"filecoin","ICP":"internet-computer",
                 "ETC":"ethereum-classic","XLM":"stellar","HBAR":"hedera-hashgraph","VET":"vechain","ALGO":"algorand",
                 "ATOM":"cosmos","FTM":"fantom","SAND":"the-sandbox","MANA":"decentraland","AXS":"axie-infinity",
                 "GRT":"the-graph","SNX":"havven","CRV":"curve-dao-token","MKR":"maker","COMP":"compound-governance-token",
                 "SUSHI":"sushi","YFI":"yearn-finance","LDO":"lido-dao","RPL":"rocket-pool","ENS":"ethereum-name-service",
                 "DYDX":"dydx-chain","GMX":"gmx","PENDLE":"pendle","ENA":"ethena","ETHFI":"ether-fi","WLD":"worldcoin-wld",
                 "JUP":"jupiter-exchange-solana","PYTH":"pyth-network","ONDO":"ondo-finance","FET":"fetch-ai",
                 "RENDER":"render-token","RNDR":"render-token","IMX":"immutable-x","STX":"blockstack","KAS":"kaspa",
                 "TAO":"bittensor","BNB":"binancecoin","TRX":"tron","SHIB":"shiba-inu","PEPE":"pepe","ARB":"arbitrum",
                 "OP":"optimism","MATIC":"matic-network","POL":"polygon-ecosystem-token","AVAX":"avalanche-2",
                 "LINK":"chainlink","UNI":"uniswap","AAVE":"aave","USDC":"usd-coin","USDT":"tether","DAI":"dai",
                 "WBTC":"wrapped-bitcoin","WETH":"weth","TON":"the-open-network","CRO":"crypto-com-chain",
                 "OKB":"okb","LEO":"leo-token","MNT":"mantle","CORE":"coredaoorg","GT":"gatechain-token"}
                if token.startswith("0x"):
                    chain=norm_chain(q.get("chain")); taddr=token.split()[0]
                    try: dec=int(rpc(chain,"eth_call",[{"to":taddr,"data":"0x313ce567"},"latest"]),16)
                    except Exception: dec=18
                    supply=cached("supply:"+chain+":"+taddr.lower(),60,lambda: int(rpc(chain,"eth_call",[{"to":taddr,"data":"0x18160ddd"},"latest"]),16)/10**dec)
                    return self.send_json(200, {"token":word,"chain":chain,"contract":taddr,"total_supply":supply,
                        "supply":supply,"circulating_supply":supply,"as_of":now()})
                if word in TOKENS and word not in ("USDC","USDT"):
                    chain,taddr,dec=TOKENS[word]
                    supply=cached("supply:"+taddr.lower(),60,lambda: int(rpc(chain,"eth_call",[{"to":taddr,"data":"0x18160ddd"},"latest"]),16)/10**dec)
                    return self.send_json(200, {"token":word,"chain":chain,"contract":taddr,"total_supply":supply,
                        "supply":supply,"circulating_supply":supply,"source":"on-chain totalSupply()","as_of":now()})
                NAMES={"BITCOIN":"BTC","ETHEREUM":"ETH","SOLANA":"SOL","USD":"USDC","TETHER":"USDT","RIPPLE":"XRP",
                 "CARDANO":"ADA","DOGECOIN":"DOGE","CHAINLINK":"LINK","UNISWAP":"UNI","POLKADOT":"DOT","LITECOIN":"LTC"}
                word=NAMES.get(word,word)
                cid=CG.get(word) or word.lower()
                PAP={"BTC":"btc-bitcoin","ETH":"eth-ethereum","SOL":"sol-solana","USDC":"usdc-usd-coin","USDT":"usdt-tether",
                 "XRP":"xrp-xrp","DOGE":"doge-dogecoin","ADA":"ada-cardano","LINK":"link-chainlink","UNI":"uni-uniswap",
                 "AAVE":"aave-aave","DAI":"dai-dai","SHIB":"shib-shiba-inu","PEPE":"pepe-pepe","ARB":"arb-arbitrum",
                 "OP":"op-optimism","MATIC":"matic-polygon","AVAX":"avax-avalanche","DOT":"dot-polkadot","LTC":"ltc-litecoin",
                 "NEAR":"near-near-protocol","APT":"apt-aptos","SUI":"sui-sui","BNB":"bnb-binance-coin","TRX":"trx-tron",
                 "TON":"ton-toncoin","WBTC":"wbtc-wrapped-bitcoin","WETH":"weth-weth","ATOM":"atom-cosmos","FIL":"fil-filecoin",
                 "ICP":"icp-internet-computer","ETC":"etc-ethereum-classic","XLM":"xlm-stellar","HBAR":"hbar-hedera-hashgraph",
                 "VET":"vet-vechain","ALGO":"algo-algorand","INJ":"inj-injective","SEI":"sei-sei","TIA":"tia-celestia",
                 "BCH":"bch-bitcoin-cash","GRT":"grt-the-graph","SNX":"snx-synthetix","CRV":"crv-curve-dao-token",
                 "MKR":"mkr-maker","COMP":"comp-compound","SUSHI":"sushi-sushiswap","YFI":"yfi-yearn-finance",
                 "LDO":"ldo-lido-dao","ENS":"ens-ethereum-name-service","DYDX":"dydx-dydx","GMX":"gmx-gmx",
                 "PENDLE":"pendle-pendle","ENA":"ena-ethena","WLD":"wld-worldcoin","JUP":"jup-jupiter","PYTH":"pyth-pyth-network",
                 "ONDO":"ondo-ondo","FET":"fet-fetch-ai","RENDER":"render-render","IMX":"imx-immutable","STX":"stx-stacks",
                 "KAS":"kas-kaspa","TAO":"tao-bittensor","SAND":"sand-the-sandbox","MANA":"mana-decentraland","AXS":"axs-axie-infinity"}
                def cg_supply():
                    pid=PAP.get(word)
                    if pid:
                        try:
                            d=get(f"https://api.coinpaprika.com/v1/tickers/{pid}",timeout=6)
                            if d.get("total_supply") or d.get("circulating_supply"):
                                return {"total":d.get("total_supply"),"circ":d.get("circulating_supply"),"max":d.get("max_supply")}
                        except Exception: pass
                    d=get(f"https://api.coingecko.com/api/v3/coins/{cid}?localization=false&tickers=false&community_data=false&developer_data=false",timeout=6)
                    m=d.get("market_data") or {}
                    return {"total":m.get("total_supply"),"circ":m.get("circulating_supply"),"max":m.get("max_supply")}
                r=cached("cgsupply:"+cid,900,cg_supply)
                total=r["total"] if r["total"] is not None else r["circ"]
                if total is None: return self.send_json(404,{"error":"unknown token"})
                return self.send_json(200, {"token":word,"chain":(q.get("chain") or "ethereum").lower(),
                    "total_supply":total,"supply":total,"circulating_supply":r["circ"] if r["circ"] is not None else total,"max_supply":r["max"],
                    "source":"CoinPaprika/CoinGecko","as_of":now()})
            return self.send_json(404, {"error":"unknown endpoint","path":p})
        except Exception as e:
            return self.send_json(502, {"error":str(e)[:300],"path":p,"as_of":now()})
    do_POST = do_GET

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0",PORT),H).serve_forever()
