const express = require("express");
const http = require("http");
const WebSocket = require("ws");
const cors = require("cors");

const app = express();
app.use(cors());
app.use(express.json());

const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

const clients = {};

function broadcast(data) {
  const msg = JSON.stringify(data);
  Object.values(clients).forEach((ws) => {
    if (ws.readyState === WebSocket.OPEN) ws.send(msg);
  });
}

wss.on("connection", (ws, req) => {
  const id = req.url.replace("/", "") || "unknown";
  clients[id] = ws;
  console.log(`[+] Terhubung: ${id}`);

  ws.on("message", (raw) => {
    try {
      const data = JSON.parse(raw);
      console.log(`[${id}]`, data);

      if (data.type === "status") {
        broadcast({ type: "status", deviceId: id, ...data });
      }
    } catch (e) {
      console.error("Parse error:", e.message);
    }
  });

  ws.on("close", () => {
    console.log(`[-] Putus: ${id}`);
    delete clients[id];
    broadcast({ type: "offline", deviceId: id });
  });
});

app.get("/devices", (req, res) => {
  res.json({ online: Object.keys(clients) });
});

app.post("/notify/:deviceId", (req, res) => {
  const { deviceId } = req.params;
  const { message } = req.body;
  const ws = clients[deviceId];

  if (!ws || ws.readyState !== WebSocket.OPEN) {
    return res.status(404).json({ error: "Perangkat tidak terhubung" });
  }

  ws.send(JSON.stringify({ type: "notify", message }));
  res.json({ sent: true, to: deviceId, message });
});

const PORT = process.env.PORT || 3000;
server.listen(PORT, () => {
  console.log(`Server berjalan di http://localhost:${PORT}`);
  console.log(`WebSocket: ws://localhost:${PORT}/<device-id>`);
});
