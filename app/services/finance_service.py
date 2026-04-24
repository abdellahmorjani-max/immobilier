def calculate_investment_metrics(
    purchase_price: float,
    monthly_rent: float,
    annual_charges: float,
    annual_taxes: float,
) -> dict[str, float]:
    if purchase_price <= 0:
        raise ValueError("purchase_price must be greater than 0.")

    annual_rent = monthly_rent * 12
    net_yield = ((annual_rent - annual_charges - annual_taxes) / purchase_price) * 100
    monthly_cash_flow = (annual_rent - annual_charges - annual_taxes) / 12

    return {
        "net_yield": net_yield,
        "monthly_cash_flow": monthly_cash_flow,
    }
