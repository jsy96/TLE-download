#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
下载TLE数据并保存为本地文件

功能：
1. 从Celestrak下载TLE数据
2. 保存为本地txt文件（文件名：当前日期时间）
"""

import os
import sys
import requests
from datetime import datetime
from typing import List, Dict


class TLEDownloader:
    """TLE数据下载器"""

    def __init__(self, url: str = "https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=tle"):
        """初始化下载器"""
        self.url = url

    def download(self) -> str:
        """下载TLE数据并保存到本地

        Returns:
            保存的文件名
        """
        print(f"正在从 {self.url} 下载TLE数据...")

        try:
            response = requests.get(self.url, timeout=30)
            response.raise_for_status()
            tle_data = response.text

            # 保存到本地文件
            timestamp = datetime.now().strftime("%Y%m%d%H%M")
            filename = f"{timestamp}.txt"

            with open(filename, 'w', encoding='utf-8') as f:
                f.write(tle_data)

            print(f"TLE数据已保存到: {filename}")
            print(f"共下载 {len(tle_data)} 字节")

            return filename

        except requests.RequestException as e:
            raise Exception(f"下载TLE数据失败: {e}")

    @staticmethod
    def parse_file(filename: str) -> List[Dict[str, str]]:
        """解析TLE文件

        TLE格式（从Celestrak下载）：
        - 卫星名称（24字符宽度，右侧空格填充）
        - 空行
        - TLE第1行（以'1 '开头）
        - 空行
        - TLE第2行（以'2 '开头）
        - 空行

        Args:
            filename: TLE文件路径

        Returns:
            解析后的卫星记录列表
        """
        print(f"正在解析 {filename}...")

        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.splitlines()
        records = []
        i = 0

        while i < len(lines):
            # 跳过空行
            if not lines[i].strip():
                i += 1
                continue

            # 第一行：卫星名称（固定24字符宽度，去除尾部空格）
            satellite_name = lines[i].rstrip() if len(lines[i]) <= 24 else lines[i][:24].rstrip()

            # 跳过空行，查找TLE第1行
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1

            if j >= len(lines):
                print(f"警告: 卫星 {satellite_name} 的TLE数据不完整，已跳过")
                break

            line1 = lines[j].strip()
            if not line1.startswith('1 '):
                print(f"警告: 卫星 {satellite_name} 的TLE格式不正确（第1行），已跳过")
                i = j
                continue

            # 跳过空行，查找TLE第2行
            k = j + 1
            while k < len(lines) and not lines[k].strip():
                k += 1

            if k >= len(lines):
                print(f"警告: 卫星 {satellite_name} 的TLE数据不完整（第2行），已跳过")
                break

            line2 = lines[k].strip()
            if not line2.startswith('2 '):
                print(f"警告: 卫星 {satellite_name} 的TLE格式不正确（第2行），已跳过")
                i = k
                continue

            records.append({
                'satellite_name': satellite_name,
                'tle_line1': line1,
                'tle_line2': line2
            })

            i = k + 1

        print(f"解析完成，共 {len(records)} 颗卫星")
        return records

    @staticmethod
    def parse_data(tle_data: str) -> List[Dict[str, str]]:
        """解析TLE数据字符串

        TLE格式（从Celestrak下载）：
        - 卫星名称（24字符宽度，右侧空格填充）
        - 空行
        - TLE第1行（以'1 '开头）
        - 空行
        - TLE第2行（以'2 '开头）
        - 空行

        Args:
            tle_data: TLE数据字符串

        Returns:
            解析后的卫星记录列表
        """
        lines = tle_data.splitlines()
        records = []

        i = 0
        while i < len(lines):
            # 跳过空行
            if not lines[i].strip():
                i += 1
                continue

            # 第一行：卫星名称（固定24字符宽度，去除尾部空格）
            satellite_name = lines[i].rstrip() if len(lines[i]) <= 24 else lines[i][:24].rstrip()

            # 跳过空行，查找TLE第1行
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1

            if j >= len(lines):
                print(f"警告: 卫星 {satellite_name} 的TLE数据不完整，已跳过")
                break

            line1 = lines[j].strip()
            if not line1.startswith('1 '):
                print(f"警告: 卫星 {satellite_name} 的TLE格式不正确（第1行），已跳过")
                i = j
                continue

            # 跳过空行，查找TLE第2行
            k = j + 1
            while k < len(lines) and not lines[k].strip():
                k += 1

            if k >= len(lines):
                print(f"警告: 卫星 {satellite_name} 的TLE数据不完整（第2行），已跳过")
                break

            line2 = lines[k].strip()
            if not line2.startswith('2 '):
                print(f"警告: 卫星 {satellite_name} 的TLE格式不正确（第2行），已跳过")
                i = k
                continue

            records.append({
                'satellite_name': satellite_name,
                'tle_line1': line1,
                'tle_line2': line2
            })

            i = k + 1

        return records


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='下载TLE数据')
    parser.add_argument('-o', '--output', help='输出文件名（可选，默认使用时间戳）')
    parser.add_argument('-u', '--url', default='https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=tle',
                        help='TLE数据下载URL')
    parser.add_argument('--parse-only', metavar='FILE', help='仅解析已有的TLE文件')

    args = parser.parse_args()

    # 如果是仅解析模式
    if args.parse_only:
        if not os.path.exists(args.parse_only):
            print(f"错误: 文件 {args.parse_only} 不存在")
            sys.exit(1)

        downloader = TLEDownloader()
        records = downloader.parse_file(args.parse_only)

        print(f"\n解析结果（前3颗卫星）:")
        for i, record in enumerate(records[:3], 1):
            print(f"\n--- 卫星 {i} ---")
            print(f"名称: {record['satellite_name']}")
            print(f"第1行: {record['tle_line1']}")
            print(f"第2行: {record['tle_line2']}")

        sys.exit(0)

    # 下载模式
    downloader = TLEDownloader(args.url)
    filename = downloader.download()

    # 解析数据
    records = downloader.parse_file(filename)

    print(f"\n解析结果（前3颗卫星）:")
    for i, record in enumerate(records[:3], 1):
        print(f"\n--- 卫星 {i} ---")
        print(f"名称: {record['satellite_name']}")
        print(f"第1行: {record['tle_line1']}")
        print(f"第2行: {record['tle_line2']}")


if __name__ == "__main__":
    main()
