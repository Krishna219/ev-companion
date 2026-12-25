from app.models import get_chat_model


def main():
    model = get_chat_model()

    response = model.invoke("Explain regenerative braking in a battery electric vehicle in three concise sentences.")

    print("\nLLM Response:")
    print(response.content)


if __name__ == "__main__":
    main()
