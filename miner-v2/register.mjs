// Register zaf-intel-v2 on Ethereum Sepolia. Needs ~0.005 Sepolia ETH gas.
// Bond: 14 intents = 1 + 8*0.10 + 5*0.07 = 2.15 test USDC (mintable by anyone).
import { createPublicClient, createWalletClient, http, parseAbi, keccak256 } from 'viem';
import { sepolia } from 'viem/chains';
import { privateKeyToAccount } from 'viem/accounts';
import fs from 'node:fs'; import crypto from 'node:crypto';

const DIAMOND='0x72a70e949362670Bf8bceAd24eFC5b8f950aa08b';
const USDC='0xcc194e1a843B658526D0D5C431f670028582Ae17';
const YAML_URL='https://raw.githubusercontent.com/faisalnugroho/zaf-intel/main/miner-v2/miner.yaml';
const INTENTS=["CRYPTO_PRICE_USD","FX_NOW_EUR","FX_NOW_CAD","FX_NOW_SEK","CURRENCY_EXCHANGE_CONVERT","SSL_VERIFICATION_CERT","DNS_RECORD_LOOKUP_GENERAL","CVE_LOOKUP_CVSS","GAS_PRICE_GENERAL","TVL_LOOKUP_GENERAL","CRYPTO_YIELD_RATE_GENERAL","WALLET_BALANCE_CHECK_GENERAL","ONCHAIN_TX_LOOKUP_GENERAL","TOKEN_TOTAL_SUPPLY_VERIFY_GENERAL"];
const w=JSON.parse(fs.readFileSync(new URL('./.wallet.json',import.meta.url),'utf8'));
const account=privateKeyToAccount(w.privateKey);
const rpc='https://sepolia.drpc.org';
const pub=createPublicClient({chain:sepolia,transport:http(rpc)});
const wal=createWalletClient({account,chain:sepolia,transport:http(rpc)});
const yamlBytes=fs.readFileSync(new URL('./miner.yaml',import.meta.url));
const yamlHash='0x'+crypto.createHash('sha256').update(yamlBytes).digest('hex');
console.log('miner wallet',account.address,'yamlHash',yamlHash);
const bal=await pub.getBalance({address:account.address});
console.log('ETH balance',Number(bal)/1e18);
if(bal===0n){ console.error('BLOCKED: no Sepolia ETH for gas. Fund',account.address); process.exit(2); }
const erc20=parseAbi(['function mint(address,uint256)','function approve(address,uint256) returns (bool)','function balanceOf(address) view returns (uint256)']);
const diamond=parseAbi(['function registerMiner(string,bytes32,address,uint256,string[]) returns (uint256)','function quoteMinerBond(uint256) view returns (uint256,uint256)','event MinerRegistered(uint256 indexed registrationId,address indexed miner,string yamlUrl,bytes32 yamlHash,address feeAddress,uint256 minPriceUsdc,string[] supportedIntents)']);
let usdc=await pub.readContract({address:USDC,abi:erc20,functionName:'balanceOf',args:[account.address]});
console.log('test USDC',Number(usdc)/1e6);
if(usdc<5000000n){ let h=await wal.writeContract({address:USDC,abi:erc20,functionName:'mint',args:[account.address,10000000n]});
  console.log('mint tx',h); await pub.waitForTransactionReceipt({hash:h}); }
let h=await wal.writeContract({address:USDC,abi:erc20,functionName:'approve',args:[DIAMOND,5000000n]});
console.log('approve tx',h); await pub.waitForTransactionReceipt({hash:h});
const sim=await pub.simulateContract({account,address:DIAMOND,abi:diamond,functionName:'registerMiner',args:[YAML_URL,yamlHash,account.address,10000n,INTENTS]});
console.log('dry-run registrationId',sim.result.toString());
h=await wal.writeContract(sim.request);
console.log('register tx',h);
const rc=await pub.waitForTransactionReceipt({hash:h});
console.log('block',rc.blockNumber.toString(),'status',rc.status);
fs.writeFileSync(new URL('./registration.json',import.meta.url),JSON.stringify({registrationId:sim.result.toString(),tx:h,block:rc.blockNumber.toString(),yamlUrl:YAML_URL,yamlHash,slug:'zaf-intel-v2',intents:INTENTS,feeAddress:account.address},null,2));
console.log('saved registration.json; check https://devnode.telegraphprotocol.com/api/miners/'+sim.result);
