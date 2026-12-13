# Iranian Churn dataset

- **Source:** UCI Machine Learning Repository, dataset 563, "Iranian Churn". DOI 10.24432/C5JW3Z.
  https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset
- **Licence:** CC BY 4.0.
- **Fetched:** 13 Dec 2026, from `https://archive.ics.uci.edu/static/public/563/iranian+churn+dataset.zip`.
  - Zip sha256: `696c3a1812267980751f30d19193a1b430ac4ad76172bb089e664c96813ead66`
  - The zip held one file, "Customer Churn.csv", saved here unchanged as `iranian_churn.csv`, sha256
    `90d5fb6bd1630cd4de4b4d28fcf8b4cb92a8f6ab7484605b0799d47386f7dbe1`, 131,728 bytes.
- **Rows:** 3,150 rows, 13 features and `Churn`. The file has 314 exact duplicate feature vectors, and in 14 groups
  the duplicates carry conflicting labels. `core.load()` keeps the first of each, leaving 2,836 rows.
