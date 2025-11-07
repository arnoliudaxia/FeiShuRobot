# 回声机器人（增强版）

开发文档：https://open.feishu.cn/document/uAjLw4CM/uMzNwEjLzcDMx4yM3ATM/develop-an-echo-bot/introduction

## 功能特性

![](./assets/image.png)

### 基础功能
- 用户输入纯文本消息，机器人回复：收到你发送的消息：XXXX。
- 用户在群组内 @机器人并发送纯文本消息，机器人引用这条消息并回复：收到你发送的消息：XXXX。

### 群组功能（新增）
- **机器人进群欢迎**：当机器人被添加到群组时，会自动发送欢迎消息。
- **机器人离群通知**：当机器人被移出群组时，会在控制台记录相关信息。

## 配置要求

在使用机器人之前，需要在飞书开放平台完成以下配置：

1. **创建应用**：在[飞书开放平台](https://open.feishu.cn/)创建一个机器人应用。
2. **获取凭证**：获取应用的 App ID 和 App Secret。
3. **配置权限**：确保应用具有以下权限：
   - `im:message` - 发送和接收消息
   - `im:chat` - 获取群组信息
   - `im:chat.member.bot:readonly` - 读取机器人成员信息

4. **订阅事件**：在事件订阅中添加以下事件：
   - `im.message.receive_v1` - 接收消息事件
   - `im.chat.member.bot.added_v1` - 机器人被添加到群组
   - `im.chat.member.bot.deleted_v1` - 机器人被移出群组

## 启动项目

### macOS/Linux
```bash
APP_ID=<app_id> APP_SECRET=<app_secret> ./bootstrap.sh
```

### Windows
```cmd
set APP_ID=<app_id>&set APP_SECRET=<app_secret>&bootstrap.bat
```

## 使用说明

1. **私聊模式**：直接向机器人发送消息，机器人会回复相同的内容。
2. **群聊模式**：
   - 在群组中 @机器人并发送消息，机器人会引用该消息并回复。
   - 将机器人添加到群组时，机器人会自动发送欢迎消息。

## 代码结构

- `main.py` - 主程序文件，包含所有事件处理逻辑
  - `do_p2_im_message_receive_v1` - 处理接收消息事件
  - `do_p2_im_chat_member_bot_added_v1` - 处理机器人加入群组事件
  - `do_p2_im_chat_member_bot_deleted_v1` - 处理机器人离开群组事件

## 注意事项

- 确保网络能够访问飞书的 API 服务。
- App ID 和 App Secret 需要妥善保管，不要泄露。
- 机器人需要被邀请到群组才能在群组中工作。
