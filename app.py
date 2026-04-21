import os
import random
import string
import json
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__, template_folder='templates')

# Hàm sinh Task ID 19 ký tự định dạng mo8r... (Giống hệt log bạn cung cấp)
def generate_fake_task_id():
    prefix = "mo8r"
    # Sinh ngẫu nhiên 15 ký tự gồm chữ cái thường và số
    suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=15))
    return prefix + suffix

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/action/buy', methods=['POST'])
def buy_device():
    try:
        data = request.json
        raw_data = data.get('rawData')
        
        # Parse JSON từ localStorage người dùng dán vào
        user_info = json.loads(raw_data)
        token = user_info.get("UGPHONE-Token")
        login_id = user_info.get("UGPHONE-ID")

        if not token or not login_id:
            return jsonify({"success": False, "message": "JSON không hợp lệ: Thiếu Token hoặc ID!"})

        # Tạo Task ID giả theo nguyên lý bạn phát hiện
        fake_task_id = generate_fake_task_id()

        headers = {
            "Authorization": f"Bearer {token}",
            "access-token": token,
            "login-id": login_id,
            "terminal": "1",
            "Lang": "vi",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        # Request 1: Gửi lệnh Init (Khởi tạo hệ thống)
        requests.post("https://www.ugphone.com/api/apiv1/info/init", headers=headers, json={}, timeout=10)

        # Request 2: Gửi lệnh mua máy kèm Task ID Injection
        payload = {
            "actionType": 5,   # Code nhận máy trial
            "productId": "101", # Gói máy trial
            "regionId": "SG",
            "taskId": fake_task_id # CHÈN TASK ID GIẢ VÀO ĐÂY
        }

        response = requests.post(
            "https://www.ugphone.com/api/apiv1/device/actionDevice", 
            headers=headers, 
            json=payload,
            timeout=15
        )
        
        res_json = response.json()

        # Dựa vào nguyên lý "Already completed"
        if res_json.get("code") == 0:
            return jsonify({
                "success": True, 
                "taskId": fake_task_id, 
                "message": "Payment successful! Order ID: Already completed"
            })
        else:
            return jsonify({
                "success": False, 
                "message": res_json.get("message", "Hệ thống UGPhone từ chối (Có thể cần signature hoặc đổi productId).")
            })

    except Exception as e:
        return jsonify({"success": False, "message": f"Lỗi Server: {str(e)}"})

if __name__ == '__main__':
    # Render yêu cầu chạy trên port linh hoạt
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
