import lark_oapi as lark
from lark_oapi.api.im.v1 import *
import json


# 创建 LarkClient 对象，用于请求OpenAPI
# Create LarkClient object for requesting OpenAPI
client = lark.Client.builder().app_id(lark.APP_ID).app_secret(lark.APP_SECRET).build()


# 注册接收消息事件，处理接收到的消息。
# Register event handler to handle received messages.
# https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/message/events/receive
def do_p2_im_message_receive_v1(data: P2ImMessageReceiveV1) -> None:
    res_content = ""
    if data.event.message.message_type == "text":
        res_content = json.loads(data.event.message.content)["text"]
    else:
        res_content = "解析消息失败，请发送文本消息\nparse message failed, please send text message"

    content = json.dumps(
        {
            "text": "收到你发送的消息："
            + res_content
            + "\nReceived message:"
            + res_content
        }
    )

    if data.event.message.chat_type == "p2p":
        request = (
            CreateMessageRequest.builder()
            .receive_id_type("chat_id")
            .request_body(
                CreateMessageRequestBody.builder()
                .receive_id(data.event.message.chat_id)
                .msg_type("text")
                .content(content)
                .build()
            )
            .build()
        )
        # 使用OpenAPI发送消息
        # Use send OpenAPI to send messages
        # https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/message/create
        response = client.im.v1.message.create(request)

        if not response.success():
            raise Exception(
                f"client.im.v1.message.create failed, code: {response.code}, msg: {response.msg}, log_id: {response.get_log_id()}"
            )
    else:
        request: ReplyMessageRequest = (
            ReplyMessageRequest.builder()
            .message_id(data.event.message.message_id)
            .request_body(
                ReplyMessageRequestBody.builder()
                .content(content)
                .msg_type("text")
                .build()
            )
            .build()
        )
        # 使用OpenAPI回复消息
        # Reply to messages using send OpenAPI
        # https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/message/reply
        response: ReplyMessageResponse = client.im.v1.message.reply(request)
        if not response.success():
            raise Exception(
                f"client.im.v1.message.reply failed, code: {response.code}, msg: {response.msg}, log_id: {response.get_log_id()}"
            )


# 处理机器人被添加到群组事件
# Handle bot added to group event
# https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/chat-member-bot/events/added
def do_p2_im_chat_member_bot_added_v1(data: P2ImChatMemberBotAddedV1) -> None:
    chat_id = data.event.chat_id
    operator_name = data.event.operator_id.name if hasattr(data.event.operator_id, 'name') else "未知用户"
    
    print(f"机器人被添加到群组: {chat_id}, 操作者: {operator_name}")
    
    # 发送欢迎消息到群组
    welcome_content = json.dumps({
        "text": "大家好！我是回声机器人，很高兴加入这个群组！\n我会回复你们发送的消息。\n\nHello everyone! I'm Echo Bot, glad to join this group!\nI will echo your messages."
    })
    
    request = (
        CreateMessageRequest.builder()
        .receive_id_type("chat_id")
        .request_body(
            CreateMessageRequestBody.builder()
            .receive_id(chat_id)
            .msg_type("text")
            .content(welcome_content)
            .build()
        )
        .build()
    )
    
    response = client.im.v1.message.create(request)
    if not response.success():
        print(f"发送欢迎消息失败: {response.code}, {response.msg}")


# 处理机器人被移出群组事件
# Handle bot removed from group event
# https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/chat-member-bot/events/deleted
def do_p2_im_chat_member_bot_deleted_v1(data: P2ImChatMemberBotDeletedV1) -> None:
    chat_id = data.event.chat_id
    operator_name = data.event.operator_id.name if hasattr(data.event.operator_id, 'name') else "未知用户"
    
    print(f"机器人被移出群组: {chat_id}, 操作者: {operator_name}")
    # 机器人被移出后无法再发送消息到该群组，所以这里只记录日志


# 注册事件回调
# Register event handler.
event_handler = (
    lark.EventDispatcherHandler.builder("", "")
    .register_p2_im_message_receive_v1(do_p2_im_message_receive_v1)
    .register_p2_im_chat_member_bot_added_v1(do_p2_im_chat_member_bot_added_v1)
    .register_p2_im_chat_member_bot_deleted_v1(do_p2_im_chat_member_bot_deleted_v1)
    .build()
)


# 创建 LarkWSClient 对象，用于使用长连接接收事件
# Create LarkWSClient object for receiving events using long connection
wsClient = lark.ws.Client(
    lark.APP_ID,
    lark.APP_SECRET,
    event_handler=event_handler,
    log_level=lark.LogLevel.DEBUG,
)


def main():
    #  启动长连接，并注册事件处理器。
    #  Start long connection and register event handler.
    wsClient.start()


if __name__ == "__main__":
    main()
