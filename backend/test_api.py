"""
API接口测试脚本
用于测试电力设备管理系统的各个API接口

使用方法:
    python test_api.py              # 运行所有测试
    python test_api.py --auth       # 只测试用户认证模块
    python test_api.py --dashboard  # 只测试仪表盘模块
    python test_api.py --sites      # 只测试网点管理模块
    python test_api.py --devices    # 只测试设备管理模块
    python test_api.py --inspections # 只测试巡检记录模块
    python test_api.py --statistics # 只测试统计分析模块
    python test_api.py --personnel  # 只测试人员管理模块
"""
import requests
import json
import sys
import argparse

# 服务器地址
BASE_URL = "http://localhost:8088"

# 测试模块配置
TEST_MODULES = {
    "auth": "用户认证",
    "dashboard": "仪表盘",
    "sites": "网点管理",
    "devices": "设备管理",
    "inspections": "巡检记录",
    "statistics": "统计分析",
    "personnel": "人员管理"
}


def print_response(title, response):
    """打印响应结果"""
    print(f"\n{'='*60}")
    print(f"测试: {title}")
    print(f"{'='*60}")
    print(f"状态码: {response.status_code}")
    try:
        print(
            f"响应数据: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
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


# ==================== 人员管理测试 ====================

def test_personnel_list():
    """测试获取人员列表"""
    response = requests.get(f"{BASE_URL}/api/personnel?page=1&page_size=10")
    print_response("获取人员列表", response)


def test_personnel_list_with_filter():
    """测试人员列表筛选"""
    response = requests.get(
        f"{BASE_URL}/api/personnel?page=1&page_size=10&role=engineer")
    print_response("人员列表-按角色筛选", response)


def test_personnel_detail():
    """测试获取人员详情"""
    response = requests.get(f"{BASE_URL}/api/personnel/1")
    print_response("获取人员详情", response)


def test_create_personnel():
    """测试创建人员"""
    data = {
        "username": "test_engineer",
        "password": "123456",
        "name": "测试工程师",
        "role": "engineer",
        "phone": "13800138000",
        "email": "test@company.com",
        "department": "测试部",
        "position": "测试工程师"
    }
    response = requests.post(f"{BASE_URL}/api/personnel", json=data)
    print_response("创建人员", response)
    return response.json().get("data", {}).get("id")


def test_create_personnel_duplicate():
    """测试创建重复用户名（应失败）"""
    data = {
        "username": "test_engineer",
        "password": "123456",
        "name": "重复用户",
        "role": "technician"
    }
    response = requests.post(f"{BASE_URL}/api/personnel", json=data)
    print_response("创建重复人员（应失败）", response)


def test_update_personnel(person_id: int):
    """测试更新人员信息"""
    data = {
        "name": "更新后的工程师",
        "phone": "13900139000",
        "position": "高级测试工程师"
    }
    response = requests.put(f"{BASE_URL}/api/personnel/{person_id}", json=data)
    print_response("更新人员信息", response)


# def test_delete_personnel(person_id: int):
#     """测试删除人员"""
#     response = requests.delete(f"{BASE_URL}/api/personnel/{person_id}")
#     print_response("删除人员", response)


# def test_delete_personnel_not_found():
#     """测试删除不存在的人员（应失败）"""
#     response = requests.delete(f"{BASE_URL}/api/personnel/99999")
#     print_response("删除不存在的人员（应失败）", response)


def run_auth_tests():
    """运行用户认证模块测试"""
    print(f"\n{'='*60}")
    print(f"开始测试 - {TEST_MODULES['auth']}")
    print(f"{'='*60}")
    test_login()
    test_user_info()
    test_user_stats()


def run_dashboard_tests():
    """运行仪表盘模块测试"""
    print(f"\n{'='*60}")
    print(f"开始测试 - {TEST_MODULES['dashboard']}")
    print(f"{'='*60}")
    test_dashboard()


def run_sites_tests():
    """运行网点管理模块测试"""
    print(f"\n{'='*60}")
    print(f"开始测试 - {TEST_MODULES['sites']}")
    print(f"{'='*60}")
    test_sites()
    test_site_detail()
    test_create_site()


def run_devices_tests():
    """运行设备管理模块测试"""
    print(f"\n{'='*60}")
    print(f"开始测试 - {TEST_MODULES['devices']}")
    print(f"{'='*60}")
    test_devices()
    test_device_detail()


def run_inspections_tests():
    """运行巡检记录模块测试"""
    print(f"\n{'='*60}")
    print(f"开始测试 - {TEST_MODULES['inspections']}")
    print(f"{'='*60}")
    test_inspections()
    test_inspection_detail()
    test_create_inspection()


def run_statistics_tests():
    """运行统计分析模块测试"""
    print(f"\n{'='*60}")
    print(f"开始测试 - {TEST_MODULES['statistics']}")
    print(f"{'='*60}")
    test_device_statistics()
    test_inspection_statistics()


def run_personnel_tests():
    """运行人员管理模块测试"""
    print(f"\n{'='*60}")
    print(f"开始测试 - {TEST_MODULES['personnel']}")
    print(f"{'='*60}")
    test_personnel_list()
    test_personnel_list_with_filter()
    test_personnel_detail()
    new_person_id = test_create_personnel()
    test_create_personnel_duplicate()
    if new_person_id:
        test_update_personnel(new_person_id)
        test_delete_personnel(new_person_id)
    test_delete_personnel_not_found()


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始测试 - 电力设备管理系统API")
    print("="*60)

    try:
        # 系统接口
        test_health()

        # 用户认证
        run_auth_tests()

        # 仪表盘
        run_dashboard_tests()

        # 网点管理
        run_sites_tests()

        # 设备管理
        run_devices_tests()

        # 巡检记录
        run_inspections_tests()

        # 统计分析
        run_statistics_tests()

        # 人员管理
        run_personnel_tests()

        print("\n" + "="*60)
        print("所有测试完成!")
        print("="*60 + "\n")

    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到服务器")
        print(f"请确保服务器已启动: python main.py")
        print(f"服务器地址: {BASE_URL}\n")
    except Exception as e:
        print(f"\n测试过程中发生错误: {str(e)}\n")


def print_usage():
    """打印使用说明"""
    print("""
使用方法:
    python test_api.py              # 运行所有测试
    python test_api.py --auth       # 只测试用户认证模块
    python test_api.py --dashboard  # 只测试仪表盘模块
    python test_api.py --sites      # 只测试网点管理模块
    python test_api.py --devices    # 只测试设备管理模块
    python test_api.py --inspections # 只测试巡检记录模块
    python test_api.py --statistics # 只测试统计分析模块
    python test_api.py --personnel  # 只测试人员管理模块
    python test_api.py --help       # 显示帮助信息
""")


if __name__ == "__main__":
    # 解析命令行参数
    if len(sys.argv) == 1:
        # 没有参数，运行所有测试
        run_all_tests()
    elif sys.argv[1] in ("--help", "-h"):
        print_usage()
    elif sys.argv[1] == "--auth":
        try:
            test_health()
            run_auth_tests()
        except requests.exceptions.ConnectionError:
            print("\n错误: 无法连接到服务器")
            print(f"请确保服务器已启动: python main.py")
    elif sys.argv[1] == "--dashboard":
        try:
            test_health()
            run_dashboard_tests()
        except requests.exceptions.ConnectionError:
            print("\n错误: 无法连接到服务器")
            print(f"请确保服务器已启动: python main.py")
    elif sys.argv[1] == "--sites":
        try:
            test_health()
            run_sites_tests()
        except requests.exceptions.ConnectionError:
            print("\n错误: 无法连接到服务器")
            print(f"请确保服务器已启动: python main.py")
    elif sys.argv[1] == "--devices":
        try:
            test_health()
            run_devices_tests()
        except requests.exceptions.ConnectionError:
            print("\n错误: 无法连接到服务器")
            print(f"请确保服务器已启动: python main.py")
    elif sys.argv[1] == "--inspections":
        try:
            test_health()
            run_inspections_tests()
        except requests.exceptions.ConnectionError:
            print("\n错误: 无法连接到服务器")
            print(f"请确保服务器已启动: python main.py")
    elif sys.argv[1] == "--statistics":
        try:
            test_health()
            run_statistics_tests()
        except requests.exceptions.ConnectionError:
            print("\n错误: 无法连接到服务器")
            print(f"请确保服务器已启动: python main.py")
    elif sys.argv[1] == "--personnel":
        try:
            test_health()
            run_personnel_tests()
        except requests.exceptions.ConnectionError:
            print("\n错误: 无法连接到服务器")
            print(f"请确保服务器已启动: python main.py")
    else:
        print(f"未知参数: {sys.argv[1]}")
        print_usage()
