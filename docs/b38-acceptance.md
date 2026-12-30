# b38 – Easy Stock prices for portfolio holdings

- MarketInsights supplies fresh Easy Stock quotes for the explicitly supported BTC, ETH, SOL and ZKJ USD listings. It uses existing local sensors and makes no provider requests.
- A reviewed, available Easy Stock equity binding is preferred over other stock quotes. When the preferred quote is missing, invalid, ambiguous or stale, the existing MarketInsights quote remains available.
- The recorded source time is the Home Assistant state update, not necessarily the exchange trade time. USD/SEK still comes from the existing MarketInsights FX quote.
- Portfolio observations use the same selected price as the dashboard and are recorded going forward. Existing valuation and transaction history are unchanged.
- Individual instrument charts still use saved MarketInsights price history, which may have another source; the interface identifies this distinction. Fund sensor handling remains unchanged.
- Requires the corresponding MarketInsights update for automatic crypto quotes; without it the existing quote path continues to work.
