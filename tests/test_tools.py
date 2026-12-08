from agents.tools import ALL_TOOLS


def main():

    tests = {
        "get_category_performance": {
            "category": "Cell Phone & Smartphone Parts",
            "currency": "USD"
        },

        "get_product_metrics": {
            "title": "Motorola Moto G 5G 2024",
            "source": "ebay"
        },

        "detect_price_anomalies": {},

        "get_market_summary": {
            "source": "ebay"
        },

        "get_top_categories": {},

        "analyze_price_distribution": {},
    }

    for agent_tool in ALL_TOOLS:

        print("\n" + "=" * 60)
        print(f"TOOL: {agent_tool.name}")
        print("=" * 60)

        try:
            result = agent_tool.invoke(
                tests[agent_tool.name]
            )

            print("SUCCESS")
            print(result)

        except Exception as error:
            print("FAILED")
            print(type(error).__name__, error)


if __name__ == "__main__":
    main()