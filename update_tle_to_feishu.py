#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TLE数据下载并上传到飞书多维表格

功能：
1. 从Celestrak下载TLE数据
2. 保存为本地txt文件（文件名：当前日期时间）
3. 清空飞书表格
4. 将TLE数据写入飞书表格
"""

import os
import sys
import json
import time
import requests
from datetime import datetime
from typing import List, Dict, Optional


class TLEToFeishu:
    """TLE数据下载并上传到飞书多维表格"""

    def __init__(self, config_file: str = "config.json"):
        """初始化配置"""
        self.config = self._load_config(config_file)
        self.tle_url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=tle"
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

    def download_tle(self) -> str:
        """下载TLE数据"""
        print(f"正在从 {self.tle_url} 下载TLE数据...")

        try:
            response = requests.get(self.tle_url, timeout=30)
            response.raise_for_status()
            tle_data = response.text

            # 保存到本地文件
            timestamp = datetime.now().strftime("%Y%m%d%H%M")
            filename = f"{timestamp}.txt"

            with open(filename, 'w', encoding='utf-8') as f:
                f.write(tle_data)

            print(f"TLE数据已保存到: {filename}")
            print(f"共下载 {len(tle_data)} 字节")

            return tle_data

        except requests.RequestException as e:
            raise Exception(f"下载TLE数据失败: {e}")

    @staticmethod
    def parse_tle(tle_data: str) -> List[Dict[str, str]]:
        """解析TLE数据

        TLE格式：
        卫星名称
        1 22490U 93009B 26092.93571679 .00000682 00000+0 13566-3 0 9993
        2 22490 24.9703 312.1993 0042075 61.7300 323.3158 14.46084770750218
        """
        lines = tle_data.strip().split('\n')
        records = []

        i = 0
        while i < len(lines):
            # 跳过空行
            if not lines[i].strip():
                i += 1
                continue

            # 第一行：卫星名称
            satellite_name = lines[i].strip()

            # 确保有足够的行
            if i + 2 >= len(lines):
                print(f"警告: 卫星 {satellite_name} 的TLE数据不完整，已跳过")
                break

            # 第二行：TLE第1行
            line1 = lines[i + 1].strip()
            # 第三行：TLE第2行
            line2 = lines[i + 2].strip()

            # 验证TLE格式
            if not line1.startswith('1 ') or not line2.startswith('2 '):
                print(f"警告: 卫星 {satellite_name} 的TLE格式不正确，已跳过")
                i += 1
                continue

            records.append({
                'satellite_name': satellite_name,
                'tle_line1': line1,
                'tle_line2': line2
            })

            i += 3

        print(f"解析完成，共 {len(records)} 颗卫星")
        return records

    def get_table_records(self) -> List[Dict]:
        """获取表格中的所有记录"""
        access_token = self.get_access_token()
        app_token = self.config['app_token']
        table_id = self.config['table_id']
        view_id = self.config.get('view_id', '')

        url = f"{self.base_url}/bitable/v1/apps/{app_token}/tables/{table_id}/records"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }

        all_records = []
        page_token = ''

        while True:
            params = {
                "page_size": 100
            }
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
                all_records.extend(records)

                # 检查是否还有更多数据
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
            # 获取所有记录
            records = self.get_table_records()

            if not records:
                print("表格已经是空的")
                return True

            print(f"找到 {len(records)} 条记录，准备删除...")

            # 批量删除记录（每次最多500条）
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
                    response = requests.delete(url, headers=headers, json=data, timeout=10)
                    response.raise_for_status()
                    result = response.json()

                    if result.get('code') != 0:
                        raise Exception(f"删除记录失败: {result.get('msg')}")

                    print(f"已删除 {len(batch)} 条记录")

                    # 避免触发API限流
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
                field_id = field.get('id', '')
                if field_name and field_id:
                    field_mapping[field_name] = field_id

            return field_mapping

        except requests.RequestException as e:
            raise Exception(f"请求飞书API失败: {e}")

    def write_to_feishu(self, records: List[Dict[str, str]]) -> bool:
        """将TLE数据写入飞书表格"""
        print(f"正在写入 {len(records)} 条记录到飞书表格...")

        try:
            # 获取字段映射
            field_mapping = self.get_table_fields()

            # 检查必需字段
            required_fields = ['卫星名称', 'TLE第1行', 'TLE第2行']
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

            # 分批写入（每批1000条）
            batch_size = 1000
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]

                # 构建记录数据
                children = []
                for record in batch:
                    children.append({
                        "fields": {
                            field_mapping['卫星名称']: record['satellite_name'],
                            field_mapping['TLE第1行']: record['tle_line1'],
                            field_mapping['TLE第2行']: record['tle_line2']
                        }
                    })

                data = {"children": children}

                try:
                    response = requests.post(url, headers=headers, json=data, timeout=10)
                    response.raise_for_status()
                    result = response.json()

                    if result.get('code') != 0:
                        raise Exception(f"写入记录失败: {result.get('msg')}")

                    print(f"已写入 {len(batch)} 条记录")

                    # 避免触发API限流
                    time.sleep(0.5)

                except requests.RequestException as e:
                    raise Exception(f"请求飞书API失败: {e}")

            print(f"数据写入完成，共 {len(records)} 条记录")
            return True

        except Exception as e:
            print(f"写入数据失败: {e}")
            return False

    def run(self) -> bool:
        """执行完整流程"""
        try:
            print("=" * 60)
            print("TLE数据更新到飞书多维表格")
            print("=" * 60)

            # 1. 下载TLE数据
            tle_data = self.download_tle()

            # 2. 解析TLE数据
            records = self.parse_tle(tle_data)

            if not records:
                print("错误: 没有解析到任何TLE数据")
                return False

            # 3. 清空表格
            if not self.clear_table():
                return False

            # 4. 写入数据
            if not self.write_to_feishu(records):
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


def main():
    """主函数"""
    # 检查配置文件
    config_file = "config.json"

    if not os.path.exists(config_file):
        print("配置文件不存在，正在创建...")
        template = {
            "app_id": "cli_xxxxxxxxxxxxx",
            "app_secret": "xxxxxxxxxxxxxxxxxxxx",
            "app_token": "G9qCwa9J5iO7PFkUoHecOdqantd",
            "table_id": "tblYSEXdUNPiW5L5",
            "view_id": "vewKwjilDB"
        }

        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, indent=2, ensure_ascii=False)

        print(f"已创建配置文件: {config_file}")
        print("请编辑配置文件，填入您的飞书应用凭证信息")
        print("配置项说明：")
        print("  - app_id: 飞书应用的 App ID")
        print("  - app_secret: 飞书应用的 App Secret")
        print("  - app_token: 飞书多维表格的 Token（从URL中获取）")
        print("  - table_id: 数据表的 ID（从URL中获取）")
        print("  - view_id: 视图的 ID（从URL中获取，可选）")
        return

    # 执行任务
    updater = TLEToFeishu(config_file)
    success = updater.run()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
