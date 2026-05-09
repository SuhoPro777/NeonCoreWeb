# NeonCoreWeb ⚡

NeonWeb ning ichki asosiy engine, past darajali web abstraktsiyalar, frameworkning yadrosi.

## Kalit so'zlar
`core`, `router`, `dispatch`, `middleware`, `low-level`, `engine`, `parse`, `route`, `static`, `pattern`

## O'rnatish
```bash
pip install git clone https://github.com/SuhoPro777/NeonCoreWeb.git
```

## Ishlatish

```python
from NeonCoreWeb import NeonCoreWeb

core = NeonCoreWeb()

def auth_middleware(ctx):
    if not ctx["headers"].get("Authorization"):
        ctx["user"] = "anonymous"
    return ctx

core.use(auth_middleware)

core.route("GET", "/", lambda ctx: {"message": "Asosiy sahifa", "user": ctx.get("user")})
core.route("GET", "/users/:id", lambda ctx: {"user_id": ctx["params"]["id"]})
core.route("POST", "/login", lambda ctx: {"token": "jwt_xxx"})

response = core.dispatch("GET", "/users/42", headers={"Authorization": "Bearer token"})
print(f"Status: {response['status']}")
print(f"Body: {response['body']}")

print(core.registered_routes())
```

## Real misol

```python
from NeonCoreWeb import NeonCoreWeb
import json

core = NeonCoreWeb()

def cors_middleware(ctx):
    ctx.setdefault("headers", {})["Access-Control-Allow-Origin"] = "*"
    return ctx

def log_middleware(ctx):
    print(f"→ {ctx['method']} {ctx['path']}")
    return ctx

core.use(cors_middleware).use(log_middleware)

users = {1: {"name": "Ali", "role": "admin"}, 2: {"name": "Vali", "role": "user"}}

core.route("GET", "/api/users", lambda ctx: list(users.values()))
core.route("GET", "/api/users/:id", lambda ctx: users.get(int(ctx["params"]["id"]), {"error": "Topilmadi"}))

for path in ["/api/users", "/api/users/1", "/api/users/99"]:
    r = core.dispatch("GET", path)
    print(f"{r['status']} {path}: {r['body'][:50]}")
```
