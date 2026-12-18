from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import random

class Player:
    def __init__(self, name: str, token: str, isadmin: bool):
        self.name = name
        self.token = token
        self.isadmin = isadmin

class Room:
    def __init__(self):
        self.number : int = random.randint(1000, 9999)
        self.players : dict[str, Player] = {}

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[WebSocket, Player] = {}
        self.rooms : list[Room] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()

    def associate(self, websocket: WebSocket, player : Player):
        self.active_connections[websocket] = player

    def disconnect(self, websocket: WebSocket):
        return self.active_connections.pop(websocket, None)

    async def send_personnal(self, websocket: WebSocket, message: dict):
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        for websocket in self.active_connections:
            await websocket.send_json(message)


manager = ConnectionManager()


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def index():
    return FileResponse("static/index.html")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            json_received = await websocket.receive_json()
            type = str(json_received["type"])
            print("reçu :", json_received)

            if type == "create":
                print("je passe dans create")
                room = Room()
                manager.rooms.append(room)
            
                token = str(json_received["token"])
                name = str(json_received["name"])
                player = Player(name, token, True)
                room.players[token] = player
                manager.associate(websocket, player)

                json_to_send = {"type": "room", "data": {"room_number" : room.number, "player_name" : player.name}}
                await manager.send_personnal(websocket, json_to_send)
                print('jai envoyé')
                print(json_to_send)

            if type == "join":
                print("je passe dans join")
                room_number = json_received[""]


                # if token in room.players:
                #     print("joueur déjà connecté")
                #     player = room.players[token]
                #     manager.associate(websocket, player)
                #     json_to_send = {"type": "name", "data": player.name}
                #     await manager.send_personnal(websocket, json_to_send)
                #     json_to_send = {"type": "message", "data": f"{player.name} s'est reconnecté"}
                #     await manager.broadcast(json_to_send)

                # else :
                #     print("nouveau joueur")
                #     player = Player(name, token)
                #     manager.associate(websocket, player)
                #     room.players[token] = player
                #     json_to_send = {"type": "name", "data": name}
                #     await manager.send_personnal(websocket, json_to_send)
                #     json_to_send = {"type": "message", "data": f"{player.name} a rejoint le chat"}
                #     await manager.broadcast(json_to_send)

            # if type == "message":
            #     data = str(json_received["data"])
            #     json_to_send = {"type": "message", "data": f"{player.name} : {data}"}
            #     await manager.broadcast(json_to_send)
                
    except WebSocketDisconnect:
        player = manager.disconnect(websocket)
        print("je déconnecte")
        if player is not None:
            json_to_send = {"type": "message", "data": f"{player.name} a été déconnecté"}
            await manager.broadcast(json_to_send)
                


        