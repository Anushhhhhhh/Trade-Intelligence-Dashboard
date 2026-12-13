import pandas as pd
import comtradeapicall
import re
# Show full descriptions instead of "...".
pd.set_option("display.max_colwidth", None)

reference = comtradeapicall.getReference("cmd:H5")

# Rename the reference fields to match your trade-data columns.
commodity_catalog = reference[
    ["id", "text", "aggrlevel"]
].rename(columns={
    "id": "cmdCode",
    "text": "cmdDesc",
    "aggrlevel": "aggrLevel",
}).copy()

# Preserve leading zeros and remove the code prefix from descriptions.
commodity_catalog["cmdCode"] = commodity_catalog["cmdCode"].astype(str)
commodity_catalog["cmdDesc"] = (
    commodity_catalog["cmdDesc"]
    .str.split(" - ", n=1)
    .str[-1]
)

commodity_catalog['standardard classification'] = commodity_catalog['cmdCode'].str.slice(0,2)

commodity_catalog['short_name'] = (
    commodity_catalog['cmdDesc']
    .str.extract(r'^([^;]+)', expand=False)
    .str.strip()
)
def proper_names(df, code_column, new_col):

    codes = df[code_column].astype("string")

    is_chapter = codes.str.fullmatch(r"\d{2}", na=False)
    is_total = codes.eq("TOTAL").fillna(False)

    df[new_col] = "other_code"

    df.loc[is_chapter, new_col] = "chapter_total"
    df.loc[is_total, new_col] = "all_commodities_total"

    return df[new_col]
    
proper_names(
    commodity_catalog,
    code_column="cmdCode",
    new_col="product_level",
)

chapter_totals = commodity_catalog.loc[
    commodity_catalog["product_level"].isin([
        "chapter_total",
        "all_commodities_total",
    ])
].copy()