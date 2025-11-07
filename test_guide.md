# 飞书机器人群组功能测试指南

## 前置准备

1. **确保机器人正在运行**
   ```bash
   # macOS/Linux
   APP_ID=<your_app_id> APP_SECRET=<your_app_secret> ./bootstrap.sh
   
   # Windows
   set APP_ID=<your_app_id>&set APP_SECRET=<your_app_secret>&bootstrap.bat
   ```

2. **检查控制台输出**
   - 应该看到 WebSocket 连接成功的日志
   - 确认没有错误信息

## 测试步骤

### 1. 测试机器人加入群组

1. **创建测试群组**
   - 在飞书中创建一个新的群组
   - 或使用现有的测试群组

2. **添加机器人到群组**
   - 在群组设置中选择"群成员"
   - 点击"添加成员"
   - 搜索并添加您的机器人

3. **验证结果**
   - ✅ 控制台应显示：`机器人被添加到群组: <chat_id>, 操作者： <operator_name>`
   - ✅ 群组中应收到机器人的欢迎消息：
     ```
     大家好！我是回声机器人，很高兴加入这个群组！
     我会回复你们发送的消息。
     
     Hello everyone! I'm Echo Bot, glad to join this group!
     I will echo your messages.
     ```

### 2. 测试群组消息回复

1. **在群组中 @机器人**
   - 输入 `@机器人名称 测试消息`
   - 发送消息

2. **验证结果**
   - ✅ 机器人应该引用您的消息
   - ✅ 回复内容为：
     ```
     收到你发送的消息：测试消息
     Received message:测试消息
     ```

### 3. 测试机器人离开群组

1. **移除机器人**
   - 在群组设置中选择"群成员"
   - 找到机器人并点击"移除"

2. **验证结果**
   - ✅ 控制台应显示：`机器人被移出群组: <chat_id>, 操作者: <operator_name>`

## 常见问题排查

### 机器人没有响应

1. **检查权限配置**
   - 确认应用已配置所需权限
   - 确认事件订阅已正确配置

2. **检查网络连接**
   - 确认能够访问飞书 API
   - 检查防火墙设置

3. **查看日志输出**
   - 检查是否有错误信息
   - 确认 WebSocket 连接状态

### 机器人无法发送消息

1. **检查 App ID 和 App Secret**
   - 确认凭证正确
   - 确认应用未被禁用

2. **检查消息发送权限**
   - 确认应用有 `im:message` 权限

## 测试检查清单

- [ ] 机器人成功启动，WebSocket 连接建立
- [ ] 机器人被添加到群组时发送欢迎消息
- [ ] 机器人能够响应群组中的 @消息
- [ ] 机器人被移出群组时记录日志
- [ ] 私聊消息功能正常工作

## 日志示例

成功运行时的日志应该类似：

```
[DEBUG] WebSocket client started
[DEBUG] Connected to Feishu WebSocket server
机器人被添加到群组： oc_xxxxx, 操作者: 张三
[DEBUG] Message sent successfully
[DEBUG] Received message event
[DEBUG] Reply sent successfully
机器人被移出群组: oc_xxxxx, 操作者: 张三