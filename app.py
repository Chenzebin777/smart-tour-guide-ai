from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import json
import os
import mimetypes
import re
import urllib.error
import urllib.request

BASE_DIR = Path(__file__).parent

def load_env_file():
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    with env_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)

load_env_file()

DATA_FILE = BASE_DIR / "data" / "store.json"

DEFAULT_STORE = {
    "attractions": [
        {
            "id": 1,
            "name": "A5文化广场",
            "description": "集历史、文化展示与休闲购物于一体的景区中心广场。",
            "highlights": ["历史雕塑", "文化展览", "演艺活动"],
            "duration_minutes": 45
        },
        {
            "id": 2,
            "name": "天元山风景区",
            "description": "山水环绕的自然景区，适合徒步和观景。",
            "highlights": ["徒步小径", "观景台", "鸟语花香"],
            "duration_minutes": 120
        },
        {
            "id": 3,
            "name": "未来科技馆",
            "description": "展示 AI、机器人和智能出行的互动体验中心。",
            "highlights": ["沉浸体验", "机器人表演", "科普讲解"],
            "duration_minutes": 90
        }
    ],
    "routes": [
        {
            "id": 1,
            "name": "休闲半日游",
            "description": "适合亲子及轻量游人群，包含文化广场和科技馆。",
            "items": ["A5文化广场", "未来科技馆"],
            "total_minutes": 180
        },
        {
            "id": 2,
            "name": "自然探险线",
            "description": "深度感受天元山自然景观，徒步观鸟与绿道漫行。",
            "items": ["天元山风景区"],
            "total_minutes": 150
        },
        {
            "id": 3,
            "name": "景区精华线",
            "description": "一天内体验景区历史、自然与科技三大主题。",
            "items": ["A5文化广场", "天元山风景区", "未来科技馆"],
            "total_minutes": 300
        }
    ],
    "knowledge": [
        {
            "id": 1,
            "question": "景区开放时间是什么时候？",
            "answer": "A5景区每天早上8:30至晚上18:00开放，节假日可能适当延长。"
        },
        {
            "id": 2,
            "question": "在哪里可以买票？",
            "answer": "您可以在景区入口售票大厅、官方微信公众号或现场自助机购买门票。"
        },
        {
            "id": 3,
            "question": "景区内是否提供导览服务？",
            "answer": "景区提供免费AI数字人语音导览，同时可预约现场讲解员。"
        }
    ]
}


def ensure_data_file():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        with DATA_FILE.open("w", encoding="utf-8") as f:
            json.dump(DEFAULT_STORE, f, ensure_ascii=False, indent=2)


def load_store():
    ensure_data_file()
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_store(store):
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)


def safe_int(value, default=None):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def find_best_knowledge_answer(query, knowledge):
    clean = query.strip().lower()
    for item in knowledge:
        if clean in item["question"].lower() or any(word in clean for word in item["question"].lower().split()):
            return item["answer"]
    if "票" in clean or "购票" in clean:
        return "您可以在景区入口售票大厅、官方微信公众号或现场自助机购买门票。"
    if "开放时间" in clean or "什么时候" in clean or "什么时候开放" in clean or ("开放" in clean and "景区" in clean):
        return "A5景区每天早上8:30至晚上18:00开放，节假日可能适当延长。"
    if "导览" in clean or "讲解" in clean:
        return "景区提供免费AI数字人语音导览，同时可预约现场讲解员。"
    return None


def call_external_ai(prompt):
    for provider in ("QIANWEN", "DOUBAO", "DEEPSEEK"):
        url = os.getenv(f"{provider}_API_URL")
        key = os.getenv(f"{provider}_API_KEY")
        if not url or not key:
            continue
        payload = {"prompt": prompt, "api_key": key}
        model = os.getenv(f"{provider}_MODEL")
        if model:
            payload["model"] = model
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                text = resp.read().decode("utf-8")
                try:
                    response_data = json.loads(text)
                except json.JSONDecodeError:
                    return text.strip()
                if isinstance(response_data, dict):
                    for field in ("answer", "result", "text", "message"):
                        if isinstance(response_data.get(field), str):
                            return response_data[field].strip()
                    choices = response_data.get("choices")
                    if isinstance(choices, list) and choices:
                        first = choices[0]
                        if isinstance(first, dict) and isinstance(first.get("text"), str):
                            return first["text"].strip()
                elif isinstance(response_data, str):
                    return response_data.strip()
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError):
            continue
    return None


def read_json_body(handler):
    length = int(handler.headers.get("Content-Length", 0))
    if length <= 0:
        return {}
    raw = handler.rfile.read(length)
    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError:
        return {}


def send_json(handler, data, status=200):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def send_static_file(handler, rel_path):
    path = (BASE_DIR / rel_path).resolve()
    if not str(path).startswith(str(BASE_DIR.resolve())) or not path.exists() or not path.is_file():
        handler.send_error(404, "文件未找到")
        return
    ctype, _ = mimetypes.guess_type(path.name)
    handler.send_response(200)
    handler.send_header("Content-Type", ctype or "application/octet-stream")
    handler.end_headers()
    with path.open("rb") as f:
        handler.wfile.write(f.read())


class TourGuideHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/":
            send_static_file(self, "templates/index.html")
            return
        if path == "/admin":
            send_static_file(self, "templates/admin.html")
            return
        if path.startswith("/static/"):
            send_static_file(self, path.lstrip("/"))
            return
        if path == "/favicon.ico":
            self.send_response(404)
            self.end_headers()
            return
        if path == "/api/attractions":
            store = load_store()
            send_json(self, store["attractions"])
            return
        if path == "/api/routes":
            store = load_store()
            send_json(self, store["routes"])
            return
        if path == "/api/knowledge":
            store = load_store()
            send_json(self, store["knowledge"])
            return
        if path == "/api/search":
            store = load_store()
            query = parse_qs(parsed.query).get("q", [""])[0].strip().lower()
            if not query:
                send_json(self, {"attractions": [], "routes": [], "knowledge": []})
                return
            attractions = [item for item in store["attractions"] if query in item["name"].lower() or query in item["description"].lower()]
            routes = [item for item in store["routes"] if query in item["name"].lower() or query in item["description"].lower()]
            knowledge = [item for item in store["knowledge"] if query in item["question"].lower() or query in item["answer"].lower()]
            send_json(self, {"attractions": attractions, "routes": routes, "knowledge": knowledge})
            return
        self.send_error(404, "未找到资源")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        payload = read_json_body(self)
        store = load_store()
        if path == "/api/attractions":
            if not payload.get("name") or not payload.get("description"):
                send_json(self, {"error": "缺少景点名称或描述"}, status=400)
                return
            next_id = max((item["id"] for item in store["attractions"]), default=0) + 1
            new_item = {
                "id": next_id,
                "name": payload["name"],
                "description": payload["description"],
                "highlights": payload.get("highlights", []),
                "duration_minutes": safe_int(payload.get("duration_minutes"), 60)
            }
            store["attractions"].append(new_item)
            save_store(store)
            send_json(self, new_item, status=201)
            return
        if path == "/api/knowledge":
            if not payload.get("question") or not payload.get("answer"):
                send_json(self, {"error": "缺少问题或答案"}, status=400)
                return
            next_id = max((item["id"] for item in store["knowledge"]), default=0) + 1
            new_item = {
                "id": next_id,
                "question": payload["question"],
                "answer": payload["answer"]
            }
            store["knowledge"].append(new_item)
            save_store(store)
            send_json(self, new_item, status=201)
            return
        if path == "/api/qa":
            question = (payload.get("question") or "").strip()
            if not question:
                send_json(self, {"error": "请提交问题"}, status=400)
                return
            answer = find_best_knowledge_answer(question, store["knowledge"])
            if answer:
                source = "knowledge"
            else:
                answer = "您好！我已经为您整理了景区简介和推荐路线，建议查看景点列表或路线推荐页面。"
                source = "fallback"
            send_json(self, {"question": question, "answer": answer, "source": source})
            return
        if path == "/api/chat":
            message = (payload.get("message") or payload.get("prompt") or "").strip()
            if not message:
                send_json(self, {"error": "请提交消息"}, status=400)
                return
            reply = call_external_ai(message)
            source = "external"
            if not reply:
                reply = find_best_knowledge_answer(message, store["knowledge"])
                source = "knowledge" if reply else "fallback"
            if not reply:
                reply = "您好！我已经为您整理了景区简介和推荐路线，建议查看景点列表或路线推荐页面。"
            send_json(self, {"message": message, "reply": reply, "source": source})
            return
        self.send_error(404, "未找到资源")

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path
        store = load_store()
        match = re.match(r"^/api/attractions/(\d+)$", path)
        if match:
            item_id = int(match.group(1))
            store["attractions"] = [item for item in store["attractions"] if item["id"] != item_id]
            save_store(store)
            send_json(self, {"success": True})
            return
        match = re.match(r"^/api/knowledge/(\d+)$", path)
        if match:
            item_id = int(match.group(1))
            store["knowledge"] = [item for item in store["knowledge"] if item["id"] != item_id]
            save_store(store)
            send_json(self, {"success": True})
            return
        self.send_error(404, "未找到资源")

    def log_message(self, format, *args):
        return


def run(server_class=ThreadingHTTPServer, handler_class=TourGuideHandler, host="0.0.0.0", port=5000):
    server_address = (host, port)
    httpd = server_class(server_address, handler_class)
    print(f"A5景区导览服务已启动：http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
