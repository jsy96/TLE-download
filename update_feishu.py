#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将TLE数据更新到飞书多维表格

功能：
1. 清空飞书表格中的现有数据
2. 将TLE数据写入飞书表格
"""

import os
import sys
import json
import time
import requests
from typing import List, Dict, Optional


class FeishuUpdater:
    """飞书多维表格更新器"""

    def __init__(self, config_file: str = "config.json"):
        """初始化配置"""
        self.config = self._load_config(config_file)
        self.base_url = "https://open.feishu.cn/open-apis"
        self.access_token: Optional[str] = None

    def _load_config(self, config_file: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)

            # 验证必需的配置项
            required_keys = ['app_id', 'app_secret', 'app_token', 'table_id']
            for key in required_keys:
                if key not in config:
                    raise ValueError(f"配置文件中缺少必需的键: {key}")

            return config
        except FileNotFoundError:
            print(f"错误: 配置文件 {config_file} 不存在")
            print("请创建配置文件，内容示例：")
            print(self._get_config_template())
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"错误: 配置文件格式不正确 - {e}")
            sys.exit(1)

    @staticmethod
    def _get_config_template() -> str:
        """获取配置文件模板"""
        template = {
            "app_id": "cli_xxxxxxxxxxxxx",
            "app_secret": "xxxxxxxxxxxxxxxxxxxx",
            "app_token": "G9qCwa9J5iO7PFkUoHecOdqantd",
            "table_id": "tblYSEXdUNPiW5L5",
            "view_id": "vewKwjilDB"
        }
        return json.dumps(template, indent=2, ensure_ascii=False)

    def get_access_token(self) -> str:
        """获取飞书访问令牌"""
        if self.access_token:
            return self.access_token

        url = f"{self.base_url}/auth/v3/tenant_access_token/internal"
        headers = {"Content-Type": "application/json; charset=utf-8"}
        data = {
            "app_id": self.config['app_id'],
            "app_secret": self.config['app_secret']
        }

        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            response.raise_for_status()
            result = response.json()

            if result.get('code') != 0:
                raise Exception(f"获取访问令牌失败: {result.get('msg')}")

            self.access_token = result['tenant_access_token']
            return self.access_token

        except requests.RequestException as e:
            raise Exception(f"请求飞书API失败: {e}")

    def get_table_records(self) -> List[Dict]:
        """获取表格中的所有记录"""
        access_token = self.get_access_token()
        app_token = self.config['app_token']
        table_id = self.config['table_id']

        url = f"{self.base_url}/bitable/v1/apps/{app_token}/tables/{table_id}/records"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }

        all_records = []
        page_token = ''

        while True:
            params = {"page_size": 100}
            if page_token:
                params['page_token'] = page_token

            try:
                response = requests.get(url, headers=headers, params=params, timeout=10)
                response.raise_for_status()
                result = response.json()

                if result.get('code') != 0:
                    raise Exception(f"获取记录失败: {result.get('msg')}")

                data = result.get('data', {})
                records = data.get('items', [])
                if records:  # 确保records不为None
                    all_records.extend(records)

                page_token = data.get('page_token', '')
                if not page_token or not data.get('has_more', False):
                    break

            except requests.RequestException as e:
                raise Exception(f"请求飞书API失败: {e}")

        return all_records

    def clear_table(self) -> bool:
        """清空表格（删除所有记录）"""
        print("正在清空飞书表格...")

        try:
            records = self.get_table_records()

            if not records:
                print("表格已经是空的")
                return True

            print(f"找到 {len(records)} 条记录，准备删除...")

            access_token = self.get_access_token()
            app_token = self.config['app_token']
            table_id = self.config['table_id']

            url = f"{self.base_url}/bitable/v1/apps/{app_token}/tables/{table_id}/records/batch_delete"
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json; charset=utf-8"
            }

            # 分批删除（每批500条）
            batch_size = 500
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                record_ids = [r['record_id'] for r in batch]

                data = {"records": record_ids}

                try:
                    # 使用POST方法而不是DELETE
                    response = requests.post(url, headers=headers, json=data, timeout=10)
                    response.raise_for_status()
                    result = response.json()

                    if result.get('code') != 0:
                        raise Exception(f"删除记录失败: {result.get('msg')}")

                    print(f"已删除 {len(batch)} 条记录")
                    time.sleep(0.5)

                except requests.RequestException as e:
                    raise Exception(f"请求飞书API失败: {e}")

            print(f"表格清空完成，共删除 {len(records)} 条记录")
            return True

        except Exception as e:
            print(f"清空表格失败: {e}")
            return False

    def get_table_fields(self) -> Dict[str, str]:
        """获取表格字段信息，返回字段ID映射"""
        access_token = self.get_access_token()
        app_token = self.config['app_token']
        table_id = self.config['table_id']

        url = f"{self.base_url}/bitable/v1/apps/{app_token}/tables/{table_id}/fields"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            result = response.json()

            if result.get('code') != 0:
                raise Exception(f"获取字段信息失败: {result.get('msg')}")

            fields = result.get('data', {}).get('items', [])
            field_mapping = {}

            for field in fields:
                field_name = field.get('field_name', '')
                field_id = field.get('field_id', '')
                if field_name and field_id:
                    field_mapping[field_name] = field_id

            return field_mapping

        except requests.RequestException as e:
            raise Exception(f"请求飞书API失败: {e}")

    def write_records(self, records: List[Dict[str, str]]) -> bool:
        """将TLE数据写入飞书表格"""
        print(f"正在写入 {len(records)} 条记录到飞书表格...")

        try:
            # 获取字段映射
            field_mapping = self.get_table_fields()

            # 检查必需字段
            required_fields = ['卫星名称', 'TLE行1', 'TLE行2']
            for field in required_fields:
                if field not in field_mapping:
                    print(f"错误: 表格中缺少字段 '{field}'")
                    print(f"当前字段: {list(field_mapping.keys())}")
                    return False

            access_token = self.get_access_token()
            app_token = self.config['app_token']
            table_id = self.config['table_id']

            url = f"{self.base_url}/bitable/v1/apps/{app_token}/tables/{table_id}/records/batch_create"
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json; charset=utf-8"
            }

            # 分批写入（每批500条）
            batch_size = 500
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]

                # 构建记录数据（使用字段名而不是字段ID）
                records_data = []
                for record in batch:
                    records_data.append({
                        "fields": {
                            "卫星名称": record['satellite_name'],
                            "TLE行1": record['tle_line1'],
                            "TLE行2": record['tle_line2']
                        }
                    })

                data = {"records": records_data}

                try:
                    response = requests.post(url, headers=headers, json=data, timeout=10)
                    response.raise_for_status()
                    result = response.json()

                    if result.get('code') != 0:
                        raise Exception(f"写入记录失败: {result.get('msg')}")

                    print(f"已写入 {len(batch)} 条记录")
                    time.sleep(0.5)

                except requests.RequestException as e:
                    raise Exception(f"请求飞书API失败: {e}")

            print(f"数据写入完成，共 {len(records)} 条记录")
            return True

        except Exception as e:
            print(f"写入数据失败: {e}")
            return False

    def update(self, records: List[Dict[str, str]], clear_first: bool = True) -> bool:
        """更新飞书表格

        Args:
            records: 卫星记录列表
            clear_first: 是否先清空表格

        Returns:
            是否成功
        """
        try:
            print("=" * 60)
            print("更新飞书多维表格")
            print("=" * 60)

            # 清空表格
            if clear_first:
                if not self.clear_table():
                    return False
                # 清空后等待一下，让系统更新
                time.sleep(1)

            # 写入数据
            if not self.write_records(records):
                return False

            print("=" * 60)
            print("任务完成！")
            print("=" * 60)
            return True

        except Exception as e:
            print(f"执行失败: {e}")
            import traceback
            traceback.print_exc()
            return False


def load_records_from_file(filename: str) -> List[Dict[str, str]]:
    """从文件加载TLE记录

    Args:
        filename: TLE文件路径

    Returns:
        卫星记录列表
    """
    # 导入下载器类用于解析
    from download_tle import TLEDownloader

    downloader = TLEDownloader()
    return downloader.parse_file(filename)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='更新飞书多维表格')
    parser.add_argument('-f', '--file', help='TLE数据文件')
    parser.add_argument('-c', '--config', default='config.json', help='配置文件路径')
    parser.add_argument('--no-clear', action='store_true', help='不清空表格，直接追加数据')

    args = parser.parse_args()

    # 如果没有指定文件，查找最新的txt文件
    if not args.file:
        txt_files = [f for f in os.listdir('.') if f.endswith('.txt') and os.path.isfile(f)]
        if not txt_files:
            print("错误: 未找到TLE数据文件")
            print("请先运行 download_tle.py 下载数据，或使用 -f 参数指定文件")
            sys.exit(1)

        # 按修改时间排序，取最新的
        txt_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        args.file = txt_files[0]
        print(f"使用最新的TLE文件: {args.file}")

    # 加载TLE记录
    records = load_records_from_file(args.file)

    if not records:
        print("错误: 没有解析到任何TLE数据")
        sys.exit(1)

    # 更新飞书表格
    updater = FeishuUpdater(args.config)
    success = updater.update(records, clear_first=not args.no_clear)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
