# 测试使用示例

## 🚀 快速开始

### 1. 检查API服务状态
```bash
curl http://localhost:9099/health
```

### 2. 运行单个测试模块
```bash
# 运行健康检查测试
python3 test_health.py

# 运行认证测试
python3 test_auth.py

# 运行用户管理测试  
python3 test_users.py
```

### 3. 运行所有测试
```bash
python3 run_all_tests.py
```

## 📋 使用pytest运行

### 基本命令
```bash
# 运行单个文件
pytest test_auth.py -v

# 运行所有测试
pytest -v

# 运行特定测试方法
pytest test_auth.py::TestAuth::test_01_register_user_success -v
```

### 高级选项
```bash
# 生成HTML报告
pytest --html=report.html --self-contained-html

# 显示详细输出
pytest -v -s

# 只运行失败的测试
pytest --lf

# 并行运行测试
pytest -n 4  # 需要安装 pytest-xdist
```

## 🔧 自定义配置

### 修改API基础URL
在 `test_base.py` 中修改：
```python
BASE_URL = "http://your-api-server:port"
```

### 修改超时设置
```python
# 在APITestBase.setup_class中修改
max_retries = 30  # 最大重试次数
timeout = 5       # 每次请求超时时间
```

## 📊 测试报告示例

### 控制台输出示例
```
🧪 运行 认证模块测试
============================================================
test_auth.py::TestAuth::test_01_register_user_success PASSED
test_auth.py::TestAuth::test_02_register_admin_success PASSED
test_auth.py::TestAuth::test_03_register_duplicate_username PASSED
...
✅ 认证模块测试 - 所有测试通过
⏱️  耗时: 2.34秒
```

### 成功运行示例
```
📊 测试结果汇总
============================================================
健康检查测试        ✅ 通过    (1.23s)
认证模块测试        ✅ 通过    (2.34s)
用户管理测试        ✅ 通过    (3.45s)
分类管理测试        ✅ 通过    (2.56s)
产品管理测试        ✅ 通过    (4.12s)
购物车测试          ✅ 通过    (3.78s)
订单管理测试        ✅ 通过    (4.89s)
评论系统测试        ✅ 通过    (5.23s)

📈 统计信息:
   总模块数: 8
   通过模块: 8
   失败模块: 0
   成功率: 100.0%
   总耗时: 27.60秒

🎉 所有测试模块都通过了！
```

## 🐛 故障排除

### 常见错误及解决方案

#### 1. API连接失败
```
ConnectionError: Connection refused
```
**解决方案：**
- 确保API服务已启动
- 检查端口是否正确（默认9099）
- 确认防火墙设置

#### 2. 认证失败
```
401 Unauthorized
```
**解决方案：**
- 检查认证方式配置
- 确认用户创建成功
- 验证token格式

#### 3. 测试超时
```
TimeoutError: API did not start in time
```
**解决方案：**
- 增加等待时间
- 检查API启动日志
- 确认数据库连接

#### 4. 数据冲突
```
400 Bad Request: 用户名已存在
```
**解决方案：**
- 测试使用随机数据，通常不会冲突
- 清理测试数据库
- 重启测试环境

## 🎯 测试最佳实践

### 1. 测试隔离
- 每个测试方法独立运行
- 使用随机生成的测试数据
- 避免测试间相互依赖

### 2. 错误处理
- 测试正常和异常场景
- 验证错误消息和状态码
- 测试边界条件

### 3. 性能测试
- 监控响应时间
- 测试并发场景
- 检查资源使用

### 4. 数据管理
- 使用临时测试数据
- 测试后清理资源
- 避免影响生产数据

## 📝 扩展测试

### 添加新测试方法
```python
def test_99_your_new_test(self):
    """测试新功能"""
    # 测试代码
    response = requests.get(f"{BASE_URL}/your-endpoint")
    self.assert_response_success(response, 200)
    print("✅ 新功能测试成功")
```

### 添加新测试模块
1. 创建 `test_newmodule.py`
2. 继承 `APITestBase`
3. 在 `run_all_tests.py` 中添加模块

### 自定义断言
```python
def assert_user_data(self, user_data, expected):
    """自定义用户数据断言"""
    assert user_data["username"] == expected["username"]
    assert user_data["email"] == expected["email"]
    assert "password" not in user_data  # 确保密码不返回
```

## 🔄 CI/CD 集成

### GitHub Actions
```yaml
name: API Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        pip install pytest requests
    - name: Run tests
      run: |
        cd tests
        python3 run_all_tests.py
```

### Jenkins Pipeline
```groovy
pipeline {
    agent any
    stages {
        stage('Test') {
            steps {
                sh 'cd tests && python3 run_all_tests.py'
            }
        }
    }
}
```

这些示例展示了如何有效使用测试套件进行API质量保证！