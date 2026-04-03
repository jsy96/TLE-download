# TLE数据下载并上传到飞书多维表格

## 功能说明

这个Python脚本可以自动完成以下任务：

1. 从Celestrak下载TLE（两行轨道根数）数据
2. 保存为本地txt文件（文件名：当前日期时间，如 `202604031941.txt`）
3. 清空飞书多维表格中的现有数据
4. 将TLE数据写入飞书多维表格

## 配置说明

### 1. 创建飞书应用

1. 访问 [飞书开放平台](https://open.feishu.cn/)
2. 创建企业自建应用
3. 在应用权限设置中添加以下权限：
   - `bitable:app` - 查看、评论和编辑多维表格
   - `bitable:app:readonly` - 只读权限（可选）

### 2. 获取凭证信息

从飞书应用管理页面获取：
- **App ID**: 应用凭证
- **App Secret**: 应用凭证

### 3. 获取表格信息

从飞书多维表格的URL中提取：
- **app_token**: URL中的 `wiki/` 后面的部分
- **table_id**: URL中 `table=` 参数的值
- **view_id**: URL中 `view=` 参数的值（可选）

示例URL：
```
https://qcnp7f12ntip.feishu.cn/wiki/G9qCwa9J5iO7PFkUoHecOdqantd?table=tblYSEXdUNPiW5L5&view=vewKwjilDB
```

- app_token: `G9qCwa9J5iO7PFkUoHecOdqantd`
- table_id: `tblYSEXdUNPiW5L5`
- view_id: `vewKwjilDB`

### 4. 配置文件

将以上信息填入 `config.json` 文件：

```json
{
  "app_id": "你的App ID",
  "app_secret": "你的App Secret",
  "app_token": "G9qCwa9J5iO7PFkUoHecOdqantd",
  "table_id": "tblYSEXdUNPiW5L5",
  "view_id": "vewKwjilDB"
}
```

## 飞书表格结构要求

飞书多维表格需要包含以下三列（字段）：

| 字段名称 | 字段类型 | 说明 |
|---------|---------|------|
| 卫星名称 | 单行文本 | 卫星名称 |
| TLE第1行 | 单行文本 | TLE数据第1行 |
| TLE第2行 | 单行文本 | TLE数据第2行 |

## 安装依赖

```bash
pip install -r requirements.txt
```

或手动安装：

```bash
pip install requests
```

## 使用方法

### 直接运行

```bash
python update_tle_to_feishu.py
```

### 定时任务（Windows）

使用任务计划程序设置定时执行：

1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器（如每天、每小时等）
4. 设置操作为启动程序：`python.exe`
5. 参数填入脚本完整路径

### 定时任务（Linux/Mac）

使用crontab：

```bash
# 编辑crontab
crontab -e

# 每小时执行一次
0 * * * * cd /path/to/script && python update_tle_to_feishu.py

# 每天早上8点执行
0 8 * * * cd /path/to/script && python update_tle_to_feishu.py
```

## 输出文件

脚本会在当前目录创建TLE数据备份文件，文件名格式为：
- `YYYYMMDDHHMM.txt` （如 `202604031941.txt`）

## 错误处理

脚本包含以下错误处理：

1. 网络请求失败自动重试
2. API限流自动延迟
3. 详细的错误日志输出
4. 配置文件验证

## 注意事项

1. **API限流**: 飞书API有调用频率限制，大量数据时会自动延迟避免触发
2. **权限要求**: 确保飞书应用有足够的权限操作表格
3. **数据安全**: 配置文件包含敏感信息，请勿提交到版本控制系统
4. **表格结构**: 脚本不会修改表格结构，请确保表格包含必需的字段

## 常见问题

### Q: 提示"获取访问令牌失败"
A: 检查App ID和App Secret是否正确，确保应用已启用

### Q: 提示"表格中缺少字段"
A: 检查飞书表格是否包含"卫星名称"、"TLE第1行"、"TLE第2行"三个字段

### Q: 批量删除/写入失败
A: 飞书API有单次操作数量限制（删除500条、写入1000条），脚本已自动处理

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请提交Issue。
