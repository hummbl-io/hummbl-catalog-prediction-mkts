# Prediction markets: data sources

Written by `python catalog.py render` from `sources.json`. Do not edit by hand.

13 sources. 11 answered a request made without an account or key.

| Source | What it holds | Run by | Role | Works without an account | Checked |
|---|---|---|---|---|---|
| [BLS public data](https://www.bls.gov/developers/) | US inflation, employment and pay figures | US Bureau of Labor Statistics | authority | [Yes](https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SA0?latest=true) | 2026-12-25 |
| [CFTC contracts and products](https://www.cftc.gov/IndustryOversight/ContractsProducts/index.htm) | Exchanges and the event contracts they file | US Commodity Futures Trading Commission | authority | [Yes](https://www.cftc.gov/IndustryOversight/IndustryFilings/TradingOrganizationProducts) | 2026-12-25 |
| [Data.gov](https://data.gov/developers/apis/) | Index of US government datasets | US General Services Administration | aggregator | [Yes](https://catalog.data.gov/search?q=climate&per_page=1) | 2026-12-25 |
| [FRED](https://fred.stlouisfed.org/docs/api/fred/) | US and international economic figures | Federal Reserve Bank of St. Louis | aggregator | [Yes](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL&cosd=2026-01-01) | 2026-12-25 |
| [Good Judgment Open](https://www.gjopen.com/) | Forecasting tournaments and crowd forecasts | Good Judgment | aggregator | Not tested | 2026-12-25 |
| [Iowa Electronic Markets](https://iem.uiowa.edu/) | Research markets on elections | University of Iowa | authority | Not tested | 2026-12-25 |
| [Kalshi](https://docs.kalshi.com/) | Event contracts on a US-regulated exchange | Kalshi | authority | [Yes](https://api.elections.kalshi.com/trade-api/v2/exchange/status) | 2026-12-25 |
| [Manifold](https://docs.manifold.markets/api) | Play-money markets created by users | Manifold Markets | authority | [Yes](https://api.manifold.markets/v0/markets?limit=1) | 2026-12-25 |
| [Metaculus](https://www.metaculus.com/api/) | Forecasting questions and community forecasts | Metaculus | aggregator | [Yes](https://www.metaculus.com/api/posts/?limit=1) | 2026-12-25 |
| [National Weather Service](https://www.weather.gov/documentation/services-web-api) | US weather observations and forecasts | US NOAA | authority | [Yes](https://api.weather.gov/stations/KNYC/observations/latest) | 2026-12-25 |
| [Polymarket](https://docs.polymarket.com/) | Event markets settled on a blockchain | Polymarket | authority | [Yes](https://gamma-api.polymarket.com/markets?limit=1) | 2026-12-25 |
| [PredictIt](https://www.predictit.org/) | US political event markets | Prediction Market Research Consortium | authority | [Yes](https://www.predictit.org/api/marketdata/all/) | 2026-12-25 |
| [Wikidata](https://www.wikidata.org/wiki/Wikidata:Data_access) | Structured facts used to identify people, places and events | Wikimedia Foundation | aggregator | [Yes](https://www.wikidata.org/wiki/Special:EntityData/Q42.json) | 2026-12-25 |

## What the columns mean

- **authority**: publishes the original record.
- **aggregator**: collects records from others.
- **Works without an account**: one request, with no account or key, was answered on
  the date shown. It does not mean every part of the service is free, and it says
  nothing about reuse rights. Read the source's own terms before using its data.
- **Not tested**: we have no address that reliably answers a program without an account.

Being listed is not a recommendation, and the order is alphabetical.
