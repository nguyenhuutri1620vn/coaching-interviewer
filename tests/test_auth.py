from httpx import AsyncClient


async def test_health(client: AsyncClient) -> None:
    resp = await client.get("/health")
    assert resp.json() == {"status": "ok"}


async def test_register_login_me(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    resp = await client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "tommy@example.com"


async def test_register_duplicate_email(client: AsyncClient) -> None:
    body = {"email": "a@example.com", "password": "matkhau123"}
    assert (await client.post("/auth/register", json=body)).status_code == 201
    assert (await client.post("/auth/register", json=body)).status_code == 409


async def test_login_wrong_password(client: AsyncClient) -> None:
    await client.post("/auth/register", json={"email": "b@example.com", "password": "matkhau123"})
    resp = await client.post("/auth/login", data={"username": "b@example.com", "password": "sai"})
    assert resp.status_code == 401


async def test_me_requires_token(client: AsyncClient) -> None:
    assert (await client.get("/auth/me")).status_code == 401
