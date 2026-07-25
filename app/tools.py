from langchain_core.tools import tool
from app.loader import DataStore

db = DataStore("data/Bluno_TradeFinanceAgent_Dataset_v1.xlsx")


@tool
def get_company_info(company_name: str):
    """
    Get company information using company name.
    Returns company_id, destination_country and kyc_status.
    """

    df = db.get_sheet("Companies")

    result = df[
        df["company_name"].str.contains(
            company_name,
            case=False,
            na=False
        )
    ]

    if result.empty:
        return "Company not found"

    return result.iloc[0].to_dict()


@tool
def get_country_clearance(country: str):
    """
    Get sanctions/clearance information for a country.
    """

    df = db.get_sheet("Sanctions")

    result = df[
        df["country"].str.lower() == country.lower()
    ]

    if result.empty:
        return "Country not found"

    return result.iloc[0].to_dict()


@tool
def get_credit_limit(company_id: str):
    """
    Returns company credit limit.
    """

    df = db.get_sheet("Credit_Limits")

    result = df[df["company_id"] == company_id]

    if result.empty:
        return "Credit information unavailable"

    return result.iloc[0].to_dict()


@tool
def get_exposure(company_id: str):
    """
    Returns current outstanding exposure.
    """

    df = db.get_sheet("Exposures")

    result = df[df["company_id"] == company_id]

    if result.empty:
        return "Exposure unavailable"

    return result.iloc[0].to_dict()


@tool
def get_shipments(company_id: str):
    """
    Returns all shipments of a company.
    """

    df = db.get_sheet("Shipments")

    result = df[df["company_id"] == company_id]

    return result.to_dict(orient="records")

@tool
def check_trade_eligibility(company_name: str):
    """
    Check whether a company is eligible for trade based on
    KYC status, country clearance, credit limit, and exposure.
    """

    companies = db.get_sheet("Companies")

    company = companies[
        companies["company_name"].str.contains(
            company_name,
            case=False,
            na=False,
        )
    ]

    if company.empty:
        return "Company not found"

    company = company.iloc[0]

    company_id = company["company_id"]
    country = company["destination_country"]

    # Country clearance
    sanctions = db.get_sheet("Sanctions")
    country_info = sanctions[
        sanctions["country"].str.lower() == country.lower()
    ]

    if country_info.empty:
        return "Country information not found"

    country_info = country_info.iloc[0]

    # Credit limit
    credit_limits = db.get_sheet("Credit_Limits")
    credit = credit_limits[
        credit_limits["company_id"] == company_id
    ]

    if credit.empty:
        return "Credit information not found"

    credit = credit.iloc[0]

    # Exposure
    exposures = db.get_sheet("Exposures")
    exposure = exposures[
        exposures["company_id"] == company_id
    ]

    if exposure.empty:
        return "Exposure information not found"

    exposure = exposure.iloc[0]

    available_credit = (
        credit["credit_limit_usd"]
        - exposure["outstanding_exposure_usd"]
    )

    eligible = (
        company["kyc_status"] == "VERIFIED"
        and country_info["clearance"] == "CLEARED"
        and available_credit > 0
    )

    return {
    "company_name": company["company_name"],
    "kyc_status": company["kyc_status"],
    "destination_country": country,
    "country_clearance": country_info["clearance"],
    "credit_limit_usd": credit["credit_limit_usd"],
    "outstanding_exposure_usd": exposure["outstanding_exposure_usd"],
    "available_credit_usd": available_credit,
    "eligible_for_trade": eligible,
    }

TOOLS = [
    get_company_info,
    get_country_clearance,
    get_credit_limit,
    get_exposure,
    get_shipments,
    check_trade_eligibility,
]