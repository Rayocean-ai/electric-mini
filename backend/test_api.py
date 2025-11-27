"""
API接口测试脚本
用于测试电力设备管理系统的各个API接口
"""
import requests
import json

# 服务器地址
BASE_URL = "http://localhost:8000"

def print_response(title, response):
    """打印响应结果"""
    print(f"\n{'='*60}")
    print(f"测试: {title}")
    print(f"{'='*60}")
    print(f"状态码: {response.status_code}")
    try:
        print(f"响应数据: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except:
        print(f"响应数据: {response.text}")


def test_health():
    """测试健康检查接口"""
    response = requests.get(f"{BASE_URL}/health")
    print_response("健康检查", response)


def test_login():
    """测试登录接口"""
    data = {
        "username": "admin",
        "password": "123456"
    }
    response = requests.post(f"{BASE_URL}/api/auth/login", json=data)
    print_response("用户登录", response)
    return response.json().get("data", {}).get("token")


def test_user_info():
    """测试获取用户信息"""
    response = requests.get(f"{BASE_URL}/api/auth/user-info")
    print_response("获取用户信息", response)


def test_user_stats():
    """测试获取用户统计"""
    response = requests.get(f"{BASE_URL}/api/auth/user-stats")
    print_response("获取用户统计", response)


def test_dashboard():
    """测试仪表盘统计"""
    response = requests.get(f"{BASE_URL}/api/dashboard/stats")
    print_response("仪表盘统计", response)


def test_sites():
    """测试网点列表"""
    response = requests.get(f"{BASE_URL}/api/sites?page=1&page_size=10")
    print_response("获取网点列表", response)


def test_site_detail():
    """测试网点详情"""
    response = requests.get(f"{BASE_URL}/api/sites/1")
    print_response("获取网点详情", response)


def test_create_site():
    """测试创建网点"""
    data = {
        "code": "TEST-2023-999",
        "name": "测试网点",
        "area": "测试区",
        "address": "测试地址123号",
        "manager": "测试工程师",
        "established_date": "2023-06-08"
    }
    response = requests.post(f"{BASE_URL}/api/sites", json=data)
    print_response("创建网点", response)


def test_devices():
    """测试设备列表"""
    response = requests.get(f"{BASE_URL}/api/devices?page=1&page_size=10")
    print_response("获取设备列表", response)


def test_device_detail():
    """测试设备详情"""
    response = requests.get(f"{BASE_URL}/api/devices/1")
    print_response("获取设备详情", response)


def test_inspections():
    """测试巡检记录列表"""
    response = requests.get(f"{BASE_URL}/api/inspections?page=1&page_size=10")
    print_response("获取巡检记录列表", response)


def test_inspection_detail():
    """测试巡检详情"""
    response = requests.get(f"{BASE_URL}/api/inspections/1")
    print_response("获取巡检详情", response)


def test_create_inspection():
    """测试创建巡检记录"""
    data = {
        "title": "测试巡检记录",
        "site_id": 1,
        "device_id": 1,
        "type": "daily",
        "device_status": "normal",
        "content": "这是一条测试巡检记录",
        "images": []
    }
    response = requests.post(f"{BASE_URL}/api/inspections", json=data)
    print_response("创建巡检记录", response)


def test_device_statistics():
    """测试设备统计"""
    response = requests.get(f"{BASE_URL}/api/statistics/devices")
    print_response("设备统计", response)


def test_inspection_statistics():
    """测试巡检统计"""
    response = requests.get(f"{BASE_URL}/api/statistics/inspections")
    print_response("巡检统计", response)


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始测试 - 电力设备管理系统API")
    print("="*60)
    
    try:
        # 系统接口
        test_health()
        
        # 用户认证
        test_login()
        test_user_info()
        test_user_stats()
        
        # 仪表盘
        test_dashboard()
        
        # 网点管理
        test_sites()
        test_site_detail()
        test_create_site()
        
        # 设备管理
        test_devices()
        test_device_detail()
        
        # 巡检记录
        test_inspections()
        test_inspection_detail()
        test_create_inspection()
        
        # 统计分析
        test_device_statistics()
        test_inspection_statistics()
        
        print("\n" + "="*60)
        print("测试完成!")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到服务器")
        print(f"请确保服务器已启动: python main.py")
        print(f"服务器地址: {BASE_URL}\n")
    except Exception as e:
        print(f"\n测试过程中发生错误: {str(e)}\n")


if __name__ == "__main__":
    run_all_tests()
