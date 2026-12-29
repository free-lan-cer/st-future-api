"""Cloudflare Python Worker. The domain layer also runs under CPython."""

from workers import Response, WorkerEntrypoint

from api import handle


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        body = await request.text() if request.method == "POST" else ""
        status, headers, data = handle(request.method, request.url, body)
        return Response(data, status=status, headers=headers)
