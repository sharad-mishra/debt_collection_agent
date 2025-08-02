import os
import json
import argparse
import asyncio
from livekit import api
from twilio.rest import Client

async def start_call(defaulter_id):
    try:
        with open("defaulters.json", "r") as f:
            defaulters = json.load(f)

        defaulter = next((d for d in defaulters if d["id"] == defaulter_id), None)
        if not defaulter:
            print(f"Defaulter with ID {defaulter_id} not found.")
            return

        # Initialize LiveKit API for room creation
        lkapi = api.LiveKitAPI(
            url=os.getenv("LIVEKIT_URL"),
            api_key=os.getenv("LIVEKIT_API_KEY"),
            api_secret=os.getenv("LIVEKIT_API_SECRET")
        )

        room_name = f"debt_collection_{defaulter['phone'].replace('+', '')}"
        room = await lkapi.room.create_room(api.CreateRoomRequest(name=room_name))

        # Initialize Twilio Client
        twilio_client = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))
        sip_trunk_domain = os.getenv("TWILIO_SIP_TRUNK_DOMAIN")
        sip_uri = f"sip:{defaulter['phone']}@{sip_trunk_domain}"

        # Create call using Twilio REST API
        call = twilio_client.calls.create(
            to=sip_uri,
            from_=os.getenv("TWILIO_PHONE_NUMBER"),
            url="https://handler.twilio.com/twiml/EHeb17ad765fc47cdce232efabe981135b"
        )
        print(f"Twilio call initiated: {call.sid}")

        # Skip recording for now due to egress issues
        # os.makedirs("recordings", exist_ok=True)
        # egress = await lkapi.egress.start_room_composite_egress(
        #     api.RoomCompositeEgressRequest(
        #         room_name=room_name,
        #         file=api.FileOutput(filepath=f"recordings/{room_name}.mp4")
        #     )
        # )

        print(f"Call initiated to {defaulter['name']} at {defaulter['phone']}.")
    except Exception as e:
        print(f"Error initiating call: {str(e)}")
    finally:
        await lkapi.aclose()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Initiate a debt collection call.")
    parser.add_argument("--defaulter-id", type=int, required=True, help="ID of the defaulter to call")
    args = parser.parse_args()
    asyncio.run(start_call(args.defaulter_id))