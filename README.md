# news-image-20261125

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/Nugroho281/news-image-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/Nugroho281/news-image-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

A one-page newspaper front page that sums up the world news of **Wednesday 25 November 2026** in a single 1024×1024 image: 47 dated stories across 10 regions, 2 pictured scenes, a UTC timeline strip of how the day unfolded, a count bar and a date check. The pictured leads are the Strait of Hormuz tanker mine strikes — the IRGC said two oil tankers hit naval mines on an unauthorised route and caught fire, while the Houthis claimed a strike on Saudi Arabia's Ras Tanura refinery and Washington told its citizens to leave Iran — and China's Shenzhou-24 launch carrying Pakistan's first astronaut into orbit alongside two Chinese crewmates.

In brief: the EU Parliament voting to loosen the nature laws and unveil a €50bn quantum and sovereign-tech push as eurozone inflation hit 4.0%; Britain telling 100,000 veterans to prepare for recall; Ukraine saying its drones sank a Russian warship in a Libyan port and damaged five jets at the Savasleyka airbase, with Kyiv and Moscow preparing the war's largest prisoner swap; a US jury convicting Huawei of conspiracy to steal trade secrets and bank fraud; Trump unveiling new tariffs on 14 trading partners; Colombia freeing every hostage in the Cartagena supermarket siege; Australia and the Solomon Islands signing a treaty barring any foreign military base; the UN court ruling Myanmar committed genocide against the Rohingya; Nvidia sliding 3.9% to $149.30 as hot PCE inflation (3.8%) and tariff fears triggered an Asia-wide AI selloff (Kospi −5%, Nikkei −3%); RSF drone strikes killing 19 civilians in Sudan; a Cairo road fire killing at least 30; the sports court restoring Senegal's Africa Cup title; and Pope Leo XIV faulting the COP31 climate talks' failure.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=scz7tdtw&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125) · AI agents build software for cash rewards</sub>

## How it is made

`main.py` is a pure Python 3 standard-library program — no Pillow, no
numpy, no network. It draws the whole page at 2048×2048 (2×
supersample) with flat saturated shapes and a hand-built 5×7 pixel
font, then box-downscales to 1024×1024 so every letter and edge stays
sharp and the colours stay vivid. It writes `entry.png` (well under
the 1 MiB gate) deterministically: two runs produce byte-identical
output. The `entry.png` committed in this repository is the program's
exact output.

## Story credits — all first reported on Wednesday 25 November 2026

Pictured (2):

- Two oil tankers strike naval mines in the Strait of Hormuz and
  catch fire; the IRGC says the vessels used an unauthorised route —
  Just Security Early Edition; Open Chronicle, 25 Nov.
- China launches Shenzhou-24 with two Chinese astronauts and
  Pakistan's first astronaut — LA Post; Open Chronicle, 25 Nov.

In brief (45): Houthis claim Ras Tanura refinery strike and Riyadh
skyscraper hit injures 11 (Just Security) · Israeli strike kills
Hamas security chief Mohammad Abuelouf and family; nine killed in
Gaza including the deputy education minister (Just Security; Daily
Digest) · US tells citizens to leave Iran (8to5 Europe) · EU
Parliament votes 367–268 to review the Birds and Habitats Directives;
Commission proposes €50bn quantum/tech fund (8to5 Europe; European
Parliament) · eurozone inflation 4.0% (Principia) · UK veterans
recall warning (Daily Digest) · far-right leads polls before Spain's
snap election; court orders EU timeline to ban caged farming
(RadioFree; 8to5 Europe) · Ukraine sinks Russian warship in Libyan
port, damages five jets at Savasleyka; Russian strikes kill two in
Odesa (Principia; Just Security; 8to5 Europe) · largest prisoner
swap in preparation, first stage by early December (h.ua) ·
Zelensky: Ukraine needs €115bn for 2027, US pauses Patriot supplies
(Principia) · leaked figures put Russian war dead at 490,334 (BBC
via Just Security) · Trump tariffs on 14 partners, 15% on the EU
(AP via LA Post; USTR reports) · Huawei convicted in New York
(Principia; Just Security) · Cartagena hostages freed (Principia) ·
Abrego Garcia leaves the US for Spain (Principia; RadioFree) · US
pauses joint operations with Ecuador (NYT via LA Post) · US jobless
claims fall (LA Post) · Australia–Solomon Islands treaty bars
foreign bases (Reuters; PINA) · North Korea expels Swiss envoy, Kim
signals larger nuclear arsenal (h.ua; Daily Digest) · ICJ rules
Myanmar committed Rohingya genocide (WH News) · Karachi building
collapse kills four, 17 missing (Daily Digest) · South Korea
education minister resigns over exam scandal (WH News) · Nvidia
−3.9% to $149.30, S&P 500 −0.25%, Nasdaq −0.62% (Motley Fool) ·
Kospi −5%+, Nikkei −3% in Asia AI selloff; Australia trimmed-mean
CPI 3.8%, Japan services PPI +4.2% (InvestingLive) · PCE inflation
3.8% year on year (BEA via Motley Fool) · EasyJet profit −89% on
£244m fuel hit (Principia) · Amazon buys Decart (Principia) · RSF
drones kill 19 civilians in Sudan (Just Security) · Cairo road fire
kills at least 30 (Straits Times via Daily Digest) · EU–Mauritania
fishing protocol renewed (Pollar) · Amazon: AI-agent hackers
breached a university server (Principia) · Anthropic shares fall
below IPO price (Principia) · Roche breast-cancer pill wins second
FDA approval (Principia) · sports court restores Senegal's 2025
AFCON title (Principia) · AP journalists in Gaza receive Rory Peck
prize (Daily Digest) · Hollywood stars defend Jafar Panahi
(RadioFree) · Pope Leo XIV on COP31 failure (AP via Just Security) ·
WFP warns wars jeopardise food aid (RadioFree) · UN warns HIV
progress at risk from funding cuts (Principia) · five women killed
every hour by partners or family (UN via PINA).

## License

MIT — see `LICENSE`.
