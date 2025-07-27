#!/usr/bin/env python3
"""
验证所有测试文件是否可以正常导入和执行
"""
import sys
import importlib
from pathlib import Path


def validate_test_imports():
    """验证所有测试文件可以正常导入"""
    test_modules = [
        "test_base",
        "test_auth", 
        "test_users",
        "test_categories",
        "test_products", 
        "test_cart",
        "test_orders",
        "test_reviews",
        "test_health"
    ]
    
    print("🔍 验证测试文件导入...")
    
    for module_name in test_modules:
        try:
            module = importlib.import_module(module_name)
            print(f"✅ {module_name}.py - 导入成功")
        except Exception as e:
            print(f"❌ {module_name}.py - 导入失败: {e}")
            return False
    
    return True


def check_test_structure():
    """检查测试文件结构"""
    test_files = list(Path(".").glob("test_*.py"))
    
    print(f"\n📁 发现 {len(test_files)} 个测试文件:")
    
    for test_file in sorted(test_files):
        try:
            with open(test_file, 'r', encoding='utf-8') as f:
                content = f.read()
                test_count = content.count("def test_")
                print(f"   {test_file.name:<20} - {test_count:2d} 个测试方法")
        except Exception as e:
            print(f"   {test_file.name:<20} - 读取失败: {e}")


def main():
    """主函数"""
    print("🧪 测试文件验证工具")
    print("=" * 50)
    
    # 验证导入
    if not validate_test_imports():
        print("\n❌ 导入验证失败")
        return 1
    
    print("\n✅ 所有测试文件导入成功")
    
    # 检查文件结构
    check_test_structure()
    
    print(f"\n📋 运行建议:")
    print(f"   1. 单独运行: python test_<module>.py")
    print(f"   2. 运行所有: python run_all_tests.py")
    print(f"   3. 使用pytest: pytest test_<module>.py -v")
    print(f"   4. 生成报告: pytest --html=report.html")
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)