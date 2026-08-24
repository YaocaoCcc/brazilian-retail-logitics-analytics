# Power BI artifacts

## What is included

`report-definition/` contains the extracted source-controlled report definition from the supplied PBIX. It includes page and visual JSON but excludes the private service connection file.

The definition shows that the report is a single 1280 x 720 page and uses visuals including:

- an M-score slicer;
- two KPI cards;
- a 100% stacked delay-bin sentiment chart;
- an Azure map; and
- a product-category bar chart.

## Why the original PBIX is not public

The supplied `Portfolio_Retail.pbix` is a thin report connected to a Power BI Service XMLA endpoint. It is approximately 19 KB and contains no local `DataModel`. Publishing it would expose private workspace and dataset identifiers while still requiring access to the remote semantic model.

The original file is retained in the local `private-source/` directory and excluded through `.gitignore`.

## Making the project portable

To publish a fully reusable Power BI artifact:

1. Open the semantic model in Power BI Desktop or Fabric.
2. Save the model and report as a Power BI Project (`.pbip`).
3. Replace hard-coded source paths with parameters.
4. Store the semantic-model and report definitions in this folder.
5. Remove private workspace identifiers before committing.
6. Confirm that a clean clone can refresh using only the documented source files.

Until that model export is available, the repository's metric dictionary, data-model specification, validation script, preview, and report definition provide the reproducible portfolio evidence.
