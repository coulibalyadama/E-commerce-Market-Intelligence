
from agents.llm import get_llm


def main():
    llm = get_llm()

    response = llm.invoke(
        "You are an e-commerce market analyst. "
        "Explain three useful metrics for analyzing "
        "e-commerce product performance."
    )

    print("\nLLAMA 3.1 RESPONSE:\n")
    print(response.content)


if __name__ == "__main__":
    main()
