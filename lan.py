"""Windows LAN adapter for Docker Desktop's loopback port."""
import asyncio
import ipaddress

LAN = ipaddress.ip_network('10.0.42.0/24')

async def copy(reader, writer):
    while data := await asyncio.wait_for(reader.read(65536), 300):
        writer.write(data)
        await writer.drain()
    writer.write_eof()

async def forward(reader, writer):
    upstream = None
    try:
        if ipaddress.ip_address(writer.get_extra_info('peername')[0]) not in LAN:
            return
        response, upstream = await asyncio.open_connection('127.0.0.1',18826)
        async with asyncio.TaskGroup() as group:
            group.create_task(copy(reader, upstream))
            group.create_task(copy(response, writer))
    except (ExceptionGroup, OSError):
        pass
    finally:
        writer.close()
        if upstream:
            upstream.close()

async def main():
    server = await asyncio.start_server(forward,'10.0.42.217',18826)
    async with server:
        await server.serve_forever()

if __name__ == '__main__':
    asyncio.run(main())
