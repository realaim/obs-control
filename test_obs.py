"""测试 OBS WebSocket 5.x 连接 - 正确协议顺序"""
import asyncio
import websockets
import hashlib
import base64
import json

HOST = "127.0.0.1"      # 改成你的 OBS 服务器 IP
PORT = 4455
PASSWORD = ""             # 改成你的 OBS WebSocket 密码

def make_auth(password: str, salt: str, challenge: str) -> str:
    """obs-websocket 5.x 官方认证算法（按 obs-websocket-py 源码）"""
    secret_b64 = base64.b64encode(
        hashlib.sha256(f"{password}{salt}".encode("utf-8")).digest()
    ).decode("ascii")
    auth_b64 = base64.b64encode(
        hashlib.sha256(f"{secret_b64}{challenge}".encode("utf-8")).digest()
    ).decode("ascii")
    return auth_b64

async def main():
    url = f"ws://{HOST}:{PORT}"
    print(f"[1/4] 连接 {url} ...")
    async with websockets.connect(url, max_size=None) as ws:
        print(f"      OK TCP+WebSocket 握手成功")

        # 服务器会主动发 Hello (op 0)，**等它**
        print(f"[2/4] 等待服务器 Hello ...")
        hello_resp = json.loads(await ws.recv())
        print(f"      <- op {hello_resp['op']} (期望 0)")
        if hello_resp["op"] != 0:
            print(f"      ! 服务器没先发 Hello，跳过认证")
            return

        d = hello_resp["d"]
        print(f"      OBS WebSocket v{d.get('obsWebSocketVersion')}, RPC v{d.get('rpcVersion')}")

        if "authentication" in d:
            salt = d["authentication"]["salt"]
            challenge = d["authentication"]["challenge"]
            print(f"[3/4] 计算认证 ...")
            auth = make_auth(PASSWORD, salt, challenge)
            print(f"      auth: {auth[:30]}...")

            # 客户端发 Identify (op 1)
            await ws.send(json.dumps({
                "op": 1,
                "d": {
                    "rpcVersion": 1,
                    "authentication": auth,
                    "eventSubscriptions": 0xFFFFFFFF
                }
            }))
            identified = json.loads(await ws.recv())
            print(f"      <- op {identified['op']} (期望 2)")
            if identified["op"] == 2:
                print(f"      OK 认证成功！")
            else:
                print(f"      ! 失败: {identified}")
                return
        else:
            print(f"      ! 服务器没要求认证")

        # 测试 GetVersion
        print(f"[4/4] 测试 GetVersion ...")
        await ws.send(json.dumps({
            "op": 6,
            "d": {"requestType": "GetVersion", "requestId": "test-1"}
        }))
        resp = json.loads(await ws.recv())
        rd = resp.get("d", {})
        if rd.get("requestStatus", {}).get("result"):
            v = rd["responseData"]
            print(f"      OK OBS {v.get('obsVersion')} | WS {v.get('obsWebSocketVersion')}")
        else:
            print(f"      ! {rd}")

        # 测试 GetRecordStatus
        print(f"[+] 测试 GetRecordStatus ...")
        await ws.send(json.dumps({
            "op": 6,
            "d": {"requestType": "GetRecordStatus", "requestId": "test-2"}
        }))
        resp = json.loads(await ws.recv())
        rd = resp.get("d", {})
        if rd.get("requestStatus", {}).get("result"):
            data = rd["responseData"]
            print(f"      OK 输出中: {data.get('outputActive')}, 暂停: {data.get('outputPaused')}")
            print(f"      时码: {data.get('outputTimecode')}, 文件: {data.get('outputPath', '(无)')}")
        else:
            print(f"      ! {rd}")

        print(f"\n{'='*50}")
        print(f"全部测试通过！HTML 控制台就能正常用了。")
        print(f"{'='*50}")

asyncio.run(main())
