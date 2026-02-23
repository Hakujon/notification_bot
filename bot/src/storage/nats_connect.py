from nats.aio.client import Client as NATS
from nats.js import JetStreamContext


async def connect_to_nats(servers: list[str] | str) -> tuple[NATS, JetStreamContext]:
    nc = NATS()
    await nc.connect(servers=servers)
    print(f"CONNECTED TO NATS: {nc.connected_server_version}")
    js = nc.jetstream()

    return nc, js
