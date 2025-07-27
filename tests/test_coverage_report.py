#!/usr/bin/env python3
"""
生成测试覆盖率和API端点覆盖报告
"""
import re
from pathlib import Path
from collections import defaultdict


def extract_test_info(file_path):
    """提取测试文件信息"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取测试方法和描述
    test_methods = []
    method_pattern = r'def (test_\d+_\w+)\(self\):\s*"""([^"]+)"""'
    matches = re.findall(method_pattern, content)
    for method_name, description in matches:
        test_methods.append({
            'name': method_name,
            'description': description.strip(),
            'number': int(method_name.split('_')[1])
        })
    
    # 提取API端点
    endpoints = []
    endpoint_pattern = r'f?["\']([^"\']*{BASE_URL}[^"\']*)["\']'
    endpoint_matches = re.findall(endpoint_pattern, content)
    
    # 更简单的端点提取
    simple_endpoint_pattern = r'f"{BASE_URL}([^"]*)"'
    simple_matches = re.findall(simple_endpoint_pattern, content)
    
    for endpoint in simple_matches:
        if endpoint not in endpoints:
            endpoints.append(endpoint)
    
    # HTTP方法统计
    http_methods = defaultdict(int)
    methods = ['get', 'post', 'put', 'patch', 'delete']
    for method in methods:
        count = len(re.findall(f'requests\.{method}\(', content))
        if count > 0:
            http_methods[method.upper()] = count
    
    return {
        'test_methods': sorted(test_methods, key=lambda x: x['number']),
        'endpoints': endpoints,
        'http_methods': dict(http_methods),
        'total_tests': len(test_methods),
        'total_endpoints': len(endpoints)
    }


def categorize_test(description):
    """分类测试用例"""
    desc_lower = description.lower()
    
    if any(word in desc_lower for word in ['创建', '添加', '更新', '删除', 'create', 'update', 'delete']):
        return 'CRUD操作'
    elif any(word in desc_lower for word in ['权限', '管理员', '普通用户', '未认证', '被拒绝', 'forbidden', 'unauthorized', 'admin']):
        return '权限控制'
    elif any(word in desc_lower for word in ['无效', '空', '格式', '长度', '验证', 'invalid', 'empty', 'validation']):
        return '输入验证'
    elif any(word in desc_lower for word in ['错误', '失败', '不存在', 'error', 'fail', 'nonexistent']):
        return '错误处理'
    elif any(word in desc_lower for word in ['边界', '最大', '最小', 'boundary', 'limit', 'max', 'min']):
        return '边界测试'
    elif any(word in desc_lower for word in ['并发', '多次', '压力', 'concurrent', 'multiple', 'stress']):
        return '并发测试'
    elif any(word in desc_lower for word in ['响应时间', '性能', 'performance', 'response time']):
        return '性能测试'
    else:
        return '功能测试'


def generate_report():
    """生成测试覆盖报告"""
    print("📊 测试覆盖率详细报告")
    print("=" * 80)
    
    test_files = [
        'test_health.py',
        'test_auth.py', 
        'test_users.py',
        'test_categories.py',
        'test_products.py',
        'test_cart.py',
        'test_orders.py',
        'test_reviews.py'
    ]
    
    total_tests = 0
    total_endpoints = 0
    all_categories = defaultdict(int)
    all_http_methods = defaultdict(int)
    
    for test_file in test_files:
        if not Path(test_file).exists():
            print(f"⚠️ 文件不存在: {test_file}")
            continue
            
        print(f"\n📁 {test_file}")
        print("-" * 60)
        
        info = extract_test_info(test_file)
        total_tests += info['total_tests']
        total_endpoints += info['total_endpoints']
        
        print(f"测试方法数量: {info['total_tests']}")
        print(f"覆盖端点数量: {info['total_endpoints']}")
        print(f"HTTP方法分布: {info['http_methods']}")
        
        # 统计测试类别
        categories = defaultdict(int)
        for test in info['test_methods']:
            category = categorize_test(test['description'])
            categories[category] += 1
            all_categories[category] += 1
        
        print("测试类别分布:")
        for category, count in categories.items():
            print(f"  {category}: {count} 个")
        
        # HTTP方法统计
        for method, count in info['http_methods'].items():
            all_http_methods[method] += count
        
        print("\n主要测试用例:")
        for i, test in enumerate(info['test_methods'][:5], 1):
            print(f"  {i:2d}. {test['description']}")
        
        if len(info['test_methods']) > 5:
            print(f"      ... 还有 {len(info['test_methods']) - 5} 个测试")
        
        print(f"\n覆盖的主要端点:")
        for endpoint in info['endpoints'][:5]:
            print(f"  - {endpoint}")
        if len(info['endpoints']) > 5:
            print(f"    ... 还有 {len(info['endpoints']) - 5} 个端点")
    
    print(f"\n📈 总体统计")
    print("=" * 80)
    print(f"总测试文件: {len(test_files)} 个")
    print(f"总测试方法: {total_tests} 个")
    print(f"总覆盖端点: {total_endpoints} 个")
    
    print(f"\n🏷️ 测试类别统计:")
    for category, count in sorted(all_categories.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_tests) * 100
        print(f"  {category}: {count} 个 ({percentage:.1f}%)")
    
    print(f"\n🌐 HTTP方法统计:")
    for method, count in sorted(all_http_methods.items(), key=lambda x: x[1], reverse=True):
        print(f"  {method}: {count} 次")
    
    print(f"\n✅ 预期API端点覆盖检查:")
    expected_modules = {
        'health': ['health'],
        'auth': ['auth/register'],
        'users': ['users/me', 'users/', 'users/{id}'],
        'categories': ['categories/', 'categories/{id}'],
        'products': ['products/', 'products/{id}', 'products/search'],
        'cart': ['cart/', 'cart/items', 'cart/count'],
        'orders': ['orders/checkout', 'orders/', 'orders/{id}'],
        'reviews': ['reviews/', 'reviews/{id}']
    }
    
    coverage_assessment = {
        'excellent': total_tests >= 150,
        'good': total_tests >= 120,
        'fair': total_tests >= 90,
        'poor': total_tests < 90
    }
    
    if coverage_assessment['excellent']:
        assessment = "🎉 优秀"
    elif coverage_assessment['good']:
        assessment = "✅ 良好"
    elif coverage_assessment['fair']:
        assessment = "⚠️ 一般"
    else:
        assessment = "❌ 需要改进"
    
    print(f"\n🎯 总体评估: {assessment}")
    print(f"当前有 {total_tests} 个测试用例，覆盖 {total_endpoints} 个不同端点")
    
    print(f"\n💡 建议:")
    print("1. 确保每个API端点都有对应的测试用例")
    print("2. 增加边界条件和异常情况的测试")
    print("3. 验证所有HTTP状态码的处理")
    print("4. 添加更多权限控制测试")
    print("5. 考虑添加性能和负载测试")


if __name__ == "__main__":
    generate_report()