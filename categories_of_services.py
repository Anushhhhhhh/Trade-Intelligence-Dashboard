import pandas as pd
import comtradeapicall

reference = comtradeapicall.getReference("cmd:EB10")

reference.columns

# # Rename the reference fields to match your trade-data columns.
service_catalog = reference[
    ["id", "text", "parent"]
].rename(columns={
    "id": "service_id",
    "text": "service_description",
    "aggrlevel": "parent_code_id",}).copy()
reference