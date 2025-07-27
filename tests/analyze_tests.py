#!/usr/bin/env python3
"""
详细分析所有测试文件的测试用例覆盖情况
"""
import re
import ast
from pathlib import Path
from typing import Dict, List, Tuple


def analyze_test_file(file_path: Path) -> Dict:
    """分析单个测试文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取测试方法
    test_methods = re.findall(r'def (test_\d+_\w+)\(self\):\s*"""([^"]+)"""', content)
    
    # 提取API端点
    api_calls = re.findall(r'requests\.(get|post|put|patch|delete)\(f?["\']([^"\']+)["\']', content)
    
    # 提取测试类
    test_classes = re.findall(r'class (\w+)\(.*\):', content)
    
    return {
        'file': file_path.name,
        'test_methods': test_methods,
        'api_endpoints': list(set([call[1] for call in api_calls])),
        'test_classes': test_classes,
        'method_count': len(test_methods),
        'endpoint_count': len(set([call[1] for call in api_calls]))
    }


def categorize_tests(test_methods: List[Tuple[str, str]]) -> Dict:
    """分类测试用例"""
    categories = {
        'CRUD操作': [],
        '权限控制': [],
        '输入验证': [],
        '错误处理': [],
        '边界测试': [],
        '并发测试': [],
        '性能测试': [],
        '其他': []
    }
    
    for method_name, description in test_methods:
        desc_lower = description.lower()
        
        if any(word in desc_lower for word in ['创建', '添加', '更新', '删除', 'create', 'update', 'delete']):
            categories['CRUD操作'].append((method_name, description))
        elif any(word in desc_lower for word in ['权限', '管理员', '普通用户', '未认证', '被拒绝', 'forbidden', 'unauthorized', 'admin']):
            categories['权限控制'].append((method_name, description))
        elif any(word in desc_lower for word in ['无效', '空', '格式', '长度', '验证', 'invalid', 'empty', 'validation']):
            categories['输入验证'].append((method_name, description))
        elif any(word in desc_lower for word in ['错误', '失败', '不存在', 'error', 'fail', 'nonexistent']):
            categories['错误处理'].append((method_name, description))
        elif any(word in desc_lower for word in ['边界', '最大', '最小', 'boundary', 'limit', 'max', 'min']):
            categories['边界测试'].append((method_name, description))
        elif any(word in desc_lower for word in ['并发', '多次', '压力', 'concurrent', 'multiple', 'stress']):
            categories['并发测试'].append((method_name, description))
        elif any(word in desc_lower for word in ['响应时间', '性能', 'performance', 'response time']):
            categories['性能测试'].append((method_name, description))
        else:
            categories['其他'].append((method_name, description))
    
    return categories


def analyze_api_coverage() -> Dict:
    """分析API端点覆盖情况"""
    expected_endpoints = {
        'health': ['/health'],
        'auth': ['/api/v1/auth/register'],
        'users': [
            '/api/v1/users/me',
            '/api/v1/users/',
            '/api/v1/users/{user_id}',
            '/api/v1/users/{user_id}/role',
            '/api/v1/users/{user_id}/deactivate',
            '/api/v1/users/{user_id}/activate'
        ],
        'categories': [
            '/api/v1/categories/',
            '/api/v1/categories/{category_id}'
        ],
        'products': [
            '/api/v1/products/',
            '/api/v1/products/{product_id}',
            '/api/v1/products/{product_id}/stock',
            '/api/v1/products/category/{category_id}',
            '/api/v1/products/search/{search_term}',
            '/api/v1/products/admin/low-stock'
        ],
        'cart': [
            '/api/v1/cart/',
            '/api/v1/cart/items',
            '/api/v1/cart/items/{product_id}',
            '/api/v1/cart/count',
            '/api/v1/cart/validate',
            '/api/v1/cart/merge',
            '/api/v1/cart/summary'
        ],
        'orders': [
            '/api/v1/orders/checkout',
            '/api/v1/orders/',
            '/api/v1/orders/all',
            '/api/v1/orders/{order_id}',
            '/api/v1/orders/{order_id}/status',
            '/api/v1/orders/{order_id}/cancel',
            '/api/v1/orders/stats/summary',
            '/api/v1/orders/stats/user/{user_id}',
            '/api/v1/orders/admin/recent'
        ],
        'reviews': [
            '/api/v1/products/{product_id}/reviews/',
            '/api/v1/products/{product_id}/reviews/stats',
            '/api/v1/reviews/{review_id}',
            '/api/v1/users/{user_id}/reviews'
        ]
    }
    return expected_endpoints


def main():
    """主函数"""
    print("🔍 详细测试用例分析")
    print("=" * 60)
    
    test_files = [f for f in Path('.').glob('test_*.py') if f.name != 'test_base.py']
    
    total_tests = 0
    total_endpoints = 0
    all_categories = {
        'CRUD操作': [],
        '权限控制': [],
        '输入验证': [],
        '错误处理': [],
        '边界测试': [],
        '并发测试': [],
        '性能测试': [],
        '其他': []
    }
    
    print("\n📋 各模块测试用例详情:")
    print("-" * 60)
    
    for test_file in sorted(test_files):
        analysis = analyze_test_file(test_file)
        total_tests += analysis['method_count']
        total_endpoints += analysis['endpoint_count']
        
        print(f"\n📁 {analysis['file']}")
        print(f"   测试类: {', '.join(analysis['test_classes'])}")
        print(f"   测试方法: {analysis['method_count']} 个")
        print(f"   覆盖端点: {analysis['endpoint_count']} 个")
        
        # 分类测试用例
        categories = categorize_tests(analysis['test_methods'])
        
        for category, tests in categories.items():
            if tests:
                all_categories[category].extend(tests)
                print(f"   {category}: {len(tests)} 个")
        
        # 显示前5个测试方法
        print("   主要测试:")
        for i, (method, desc) in enumerate(analysis['test_methods'][:5]):
            print(f"     {i+1}. {desc.strip()}")
        if len(analysis['test_methods']) > 5:
            print(f"     ... 还有 {len(analysis['test_methods']) - 5} 个测试")
    
    print(f"\n📊 总体统计:")
    print("-" * 60)
    print(f"总测试文件: {len(test_files)} 个")
    print(f"总测试方法: {total_tests} 个")
    print(f"总覆盖端点: {total_endpoints} 个")
    
    print(f"\n🏷️  测试用例分类统计:")
    print("-" * 60)
    for category, tests in all_categories.items():
        if tests:
            print(f"{category}: {len(tests)} 个")
    
    print(f"\n🎯 测试覆盖度评估:")
    print("-" * 60)
    
    coverage_scores = {
        'test_health.py': {'expected': 10, 'actual': 0},
        'test_auth.py': {'expected': 15, 'actual': 0},
        'test_users.py': {'expected': 25, 'actual': 0},
        'test_categories.py': {'expected': 20, 'actual': 0},
        'test_products.py': {'expected': 30, 'actual': 0},
        'test_cart.py': {'expected': 25, 'actual': 0},
        'test_orders.py': {'expected': 30, 'actual': 0},
        'test_reviews.py': {'expected': 25, 'actual': 0}
    }
    
    for test_file in test_files:
        analysis = analyze_test_file(test_file)
        filename = analysis['file']
        if filename in coverage_scores:
            coverage_scores[filename]['actual'] = analysis['method_count']
    
    total_expected = sum(scores['expected'] for scores in coverage_scores.values())
    total_actual = sum(scores['actual'] for scores in coverage_scores.values())
    
    for filename, scores in coverage_scores.items():
        coverage_pct = (scores['actual'] / scores['expected']) * 100
        status = "✅" if coverage_pct >= 80 else "⚠️" if coverage_pct >= 60 else "❌"
        print(f"{status} {filename:<20} {scores['actual']:2d}/{scores['expected']:2d} ({coverage_pct:5.1f}%)")
    
    overall_coverage = (total_actual / total_expected) * 100
    print(f"\n📈 总体覆盖率: {total_actual}/{total_expected} ({overall_coverage:.1f}%)")
    
    if overall_coverage >= 90:
        print("🎉 测试覆盖率优秀！")
    elif overall_coverage >= 80:
        print("✅ 测试覆盖率良好！")
    elif overall_coverage >= 70:
        print("⚠️ 测试覆盖率一般，建议增加测试用例")
    else:
        print("❌ 测试覆盖率偏低，需要大幅增加测试用例")
    
    print(f"\n💡 建议:")
    print("- 确保每个API端点都有对应的测试用例")
    print("- 覆盖成功和失败两种场景")
    print("- 添加边界条件和异常情况测试")
    print("- 验证权限控制和安全性")


if __name__ == "__main__":
    main()