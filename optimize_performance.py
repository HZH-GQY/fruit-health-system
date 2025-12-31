#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
性能优化脚本
执行数据库优化、索引创建和性能分析
"""
import sys
import os

# 添加backend目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from database.db_optimization import optimize_database


def main():
    """主函数"""
    print("=" * 60)
    print("水果推荐系统 - 性能优化工具")
    print("=" * 60)
    print()
    
    try:
        # 执行数据库优化
        optimize_database()
        
        print()
        print("=" * 60)
        print("✓ 性能优化完成！")
        print("=" * 60)
        print()
        print("优化内容：")
        print("  1. ✓ 添加数据库索引以提升查询性能")
        print("  2. ✓ 分析表以优化查询计划")
        print("  3. ✓ 获取表统计信息")
        print()
        print("建议：")
        print("  - 定期运行此脚本以保持最佳性能")
        print("  - 监控数据库大小，必要时清理旧数据")
        print("  - 使用缓存减少数据库查询")
        print()
        
        return 0
        
    except Exception as e:
        print()
        print("=" * 60)
        print("✗ 性能优化失败！")
        print("=" * 60)
        print(f"错误: {str(e)}")
        print()
        return 1


if __name__ == '__main__':
    sys.exit(main())
