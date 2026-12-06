"""Put AutoMind's bottom bar on every HTML page the app serves (no frames). Adds one
same-origin <script src="/os/taskbar.js"> before </body>; the page itself is unchanged."""
TAG = b'<script src="/os/taskbar.js"></script>'

class TaskbarInject:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "GET" or scope["path"].startswith("/os/frames"):
            return await self.app(scope, receive, send)
        start, chunks = None, []

        async def wrapped(message):
            nonlocal start
            if message["type"] == "http.response.start":
                headers = dict((k.lower(), v) for k, v in message.get("headers", []))
                if b"text/html" not in headers.get(b"content-type", b""):
                    start = False
                    return await send(message)
                start = message
                return
            if start is False:
                return await send(message)
            chunks.append(message.get("body", b""))
            if message.get("more_body"):
                return
            body = b"".join(chunks)
            if TAG not in body:
                i = body.lower().rfind(b"</body>")
                body = body[:i] + TAG + body[i:] if i >= 0 else body + TAG
            headers = [(k, v) for k, v in start.get("headers", []) if k.lower() != b"content-length"]
            headers.append((b"content-length", str(len(body)).encode()))
            await send({**start, "headers": headers})
            await send({"type": "http.response.body", "body": body})

        await self.app(scope, receive, wrapped)
