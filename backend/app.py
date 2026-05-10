from flask import Flask, request, jsonify
from flask_cors import CORS
import redis
import json

app = Flask(__name__)
CORS(app)

redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

MOCK_USERS = [
    {"id": 1, "name": "张三", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=zhangsan"},
    {"id": 2, "name": "李四", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=lisi"},
    {"id": 3, "name": "王五", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=wangwu"},
    {"id": 4, "name": "赵六", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=zhaoliu"},
    {"id": 5, "name": "钱七", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=qianqi"},
    {"id": 6, "name": "孙八", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=sunba"},
    {"id": 7, "name": "周九", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=zhoujiu"},
    {"id": 8, "name": "吴十", "avatar": "https://api.dicebear.com/7.x/avataaars/svg?seed=wushi"},
]

CURRENT_USER_ID = 100

def get_blacklist_key(user_id):
    return f"blacklist:{user_id}"

@app.route('/api/users', methods=['GET'])
def get_users():
    blocked_ids = redis_client.smembers(get_blacklist_key(CURRENT_USER_ID))
    users_with_status = []
    for user in MOCK_USERS:
        users_with_status.append({
            **user,
            "is_blocked": str(user["id"]) in blocked_ids
        })
    return jsonify({"users": users_with_status, "current_user_id": CURRENT_USER_ID})

@app.route('/api/user/block', methods=['POST'])
def block_user():
    data = request.get_json()
    blocked_id = data.get('blocked_id')
    current_user_id = data.get('user_id', CURRENT_USER_ID)

    if not blocked_id:
        return jsonify({"error": "blocked_id is required"}), 400

    key = get_blacklist_key(current_user_id)
    redis_client.sadd(key, str(blocked_id))

    return jsonify({
        "success": True,
        "message": f"用户 {blocked_id} 已被屏蔽",
        "blocked_id": blocked_id
    })

@app.route('/api/user/unblock', methods=['POST'])
def unblock_user():
    data = request.get_json()
    blocked_id = data.get('blocked_id')
    current_user_id = data.get('user_id', CURRENT_USER_ID)

    if not blocked_id:
        return jsonify({"error": "blocked_id is required"}), 400

    key = get_blacklist_key(current_user_id)
    redis_client.srem(key, str(blocked_id))

    return jsonify({
        "success": True,
        "message": f"用户 {blocked_id} 已取消屏蔽",
        "blocked_id": blocked_id
    })

@app.route('/api/user/blocks', methods=['GET'])
def get_blocks():
    current_user_id = request.args.get('user_id', CURRENT_USER_ID, type=int)
    key = get_blacklist_key(current_user_id)
    blocked_ids = redis_client.smembers(key)

    blocked_users = []
    for user in MOCK_USERS:
        if str(user["id"]) in blocked_ids:
            blocked_users.append(user)

    return jsonify({
        "blocked_ids": list(blocked_ids),
        "blocked_users": blocked_users,
        "count": len(blocked_ids)
    })

if __name__ == '__main__':
    print("黑名单系统启动中...")
    print(f"Redis 连接状态: {'已连接' if redis_client.ping() else '未连接'}")
    app.run(debug=True, port=5000)
