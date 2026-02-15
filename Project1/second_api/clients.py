import httpx
from typing import List, Dict, Any, Optional

class FirstAPIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8010"):
        self.base_url = base_url

    async def get_all_users(self) -> List[Dict[str, Any]]:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/users")
            response.raise_for_status()
            return response.json()

    async def admin_delete_user(self, user_id: str, admin_key: str) -> bool:
        headers = {"X-API-Key": admin_key}
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/admin/users/{user_id}",
                headers=headers
            )
            if response.status_code == 204:
                return True
            elif response.status_code == 404:
                raise ValueError("Пользователь не найден")
            else:
                response.raise_for_status()
                return False