"""Experiment: Test the EV Ownership Agent."""

from langchain_core.messages import HumanMessage

from app.agents.ownership_agent import OwnershipAgent


def main():
    agent = OwnershipAgent()

    history = [
        #HumanMessage(content="Estimate the charging cost for 45 kWh at INR 8 per kWh.")
        #HumanMessage(content="Estimate the driving range of a BEV with 60 kWh usable battery capacity and consumption of 15 kWh per 100 km.")
        HumanMessage(
            content=(
                "Estimate the 5-year total ownership cost of a BEV purchased for INR 15 lakh. "
                "Assume annual driving distance of 12000 km, consumption of 15 kWh per 100 km, "
                "electricity tariff of INR 8 per kWh, annual maintenance of INR 10000, "
                "and residual value of INR 5 lakh after 5 years."
                )
            )
    ]

    response = agent.respond(history)

    print("\nOwnership Agent response:")
    print(response.content)


if __name__ == "__main__":
    main()
