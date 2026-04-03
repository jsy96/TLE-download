#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试TLE数据下载和解析功能"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from update_tle_to_feishu import TLEToFeishu


def test_download_and_parse():
    """测试下载和解析功能"""
    print("=" * 60)
    print("测试TLE数据下载和解析")
    print("=" * 60)

    # 创建实例（不需要配置文件）
    class TestTLE(TLEToFeishu):
        def __init__(self):
            self.tle_url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=tle"
            self.base_url = "https://open.feishu.cn/open-apis"
            self.access_token = None

    tester = TestTLE()

    try:
        # 1. 测试下载
        print("\n1. 测试下载...")
        tle_data = tester.download_tle()
        print(f"✓ 下载成功，数据大小: {len(tle_data)} 字节")

        # 2. 测试解析
        print("\n2. 测试解析...")
        records = tester.parse_tle(tle_data)
        print(f"✓ 解析成功，共 {len(records)} 颗卫星")

        # 3. 显示前3颗卫星
        print("\n3. 前3颗卫星的数据:")
        for i, record in enumerate(records[:3], 1):
            print(f"\n--- 卫星 {i} ---")
            print(f"名称: {record['satellite_name']}")
            print(f"第1行: {record['tle_line1']}")
            print(f"第2行: {record['tle_line2']}")

        print("\n" + "=" * 60)
        print("测试完成！")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_download_and_parse()
    sys.exit(0 if success else 1)
