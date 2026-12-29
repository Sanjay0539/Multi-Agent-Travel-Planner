import os 
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

def search_flights(query):

    url = "http://api.aviationstack.com/v1/flights" # url varianle stores the aviation stack API endpoint URL this is the url where the request will be sent 

    params = {
        "access_key": API_KEY,  # created a dictionary named params these parameters are sent along with the API request
        "limit": 5
    }

    response = requests.get(url, params=params) # sends the get request to the API

    data = response.json()

    flights = []  # created an empty list named flights. This list will store formatted flight info


    if"data" in data:
        for flight in data["data"][:5]: # loops through the first 5 flight records inside data["data"]

            airline = flight.get("airline", {}).get("name", "Unknown")  # retrieves the airline name from the flight record if it exists, otherwise returns "Unknown"

            departure = flight.get(
                "departure",{}
            ).get("airport", "Unknown")

            arrival = flight.get(
                "arrival", {}
            ).get("airport", "Unknown")

            status = flight.get("flight_status", "Unknown")

            flights.append(
                f"""
Airline: {airline}
Departure: {departure}
Arrival: {arrival}
Status: {status}"""
            )

    return "\n".join(flights)


