#!/usr/bin/env python3
"""
运行所有API测试的主脚本
按模块分别执行测试，提供详细的测试报告
"""
import sys
import subprocess
import time
from pathlib import Path


def run_test_module(module_name, description):
    """运行单个测试模块"""
    print(f"\n{'='*60}")
    print(f"🧪 运行 {description}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            f"test_{module_name}.py", 
            "-v", 
            "--tb=short", 
            "--disable-warnings"
        ], capture_output=True, text=True, cwd=Path(__file__).parent)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️  耗时: {duration:.2f}秒")
        
        if result.returncode == 0:
            print(f"✅ {description} - 所有测试通过")
            return True, duration
        else:
            print(f"❌ {description} - 测试失败")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False, duration
            
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        print(f"💥 {description} - 运行异常: {e}")
        return False, duration


def main():
    """主函数"""
    print("🚀 开始运行完整的API测试套件")
    print(f"📁 测试目录: {Path(__file__).parent}")
    print(f"🐍 Python版本: {sys.version}")
    
    # 定义测试模块
    test_modules = [
        ("health", "健康检查测试"),
        ("auth", "认证模块测试"), 
        ("users", "用户管理测试"),
        ("categories", "分类管理测试"),
        ("products", "产品管理测试"),
        ("cart", "购物车测试"),
        ("orders", "订单管理测试"),
        ("reviews", "评论系统测试"),
    ]
    
    start_time = time.time()
    results = []
    
    # 运行所有测试模块
    for module_name, description in test_modules:
        success, duration = run_test_module(module_name, description)
        results.append((module_name, description, success, duration))
    
    total_time = time.time() - start_time
    
    # 生成测试报告
    print(f"\n{'='*60}")
    print("📊 测试结果汇总")
    print(f"{'='*60}")
    
    passed = 0
    failed = 0
    
    for module_name, description, success, duration in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{description:<20} {status:<8} ({duration:.2f}s)")
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\n📈 统计信息:")
    print(f"   总模块数: {len(test_modules)}")
    print(f"   通过模块: {passed}")
    print(f"   失败模块: {failed}")
    print(f"   成功率: {(passed/len(test_modules)*100):.1f}%")
    print(f"   总耗时: {total_time:.2f}秒")
    
    if failed == 0:
        print(f"\n🎉 所有测试模块都通过了！")
        exit_code = 0
    else:
        print(f"\n⚠️  有 {failed} 个测试模块失败，请检查日志")
        exit_code = 1
    
    print(f"\n📝 提示:")
    print(f"   - 单独运行模块: python test_<module>.py")
    print(f"   - 查看详细日志: pytest test_<module>.py -v -s")
    print(f"   - 生成HTML报告: pytest --html=report.html")
    
    return exit_code


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)