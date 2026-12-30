# Supply Chain Intelligence System (SCIS)

A decision-support dashboard for a retail supply chain, built on 180,519 order lines from the DataCo Smart Supply Chain dataset. Five analytics modules sit behind one Plotly Dash app: customer segmentation, market basket analysis, fuzzy-logic stock recommendation, late-delivery risk prediction and product search.

Individual project from the Celerates independent study (Studi Independen, Feb–Jun 2026).

![Overview page](docs/images/01_overview.jpg)

## Results

| Module | Method | Result |
|---|---|---|
| **Customer segmentation** | RFM + K-Means (k = 3, silhouette 0.50) | 20,652 customers in three segments. "Lost high-value" customers are 56% of customers and 92% of revenue, but their last order was about 318 days ago on average: the main win-back target. |
| **Market basket** | Apriori (support ≥ 0.5%, confidence ≥ 30%, lift > 1) | 32 rules across 50 categories, e.g. Golf Gloves → Men's Footwear (lift 1.11). Lifts are low (≤ 1.11), so these are mild cross-sell hints, not strong bundles. |
| **Stock recommendation** | Fuzzy inference (demand × average profit, quantile-based membership) | Each of the 50 categories gets a 0–100 stock score: 16 high, 26 medium and 8 low priority. |
| **Late-delivery risk** | MLP neural network (128-64-32, dropout 0.3) | On 36,104 held-out orders: accuracy 0.70, **precision 0.85**, recall 0.54, F1 0.66, ROC AUC 0.73. When it flags an order as late it is usually right, but it misses about half of the late orders. |
| **Product search** | TF-IDF + cosine similarity | Returns the closest products to a free-text query, ranked with business signals. |

Context from the overview page: $36.8M revenue, $4.0M profit, 65.8K orders, and **54.8% of orders delivered late**.

## Dashboard

| | |
|---|---|
| ![Customer segmentation](docs/images/02_customer_segmentation.jpg) | ![Market basket](docs/images/03_market_basket.jpg) |
| ![Stock recommendation](docs/images/04_stock_recommendation.jpg) | ![Late-delivery risk](docs/images/05_late_delivery_risk.jpg) |

The late-delivery page also takes order details as input and returns a live prediction; the stock page lets you move demand and profit sliders and see the fuzzy score change.

## How it works

1. **EDA and preparation** (`01_eda`): data quality checks, feature preparation, and a processed master file.
2. **Models** (`02`–`06`): each notebook trains one module and saves its model or results to `models/` and `data/result/`.
3. **Star-schema ETL** (`07`): builds dimension and fact tables (customer, date, market, product, shipping, sales) from the raw file.
4. **Dashboard** (`dashboard/`): a multi-page Dash app that loads the saved models and results; filters and inputs update the charts through callbacks.

## Project structure

```
supply-chain-intelligence-system/
├── dashboard/
│   ├── app.py                 # entry point and page routing
│   ├── pages/                 # one file per module
│   ├── components/            # sidebar, global filters
│   └── assets/                # CSS and icons
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_kmeans.ipynb
│   ├── 03_apriori.ipynb
│   ├── 04_fuzzy.ipynb
│   ├── 05_mlp.ipynb
│   ├── 06_tfidf.ipynb
│   └── 07_data_warehouse_etl.ipynb
├── models/                    # trained K-Means, MLP, preprocessor, TF-IDF
├── data/
│   ├── raw/                   # put the Kaggle CSV here (not in the repo)
│   ├── processed/             # created by 01_eda (not in the repo)
│   └── result/                # model outputs used by the dashboard
└── docs/images/               # screenshots
```

## How to run

1. Download `DataCoSupplyChainDataset.csv` from [Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) and put it in `data/raw/`. It is about 95 MB, so it is not stored in this repo.
2. Install the packages (Python 3.10):
   ```bash
   pip install -r requirements.txt
   ```
3. Start the dashboard from inside the `dashboard` folder, because it uses relative paths:
   ```bash
   cd dashboard
   python app.py
   ```
   Then open http://127.0.0.1:8050.

The trained models and results are already included, so the dashboard runs without retraining. To retrain, run `notebooks/01_eda.ipynb` first (it creates `data/processed/`), then the other notebooks.

## Limitations

- The dataset is public and partly synthetic; delivery and customer patterns may not match a real company.
- Association rules are weak (lift ≤ 1.11), so bundling ideas need an A/B test before use.
- The MLP uses only order-time features (segment, market, region, shipping mode, sales, quantity, scheduled days). Its recall of 0.54 means it should support, not replace, logistics checks.
- Recency is measured from the last date in the dataset, so "lost" customers partly reflect the end of the data period.

## Tools

Python, pandas, NumPy, scikit-learn, TensorFlow/Keras, mlxtend, scikit-fuzzy, Plotly Dash, Dash Bootstrap Components, Jupyter.

---

Ratri Ika Sulfiani · [Portfolio](https://ratriika347.github.io) · [LinkedIn](https://linkedin.com/in/ratriika)
