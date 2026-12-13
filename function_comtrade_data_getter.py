import streamlit as st
import comtradeapicall

print("""type_of_service_good = ["S","C"]
period_of_trade = ["YYYY"] 
annual_or_monthly ={"A: for annual",
                    "M : for monthly"}
country_chosen_code = ["Name of the country from the list"]
type_of_import_or_export = {"M":"IMPORT",
                            "X":"EXPORT"}""")
@st.cache_data
def trade_data_retriever(type_of_service_good, 
                         period_of_trade, annual_or_monthly,classification,
                         country_chosen_code, type_of_import_or_export, what_was_purchased,
                         partner_name = None):
    
    mydf = comtradeapicall.previewFinalData(typeCode=type_of_service_good, freqCode=annual_or_monthly, 
                                    clCode=classification, period=period_of_trade,
                                    reporterCode= country_chosen_code, 
                                    cmdCode=what_was_purchased, flowCode=type_of_import_or_export,
                                    partnerCode=partner_name,
                                    partner2Code = None,
                                    customsCode = None, motCode=None, 
                                    maxRecords=500, format_output='JSON',
                                    aggregateBy=None, 
                                    breakdownMode='classic', 
                                    countOnly=None, includeDesc=True)
    return mydf

display_columns_goods = [
    "cmdDesc",
   
    "refYear",
    "reporterDesc",
    "flowDesc",
    "netWgt",
    "primaryValue",
    "% of total",
    "partnerDesc",
   
    "classificationCode",
    "classificationSearchCode",
    "typeCode",
    "freqCode",
    "cifvalue",
    "fobvalue",
    
    
    "aggrLevel",
    "mosCode",
    "motCode",
    "motDesc",
]

display_columns_services = [
    "cmdCode",
    "cmdDesc",
    "period",
    "reporterDesc",
    "flowDesc",
    "partnerDesc",
    "primaryValue",
    "classificationCode",
    "classificationSearchCode",
    "typeCode",
    "freqCode",
]


all_columns = [
    "typeCode",
    "freqCode",
    "refPeriodId",
    "refYear",
    "refMonth",
    "period",
    "reporterCode",
    "reporterISO",
    "reporterDesc",
    "flowCode",
    "flowDesc",
    "partnerCode",
    "partnerISO",
    "partnerDesc",
    "partner2Code",
    "partner2ISO",
    "partner2Desc",
    "classificationCode",
    "classificationSearchCode",
    "isOriginalClassification",
    "cmdCode",
    "cmdDesc",
    "aggrLevel",
    "isLeaf",
    "customsCode",
    "customsDesc",
    "mosCode",
    "motCode",
    "motDesc",
    "qtyUnitCode",
    "qtyUnitAbbr",
    "qty",
    "isQtyEstimated",
    "altQtyUnitCode",
    "altQtyUnitAbbr",
    "altQty",
    "isAltQtyEstimated",
    "netWgt",
    "isNetWgtEstimated",
    "grossWgt",
    "isGrossWgtEstimated",
    "cifvalue",
    "fobvalue",
    "primaryValue",
    "legacyEstimationFlag",
    "isReported",
    "isAggregate"
]
