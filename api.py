from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi import WebSocket
from connection import send_to_event_hub, generate_uber_ride_confirmation

from fastapi.staticfiles import StaticFiles
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")


templates = Jinja2Templates(directory="templates")

@app.get("/")
def booking_home(request: Request):
    return templates.TemplateResponse("home.html", {"request": request})


@app.get("/book")
def book_ride(request: Request):  
    ride = generate_uber_ride_confirmation()
    result = send_to_event_hub(ride)
    return templates.TemplateResponse("confirmation.html", {"request": request,"ride": ride, "result": result})

@app.get("/track", )
def live_tracking(request: Request):
    # For now, generate a dummy ride or reuse last booking
    ride = generate_uber_ride_confirmation()
    return templates.TemplateResponse("live_tracking.html", {"request": request, "ride": ride})



@app.websocket("/ws/track")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    for i in range(5, 0, -1):
        await websocket.send_json({"eta": f"{i} mins"})
        await asyncio.sleep(60)  # simulate countdown
    await websocket.send_json({"eta": "Arrived!"})
    await websocket.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
