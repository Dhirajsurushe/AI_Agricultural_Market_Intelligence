# Dataset intake

No agricultural dataset was present in the repository at project creation. Add source
CSV files under `data/raw/` locally (these files are git-ignored) and upload them in
the Streamlit app. Do not substitute sample or synthetic observations for real data.

Before using a dataset, document:

| Dataset title | Source URL/organization | Download date | Date coverage | Price unit | Notes |
|---|---|---|---|---|---|
| | | | | | |

Potential sources include AGMARKNET and data.gov.in. Confirm exact dataset title,
license/terms, schema, price unit, and date coverage at the source. Datasets without
dates can support price comparisons but not historical trends or forecasts. Different
report formats, including market-wise price-and-arrival files, may need separate
parsing before they can be combined.
