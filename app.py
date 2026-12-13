import pandas as pd
pd.options.display.float_format = '{:,.2f}'.format
import datetime
import streamlit as st
import hs_codes
import comtradeapicall
import comtrade_reporter_codes
from datetime import date
import function_comtrade_data_getter
import categories_of_services

import json
from streamlit_lottie import st_lottie

def load_animation(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)
    
animation = load_animation("assets/globe.json")
st_lottie(animation, height=150, key="trade_animation")

# Title of the Dashboard
st.title("Trade Intelligence Dashboard")

st.write(
    "Explore imports and exports of goods and services, "
    "identify leading trading partners, and compare trade categories."
)

st.caption(
    "Source: UN Comtrade · Data availability varies by country, period, and trade type."
)
# Data Manipulation & Сountry Code & Commodity Code
country_code_dict = comtrade_reporter_codes.reporter_codes
trade_type  = ["import","export"]
hs_details = hs_codes.chapter_totals 
hs_details["cmdDesc_adj"] = hs_details["cmdDesc"].str.extract(r'(.+?;|.+?,)')
hs_details["cmdDesc_adj"] = hs_details["cmdDesc_adj"].fillna(hs_details["cmdDesc"])
# Data Manipulation & Services Code
service_details = categories_of_services.service_catalog

# Choosing all the parameters/ country_a_b & commodity code & service code
# type of trade | Import or Export |
# Year
# Specific Classification needed for the HS CODE and Service Code
with st.form("Please choose all the needed parameters:\n"):
    country_chosen = st.selectbox(label="Please choose a country for trade data:",
                 options=country_code_dict.keys())
    
    country_chosen_code = country_code_dict[country_chosen]
    partner_country_chosen = st.selectbox(
    label="Please choose the partner for more details",
    options=["World"] + list(country_code_dict.keys()),
    index=0)

    if partner_country_chosen == "World":
        partner_code = None
    else:
        partner_code = country_code_dict[partner_country_chosen]
    
    
    code_chosen = st.selectbox(label="Please choose a code from HS code:\n",
                 options = hs_details["short_name"].unique())
    
    service_chosen = st.selectbox("Please chooose a code from service catalog:\n",
                                       options= service_details["service_description"].unique())
    
    service_chosen_code = service_details.loc[service_details["service_description"]== service_chosen]["service_id"].iloc[0]
     
    
    code_chosen_code = hs_details.loc[hs_details["short_name"] == code_chosen]["cmdCode"].iloc[0]
    
    type_of_service_good = st.selectbox("Please choose the type of trade conducted:\n"
                                        "S for Services\n C for goods",options=["S","C"])
    
    if type_of_service_good == "S":
        classification_type = "EB10"
        code_chosen_code = service_chosen_code #"200"
    else:
        classification_type = "HS"
        code_chosen_code = code_chosen_code

    
    period_of_trade = st.date_input("Please choose the date:",
                                    value="today",min_value="1970-01-01",
                                    max_value="2025-01-01")
    
    export_import = st.selectbox(label = "Choose whether you want imports or exports",
                                 options=trade_type).upper()

    if export_import == "IMPORT":
        type_of_import_or_export = "M"
    elif export_import == "EXPORT":
        type_of_import_or_export = "X"
    annual_or_monthly = st.selectbox(label = "choose A for Annual, M for monthly",
                                     options=["A","M"])
    
    if annual_or_monthly == "A":
        period_of_trade = period_of_trade.strftime("%Y")
    else:
        period_of_trade = period_of_trade.strftime("%Y%m")

    st.caption(
    "Check this box to see the selected country's top imported or exported "
    "goods or services, across all trading partners combined."
)
    show_country_overview = st.checkbox(
        "Show country-wide top goods/services",
        value=False
    )    


    submitted = st.form_submit_button("Run analysis")

query = dict(
    type_of_service_good="C",
    period_of_trade=period_of_trade,
    annual_or_monthly=annual_or_monthly,
    classification=classification_type,
    country_chosen_code=country_chosen_code,
    type_of_import_or_export=type_of_import_or_export,
    partner_name=(
        "0" if partner_country_chosen == "World" else partner_code
    ),
)
if submitted:
    try:
        mydf = function_comtrade_data_getter.trade_data_retriever(
            type_of_service_good,# from paratemeter
            period_of_trade,# from paratemeter
            annual_or_monthly,# from paratemeter
            classification_type,# from paratemeter
            country_chosen_code,# from paratemeter
            type_of_import_or_export,# from paratemeter
            what_was_purchased=code_chosen_code,# from paratemeter
            partner_name= partner_code# from paratemeter
        )
        if type_of_service_good == "S":
            st.write({
                "reporter_code": country_chosen_code,
                "period": period_of_trade,
                "frequency": annual_or_monthly,
                "classification": classification_type,
                "service_code": str(code_chosen_code),
                "partner_filter": partner_code,
            })

        # if mydf is not None:
        #     st.write("Returned rows:", len(mydf))

        # if not mydf.empty:
        #     st.dataframe(
        #         mydf[
        #             function_comtrade_data_getter.display_columns_services
        #             ]
        #         )
        if type_of_service_good == 'C':
                
            # 2. Product categories
            products_df = function_comtrade_data_getter.trade_data_retriever(
                **query,
                what_was_purchased="AG2",
            )
        
        if mydf is None:
            st.error("The API request failed. Check the terminal error.")
        elif mydf.empty:
            st.warning("No records were returned for these selections.")
  
        else:
            mydf = mydf.copy()
            world_values = mydf.loc[mydf["partnerCode"] == 0, "primaryValue"]
            world_total = world_values.iloc[0] if not world_values.empty else None

            mydf["% of total"] = float("nan")
            
            if pd.notna(world_total) and world_total != 0:
                mydf["% of total"] = mydf["primaryValue"] / world_total
            else:
                st.info("A usable World total was not returned; percentages are unavailable.")

            if pd.notna(world_total):
                st.write(
                    f"World total for {country_chosen}, {export_import}, "
                    f"{period_of_trade}, selected category: {world_total:,.2f} USD."
                )

            value_formats = {
                "primaryValue": "{:,.2f}",
                "% of total": "{:.2%}",
               
            }
            if type_of_service_good == "C":
                display_columns = function_comtrade_data_getter.display_columns_goods
                
                value_formats["netWgt"] = "{:,.2f}"
            elif type_of_service_good == "S":
                display_columns = function_comtrade_data_getter.display_columns_services
            else:
                raise ValueError("Trade type must be C or S.")

            st.dataframe(
                mydf.sort_values(by="primaryValue", ascending=False)[display_columns]
                .style.format(value_formats, na_rep="—"))
            
            partner_df = mydf.loc[mydf["partnerCode"] != 0].copy()
            if partner_df.empty:
                st.info("Only World-total rows were returned; no individual partner rows are available in this response.")
            else:
                #if type_of_service_good == "C":
                grouped = (
                    partner_df.groupby(
                        ["period", "reporterDesc", "cmdCode", "cmdDesc", "partnerDesc"],
                        as_index=False,
                    )["primaryValue"]
                    .sum()
                    .sort_values(by="primaryValue", ascending=False)
                    .head(10)
                )
                grouped["% of total"] = float("nan")

                if pd.notna(world_total) and world_total > 0:
                    grouped["% of total"] = grouped["primaryValue"] / world_total
                
                st.subheader("Top trading partners — available data")

                st.dataframe(
                    grouped.style.format(
                        {
                            "primaryValue": "{:,.2f}",
                            "% of total": "{:.2%}",
                        },
                        na_rep="—",
                    )
                )
            if partner_df.empty:
                st.info(
        "Only World-total rows were returned; "
        "no individual partner rows are available in this response."
                            )
            else:
                chart_data = (
                    partner_df.groupby("partnerDesc")[["primaryValue"]]
                    .sum()
                    .sort_values(by="primaryValue", ascending=False)
                    .head(10)
                )
                st.write("Top returned partners by trade value (USD):")
                st.bar_chart(chart_data)

    except Exception as e:
        st.error(f"Could not retrieve or display the data: {e}")
        

if submitted and partner_country_chosen != "World":
    if type_of_service_good == "C":
        try:
            st.subheader(
                f"{country_chosen} — {export_import.lower()} with "
                f"{partner_country_chosen}: total and product categories"
            )

            # New variable: do not replace or modify your original mydf.
            partner_total_df = function_comtrade_data_getter.trade_data_retriever(
                type_of_service_good,
                period_of_trade,
                annual_or_monthly,
                classification_type,
                country_chosen_code,
                type_of_import_or_export,
                what_was_purchased="TOTAL", # why do we need TOTAL here?!
                partner_name=partner_code,
            )

            # With one reporter, partner, period and flow in Classic mode,
            # the TOTAL response should contain one row. Do not sum duplicates.
            partner_total_value = None
            if partner_total_df is None or partner_total_df.empty:
                st.warning("No bilateral total was returned. This does not mean zero trade.")
            elif len(partner_total_df) != 1:
                st.warning("More than one total row was returned. Inspect it before calculating a total.")
                st.dataframe(partner_total_df)
            elif str(partner_total_df["cmdCode"].iloc[0]) != "TOTAL":
                st.warning("The response did not contain the expected TOTAL code.")
                st.dataframe(partner_total_df)
            else:
                partner_total_value = pd.to_numeric(
                    partner_total_df["primaryValue"], errors="coerce"
                ).iloc[0]
                if pd.notna(partner_total_value):
                    st.metric(
                        "Total goods-trade value for this partner (USD)",
                        f"{partner_total_value:,.2f}",
                    )
                else:
                    st.warning("The bilateral total value is unavailable.")

            # The existing AG2 request already fetched the category rows.
            # Use a COPY here: the original products_df remains unchanged.
            if "products_df" not in locals() or products_df is None or products_df.empty:
                st.warning("The existing AG2 query did not return product categories.")
            else:
                if len(products_df) >= 500:
                    st.warning("The AG2 response reached the preview cap; the list may be incomplete.")

                partner_products_df = products_df.copy()
                partner_products_df["cmdCode"] = partner_products_df["cmdCode"].astype("string")
                partner_products_df = partner_products_df.loc[
                    partner_products_df["cmdCode"].str.fullmatch(r"\d{2}", na=False)
                ].copy()

                # Your reference catalog is H5. Apply its names only to H5 rows;
                # otherwise use the description returned with the trade data.
                partner_short_names = dict(zip(
                    hs_details["cmdCode"].astype("string"),
                    hs_details["short_name"],
                ))
                partner_products_df["short_name"] = (
                    partner_products_df["cmdCode"].map(partner_short_names)
                    .where(partner_products_df["classificationCode"].eq("H5"))
                    .fillna(partner_products_df["cmdDesc"])
                )
                partner_products_df["primaryValue"] = pd.to_numeric(
                    partner_products_df["primaryValue"], errors="coerce"
                )

                # A separate percentage and column list avoid interfering
                # with your original "% of total" display columns.
                partner_products_df["share_of_bilateral_total"] = float("nan")
                if pd.notna(partner_total_value) and partner_total_value > 0:
                    partner_products_df["share_of_bilateral_total"] = (
                        partner_products_df["primaryValue"] / partner_total_value
                    )

                if partner_products_df.empty:
                    st.warning("No two-digit product-category rows were returned.")
                else:
                    st.write("Reported product categories — two-digit HS chapters")
                    st.dataframe(
                        partner_products_df
                        .sort_values("primaryValue", ascending=False)
                        [["cmdCode", "short_name", "primaryValue", "share_of_bilateral_total"]]
                        .style.format({
                            "primaryValue": "{:,.2f}",
                            "share_of_bilateral_total": "{:.2%}",
                        }, na_rep="—")
                    )

            st.caption(
                f"Source: UN Comtrade — https://comtrade.un.org/. "
                f"Reporter: {country_chosen}; partner: {partner_country_chosen}; "
                f"period: {period_of_trade}; flow: {export_import.lower()}. "
                "Values are primaryValue in USD. TOTAL already includes the chapter values; do not add them together."
            )
        except Exception as partner_overview_error:
            st.error(f"Could not display the additional partner overview: {partner_overview_error}")
    
    
    elif type_of_service_good == "S":
        try:
            # This overview needs one actual partner country, not World/all partners.
            if partner_code is None or str(partner_code) == "0":
                raise ValueError("Choose an individual partner country for this overview.")

            direction = (
                "imports from" if type_of_import_or_export == "M" else "exports to"
            )
            st.subheader(
                f"{country_chosen} — services {direction} {partner_country_chosen}"
            )

            # None omits the service-category filter. For this bilateral request,
            # it retrieves the available categories together, rather than just 200.
            # Do not replace or modify your original mydf.
            partner_services_df = function_comtrade_data_getter.trade_data_retriever(
                type_of_service_good="S",
                period_of_trade=period_of_trade,
                annual_or_monthly=annual_or_monthly,
                classification="EB10",
                country_chosen_code=country_chosen_code,
                type_of_import_or_export=type_of_import_or_export,
                what_was_purchased=None,
                partner_name=partner_code,
            )

            if partner_services_df is None:
                st.error("The services API request failed. Check the terminal error.")
            elif partner_services_df.empty:
                st.info("No services-category records were returned for this selection.")
            else:
                partner_services_df = partner_services_df.copy()
                partner_services_df["cmdCode"] = (
                    partner_services_df["cmdCode"].astype("string")
                )
                partner_services_df["primaryValue"] = pd.to_numeric(
                    partner_services_df["primaryValue"], errors="coerce"
                )

                if len(partner_services_df) >= 500:
                    st.warning("The preview reached its 500-row cap; categories may be missing.")

                # 200 is the reported total for ALL services with this partner.
                # Do not calculate it by summing parent and child service rows.
                total_values = partner_services_df.loc[
                    partner_services_df["cmdCode"].eq("200"), "primaryValue"
                ]
                bilateral_services_total = (
                    total_values.iloc[0] if len(total_values) == 1 else None
                )
                if pd.notna(bilateral_services_total):
                    st.metric(
                        "Total services-trade value for this partner (USD)",
                        f"{bilateral_services_total:,.2f}",
                    )
                else:
                    st.info("A unique usable bilateral total was not returned; shares are unavailable.")

                # Rank only the twelve main categories, without their subcategories
                # or supplementary aggregates such as 4.0 and C.1.
                main_service_codes = [str(number) for number in range(1, 13)]
                main_services_df = partner_services_df.loc[
                    partner_services_df["cmdCode"].isin(main_service_codes)
                ].copy()

                main_services_df["share_of_bilateral_total"] = float("nan")
                if pd.notna(bilateral_services_total) and bilateral_services_total > 0:
                    main_services_df["share_of_bilateral_total"] = (
                        main_services_df["primaryValue"] / bilateral_services_total
                    )

                if main_services_df.empty:
                    st.info("No main service-category rows were returned.")
                elif main_services_df["cmdCode"].duplicated().any():
                    st.warning("Multiple rows per main category were returned. Inspect their dimensions before ranking.")
                    st.dataframe(main_services_df)
                else:
                    main_services_df = main_services_df.sort_values(
                        "primaryValue", ascending=False
                    )
                    st.write("Main service categories, ranked by reported value:")
                    st.dataframe(
                        main_services_df[
                            function_comtrade_data_getter.display_columns_services
                            + ["share_of_bilateral_total"]
                        ].style.format(
                            {
                                "primaryValue": "{:,.2f}",
                                "share_of_bilateral_total": "{:.2%}",
                            },
                            na_rep="—",
                        )
                    )
                    st.bar_chart(
                        main_services_df.set_index("cmdDesc")[["primaryValue"]]
                    )

                with st.expander("Show reported service categories and subcategories"):
                    st.caption(
                        "Parent categories overlap with their subcategories. "
                        "Do not sum all rows in this detailed table. "
                        "Categories absent from the response are not filled with zeros."
                    )
                    st.dataframe(
                        partner_services_df.loc[
                            partner_services_df["cmdCode"].ne("200"),
                            function_comtrade_data_getter.display_columns_services,
                        ]
                        .sort_values("primaryValue", ascending=False)
                        .style.format({"primaryValue": "{:,.2f}"}, na_rep="—")
                    )

                st.caption(
                    f"Source: UN Comtrade. Reporter: {country_chosen}; "
                    f"partner: {partner_country_chosen}; period: {period_of_trade}; "
                    f"classification: EB10; flow: {export_import.lower()}. "
                    "Values are primaryValue in current USD."
                )
        except Exception as services_overview_error:
            st.error(f"Could not display the bilateral services overview: {services_overview_error}")

        
    # Paste this block at the END of trade_dashboard_app.py, at top-level indentation.
# It uses the checkbox show_country_overview added inside your existing form.
# It does not replace or modify mydf, products_df, or the partner overview.

if submitted and show_country_overview:
    try:
        if country_chosen_code is None or str(country_chosen_code) == "0":
            raise ValueError("Choose a country with a valid Comtrade reporter code.")
      
        country_trade_label = "goods" if type_of_service_good == "C" else "services"
        country_flow_label = (
            "imports" if type_of_import_or_export == "M" else "exports"
        )
        country_classification = "HS" if type_of_service_good == "C" else "EB10"
        country_category_selector = "AG2" if type_of_service_good == "C" else None

        st.subheader(
            f"{country_chosen} — top {country_trade_label} {country_flow_label}"
        )
        st.caption(
            "Country-wide ranking across all partners combined. "
            "The individual partner and product/service selection do not filter this view."
        )

        country_categories_df = function_comtrade_data_getter.trade_data_retriever(
            type_of_service_good=type_of_service_good,
            period_of_trade=period_of_trade,
            annual_or_monthly=annual_or_monthly,
            classification=country_classification,
            country_chosen_code=country_chosen_code,
            type_of_import_or_export=type_of_import_or_export,
            what_was_purchased=country_category_selector,
            partner_name=0,  # Explicit World total FOR EACH CATEGORY, not all partners separately.
        )

        if country_categories_df is None:
            st.error("The country-wide API request failed. Check the terminal error.")
        elif country_categories_df.empty:
            st.info("No country-wide category records were returned for this selection.")
        else:
            country_categories_df = country_categories_df.copy()
            if len(country_categories_df) >= 500:
                st.warning("The preview reached its 500-row cap; the ranking may be incomplete.")

            country_categories_df["cmdCode"] = (
                country_categories_df["cmdCode"].astype("string")
            )
            country_categories_df["primaryValue"] = pd.to_numeric(
                country_categories_df["primaryValue"], errors="coerce"
            )
            country_world_rows = pd.to_numeric(
                country_categories_df["partnerCode"], errors="coerce"
            ).eq(0)
            country_categories_df = country_categories_df.loc[country_world_rows].copy()

            if type_of_service_good == "C":
                # Use ONE level: two-digit HS chapters. TOTAL is not a category.
                country_categories_df = country_categories_df.loc[
                    country_categories_df["cmdCode"].str.fullmatch(r"\d{2}", na=False)
                ].copy()
                country_level_label = "two-digit HS chapters"
            else:
                # Use ONE level: the twelve main EBOPS service categories.
                # Exclude 200, subcategories, and supplementary overlapping aggregates.
                country_categories_df = country_categories_df.loc[
                    country_categories_df["cmdCode"].isin(
                        [str(number) for number in range(1, 13)]
                    )
                ].copy()
                country_level_label = "main EBOPS service categories"

            # Retain the descriptions returned for the ACTUAL classification.
            # Your H5 short-name catalog must not overwrite H4/H6 descriptions.
            country_categories_df["category"] = country_categories_df["cmdDesc"]
            if type_of_service_good == "C":
                country_short_names = dict(zip(
                    hs_details["cmdCode"].astype("string"), hs_details["short_name"]
                ))
                country_categories_df["category"] = (
                    country_categories_df["cmdCode"].map(country_short_names)
                    .where(country_categories_df["classificationCode"].eq("H5"))
                    .fillna(country_categories_df["cmdDesc"])
                )

            if country_categories_df.empty:
                st.info("No category rows at this level were returned.")
            elif country_categories_df["cmdCode"].duplicated().any():
                st.warning(
                    "Multiple rows per category were returned. "
                    "Inspect their dimensions before calculating a ranking."
                )
                st.dataframe(country_categories_df)
            else:
                country_categories_df = country_categories_df.sort_values(
                    "primaryValue", ascending=False
                )
                country_top_categories_df = country_categories_df.head(10)
                country_ranking_columns = ["cmdCode", "category", "primaryValue"]

                st.write(f"Top returned categories — {country_level_label}:")
                st.dataframe(
                    country_top_categories_df[country_ranking_columns]
                    .style.format({"primaryValue": "{:,.2f}"}, na_rep="—")
                )
                st.bar_chart(
                    country_top_categories_df.set_index("category")[["primaryValue"]]
                )

                with st.expander("Show all returned categories at this level"):
                    st.dataframe(
                        country_categories_df[country_ranking_columns]
                        .style.format({"primaryValue": "{:,.2f}"}, na_rep="—")
                    )

                st.caption(
                    f"Source: UN Comtrade. Reporter: {country_chosen}; "
                    f"partner: World; period: {period_of_trade}; "
                    f"flow: {country_flow_label}; level: {country_level_label}. "
                    "Values are primaryValue in current USD. "
                    "Missing categories are not filled with zeros."
                )
    except Exception as country_overview_error:
        st.error(f"Could not display the country-wide ranking: {country_overview_error}")
