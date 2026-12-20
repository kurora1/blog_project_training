import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import StaticPool
from app.database import Base
from app.dependencies import get_db
from main import app

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread":False},
    poolclass=StaticPool,
)
TestSessionLocal = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

@pytest.fixture
async def client():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def auth_token(client):
    await client.post("/registr", json={"username": "testname", "hashed_password": "testpassword"})
    responce = await client.post("/login", data={"username": "testname", "password": "testpassword"})
    token = responce.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

async def test_create_post(client, auth_token):
    response = await client.post("/posts/", json={"title": "Тест", "content": "Тело"}, headers=auth_token)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Тест"
    assert "id" in data

async def test_get_post(client, auth_token):
    response = await client.get("/posts/", headers=auth_token)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

async def test_get_post_id(client):
    response = await client.get("/posts/999")
    assert response.status_code == 404

async def test_patch_post(client, auth_token):
    post_id = (await client.post("/posts/", json={"title": "Тест", "content": "Тело"}, headers=auth_token)).json()["id"]
    responce = await client.patch(f"/posts/{post_id}", json={"content": "Обновленое тело"}, headers=auth_token)
    assert responce.status_code == 201
    data = responce.json()
    assert data["content"] == "Обновленое тело"
    assert data["updated_at"] != data["created_at"]

async def test_create_comment(client, auth_token):
    post_id = (await client.post("/posts/", json={"title": "Тест", "content": "Тело"}, headers=auth_token)).json()["id"]
    response = await client.post(f"/posts/{post_id}/comments", json={"text": "Тест"}, headers=auth_token)
    assert response.status_code == 201
    data = response.json()
    assert data["text"] == "Тест"
    assert "id" in data

async def test_patch_comment(client, auth_token):
    post_id = (await client.post("/posts/", json={"title": "Тест", "content": "Тело"}, headers=auth_token)).json()["id"]
    comment_id = (await client.post(f"/posts/{post_id}/comments", json={"text": "Тест"}, headers=auth_token)).json()["id"]
    response = await client.patch(f"/comments/{comment_id}", json={"text": "Обновление"}, headers=auth_token)
    assert response.status_code == 201
    data = response.json()
    assert data["text"] == "Обновление"
    assert data["updated_at"] != data["created_at"]


async def test_delete_post(client, auth_token):
    post_id = (await client.post("/posts/", json={"title": "Тест", "content": "Тело"}, headers=auth_token)).json()["id"]
    response = await client.delete(f"/posts/{post_id}", headers=auth_token)
    assert response.status_code == 200

async def test_patch_post_not_found(client, auth_token):
    post_id = (await client.post("/posts/", json={"title": "Тест", "content": "Тело"}, headers=auth_token)).json()["id"]
    response = await client.patch(f"/posts/{post_id}", json={}, headers=auth_token)
    assert response.status_code == 400
    response = await client.patch("/posts/999", json={"content": "Обновленное тело"}, headers=auth_token)
    assert response.status_code == 404