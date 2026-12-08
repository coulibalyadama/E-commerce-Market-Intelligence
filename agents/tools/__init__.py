from agents.tools.category_tools import (
    get_available_categories,
    get_category_performance,
    get_top_categories,
)
from agents.tools.product_tools import get_product_metrics
from agents.tools.anomaly_tools import detect_price_anomalies
from agents.tools.market_tools import get_market_summary
from agents.tools.python_analysis_tools import analyze_price_distribution


ALL_TOOLS = [
    get_available_categories,
    get_category_performance,
    get_top_categories,
    get_product_metrics,
    detect_price_anomalies,
    get_market_summary,
    analyze_price_distribution,
]