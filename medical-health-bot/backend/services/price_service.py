import random


def get_price_comparison(medicine_name):
    try:
        # Dummy simulation (replace with real APIs later)
        platforms = ["PharmEasy", "1mg", "Netmeds", "Apollo"]

        prices = []
        base_price = random.randint(20, 100)

        for site in platforms:
            prices.append({
                "platform": site,
                "price": f"₹{base_price + random.randint(-10, 10)}"
            })

        return {
            "medicine": medicine_name,
            "prices": prices
        }

    except Exception as e:
        return {"error": str(e)}