from agents.market_analyst import ask_agent


def main():

    print("\nECOMMERCE MARKET ANALYST")
    print("=" * 50)

    while True:

        question = input("\nYour question: ")

        if question.lower() in ["exit", "quit", "q"]:
            break

        try:
            answer = ask_agent(question)

            print("\nAGENT RESPONSE:")
            print("-" * 50)
            print(answer)

        except Exception as error:
            print("\nERROR:")
            print(error)


if __name__ == "__main__":
    main()